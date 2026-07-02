#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
knowledge_updater.py - self-improving knowledge pipeline for
`remote-workspace-ergonomics-designer` (idea #190).

Pipeline:
  1. crawl4ai (optional) -> fetch ArXiv listings (q-bio.NC, physics.med-ph, cs.HC)
     and authoritative domain sources.
  2. WebSearch (optional, agent-side) -> latest news/reports. This script exposes the
     candidate URLs/queries so an agent or cron can feed results back.
  3. Parse -> title, authors, date, DOI/URL, abstract, key findings.
  4. Score -> recency + domain-keyword relevance (0-1).
  5. Dedupe -> skip URLs/DOIs whose hash already exists in the brain.
  6. Append -> scored, date-stamped entries into SECOND-KNOWLEDGE-BRAIN.md.

Production features:
  - Pure-Python stdlib only for the core (no hard dependency on crawl4ai / requests).
  - Graceful degradation: if crawl4ai or network is unavailable, log and exit 0 so the
    skill keeps working from the existing knowledge brain.
  - Idempotent: re-runs do not duplicate entries (source-hash dedupe).
  - CLI flags: --dry-run, --brain PATH, --verbose, --list-queries, --no-network.
  - Importable, unit-testable functions (see tests/test_harness.py).

Recommended schedule: weekly cron. See README for the crontab example.

Usage:
    python tools/knowledge_updater.py
    python tools/knowledge_updater.py --dry-run --verbose
    python tools/knowledge_updater.py --brain path/to/SECOND-KNOWLEDGE-BRAIN.md
    python tools/knowledge_updater.py --list-queries
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, Iterable, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_BRAIN = os.path.normpath(os.path.join(HERE, "..", "SECOND-KNOWLEDGE-BRAIN.md"))

ARXIV_CATEGORIES: List[str] = ["q-bio.NC", "physics.med-ph", "cs.HC"]
DOMAIN_SOURCES: List[str] = [
    "https://pubmed.ncbi.nlm.nih.gov/",
    "https://www.osha.gov/etools/computer-workstations",
    "https://standard.wellcertified.com/",
    "https://cie.co.at/",
    "https://work.cochrane.org/",
]
SEARCH_QUERIES: List[str] = [
    "RULA REBA validity remote work musculoskeletal 2026",
    "melanopic EDI circadian lighting office RCT",
    "sit-stand desk health outcomes systematic review",
    "home office ergonomics intervention effectiveness",
]
RELEVANCE_KEYWORDS: List[str] = SEARCH_QUERIES
HASH_RE = re.compile(r"<!--hash:([0-9a-f]{16})-->")
ARXIV_ID_RE = re.compile(r"(arXiv:(\d{4}\.\d{4,5})(v\d+)?)")
HTTP_TIMEOUT = 20.0
HTTP_RETRIES = 2
USER_AGENT = "remote-workspace-ergonomics-designer/knowledge_updater (+research; respectful crawl)"
MIN_RELEVANCE = 0.05

log = logging.getLogger("knowledge_updater")


# --------------------------------------------------------------------------- #
# Hashing / dedupe
# --------------------------------------------------------------------------- #
def source_hash(url: str) -> str:
    """Stable 16-hex-char hash of a URL/DOI for dedupe."""
    return hashlib.sha256(url.strip().lower().encode("utf-8")).hexdigest()[:16]


def existing_hashes(text: str) -> set:
    """Return the set of source hashes already present in the brain text."""
    return set(HASH_RE.findall(text))


def doi_to_url(doi: str) -> str:
    return f"https://doi.org/{doi.strip()}"


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #
def relevance_score(title: str, abstract: str, published: Optional[str] = None) -> float:
    """Recency-boosted, keyword-overlap relevance score in [0, 1]."""
    blob = f"{title} {abstract}".lower()
    tokens = set(blob.split())
    hits = 0
    total = 0
    for kw in RELEVANCE_KEYWORDS:
        words = [w for w in kw.lower().split() if w]
        if not words:
            continue
        total += len(words)
        hits += sum(1 for w in words if w in tokens)
    overlap = hits / total if total else 0.0
    recency = 0.0
    if published:
        try:
            year = int(str(published)[:4])
            this_year = datetime.date.today().year
            recency = max(0.0, min(1.0, 1.0 - 0.15 * (this_year - year)))
        except (ValueError, TypeError):
            recency = 0.0
    score = 0.7 * overlap + 0.3 * recency
    return round(min(1.0, score), 3)


# --------------------------------------------------------------------------- #
# Fetch helpers
# --------------------------------------------------------------------------- #
def _http_get(url: str, timeout: float = HTTP_TIMEOUT) -> Optional[str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_err: Optional[Exception] = None
    for attempt in range(1, HTTP_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status >= 400:
                    log.warning("HTTP %s for %s", resp.status, url)
                    return None
                raw = resp.read()
                try:
                    return raw.decode("utf-8", errors="replace")
                except Exception as exc:  # pragma: no cover - defensive
                    last_err = exc
                    continue
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            log.debug("fetch attempt %s failed for %s: %s", attempt, url, exc)
            time.sleep(0.5 * attempt)
    log.debug("giving up on %s (%s)", url, last_err)
    return None


def fetch_arxiv_api(query: str, max_results: int = 25) -> List[Dict]:
    """Fetch ArXiv search results via the public Atom API (stdlib only)."""
    api = (
        "http://export.arxiv.org/api/query?search_query="
        + urllib.parse.quote(query)
        + f"&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"
    )
    text = _http_get(api)
    if not text:
        return []
    entries: List[Dict] = []
    for block in text.split("<entry>")[1:]:
        aid = _xml_text(block, "id")
        title = _xml_text(block, "title")
        summary = _xml_text(block, "summary")
        published = _xml_text(block, "published")
        authors = re.findall(r"<name>([^<]+)</name>", block)
        url = aid if aid.startswith("http") else f"https://arxiv.org/abs/{aid}"
        entries.append(
            {
                "title": (title or aid or "Untitled").strip(),
                "authors": ", ".join(authors) if authors else "-",
                "date": (published or datetime.date.today().isoformat())[:10],
                "url": url,
                "abstract": (summary or "").strip(),
            }
        )
    return entries


def _xml_text(block: str, tag: str) -> str:
    m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", block, re.DOTALL)
    return (m.group(1) if m else "").strip()


def fetch_entries(use_network: bool = True) -> List[Dict]:
    """Return a list of parsed entries. Uses crawl4ai if installed, else the stdlib
    ArXiv API + domain-source snapshots. Returns [] in degraded mode."""
    if not use_network:
        log.info("network disabled (--no-network); returning empty candidate list.")
        return []

    # Prefer crawl4ai when available (richer page parsing).
    try:
        from crawl4ai import WebCrawler  # type: ignore
    except Exception as exc:
        log.info("crawl4ai unavailable (%s); falling back to stdlib ArXiv API.", exc)
    else:
        try:
            crawler = WebCrawler()
            crawler.warmup()
            out: List[Dict] = []
            for cat in ARXIV_CATEGORIES:
                res = crawler.run(url=f"https://arxiv.org/list/{cat}/recent")
                out.extend(_parse_arxiv_listing(getattr(res, "markdown", "") or ""))
            for src in DOMAIN_SOURCES:
                res = crawler.run(url=src)
                md = getattr(res, "markdown", "") or ""
                if md:
                    out.append(
                        {
                            "title": f"Source snapshot: {src}",
                            "authors": "-",
                            "date": datetime.date.today().isoformat(),
                            "url": src,
                            "abstract": _strip_html(md)[:500],
                        }
                    )
            return out
        except Exception as exc:  # pragma: no cover - environment dependent
            log.warning("crawl4ai run failed (%s); falling back to stdlib API.", exc)

    # Stdlib fallback: ArXiv Atom API for each query + domain-source HEAD checks.
    entries: List[Dict] = []
    for q in SEARCH_QUERIES:
        try:
            entries.extend(fetch_arxiv_api(q, max_results=20))
        except Exception as exc:  # pragma: no cover - network dependent
            log.debug("arxiv api failed for %r: %s", q, exc)
    for src in DOMAIN_SOURCES:
        head = _http_get(src)
        if head:
            entries.append(
                {
                    "title": f"Source snapshot: {src}",
                    "authors": "-",
                    "date": datetime.date.today().isoformat(),
                    "url": src,
                    "abstract": _strip_html(head)[:500],
                }
            )
    return entries


def _parse_arxiv_listing(md: str) -> List[Dict]:
    out: List[Dict] = []
    for m in ARXIV_ID_RE.finditer(md):
        aid = m.group(2)
        out.append(
            {
                "title": m.group(1),
                "authors": "-",
                "date": datetime.date.today().isoformat(),
                "url": f"https://arxiv.org/abs/{aid}",
                "abstract": "",
            }
        )
    return out


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


# --------------------------------------------------------------------------- #
# Append / format
# --------------------------------------------------------------------------- #
def render_entry(entry: Dict, today: str) -> str:
    rel = relevance_score(
        entry.get("title", ""), entry.get("abstract", ""), entry.get("date")
    )
    h = source_hash(entry.get("url", ""))
    abstract = (entry.get("abstract", "") or "").replace("\n", " ").strip()
    return (
        f"\n### [{today}] {entry.get('title', 'Untitled')}\n"
        f"- Authors: {entry.get('authors', '-')}\n"
        f"- Venue/Source: {entry.get('url', '-')}\n"
        f"- Published: {entry.get('date', '-')}\n"
        f"- Key finding: {abstract[:280]}\n"
        f"- Relevance score: {rel}\n"
        f"<!--hash:{h}-->\n"
    )


def append_entries(entries: Iterable[Dict], brain_path: str = DEFAULT_BRAIN,
                   dry_run: bool = False) -> int:
    if not os.path.exists(brain_path):
        log.error("brain not found at %s", brain_path)
        return 0
    with open(brain_path, "r", encoding="utf-8") as fh:
        text = fh.read()
    seen = existing_hashes(text)
    today = datetime.date.today().isoformat()
    rendered: List[str] = []
    for e in entries:
        url = e.get("url")
        if not url:
            continue
        h = source_hash(url)
        if h in seen:
            continue
        rel = relevance_score(e.get("title", ""), e.get("abstract", ""), e.get("date"))
        if rel < MIN_RELEVANCE:
            continue
        seen.add(h)
        rendered.append(render_entry(e, today))
    added = len(rendered)
    if added and not dry_run:
        with open(brain_path, "a", encoding="utf-8") as fh:
            fh.write(f"\n<!-- crawl {today}: +{added} entries -->\n")
            fh.write("".join(rendered))
    log.info("appended %s new entries (dry_run=%s).", added, dry_run)
    return added


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="knowledge_updater.py",
        description="Self-improving knowledge pipeline for remote-workspace-ergonomics-designer.",
    )
    p.add_argument("--brain", default=DEFAULT_BRAIN, help="Path to SECOND-KNOWLEDGE-BRAIN.md.")
    p.add_argument("--dry-run", action="store_true", help="Compute but do not write to the brain.")
    p.add_argument("--no-network", action="store_true", help="Skip all network fetches.")
    p.add_argument("--list-queries", action="store_true", help="Print crawl queries and exit.")
    p.add_argument("--list-sources", action="store_true", help="Print domain sources and exit.")
    p.add_argument("--verbose", "-v", action="store_true", help="Verbose logging.")
    p.add_argument("--json", dest="as_json", action="store_true",
                   help="Emit a JSON summary on stdout (machine-readable).")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="[knowledge_updater] %(levelname)s %(message)s",
    )
    if args.list_queries:
        print("\n".join(SEARCH_QUERIES))
        return 0
    if args.list_sources:
        print("\n".join(DOMAIN_SOURCES + [f"https://arxiv.org/list/{c}/recent"
                                           for c in ARXIV_CATEGORIES]))
        return 0

    log.info("starting crawl for remote-workspace-ergonomics-designer ...")
    entries = fetch_entries(use_network=not args.no_network)
    added = append_entries(entries, brain_path=args.brain, dry_run=args.dry_run)
    summary = {"fetched": len(entries), "added": added, "dry_run": args.dry_run,
               "brain": args.brain, "date": datetime.date.today().isoformat()}
    log.info("done; %s candidate entries fetched, %s added.", len(entries), added)
    if args.as_json:
        print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
