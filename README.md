# Remote Workspace Ergonomics & Circadian Lighting Designer

> A research-first, framework-grounded harness that scores your home workstation against
> world-renowned ergonomics and lighting standards, then returns a prioritized, budget-aware
> remediation plan for musculoskeletal health and circadian-aligned lighting.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-34%20passing-success.svg)](#testing)
[![Standard library core](https://img.shields.io/badge/core-stdlib%20only-9cf.svg)](#dependencies)

**Idea #190** - Cluster: Health, Wellness & Psychology (`health-wellness`)

---

> **Disclaimer:** This skill provides educational, evidence-based decision-support and is **not** a
> medical/clinical diagnosis or treatment. Consult a qualified professional for personal health
> decisions. Red-flag symptoms are routed to a qualified professional and halt all self-care guidance.

---

## Table of Contents

1. [What it solves](#what-it-solves)
2. [Highlights](#highlights)
3. [Evaluation frameworks](#evaluation-frameworks)
4. [Harness architecture](#harness-architecture)
5. [Repository layout](#repository-layout)
6. [Quickstart](#quickstart)
7. [Usage examples](#usage-examples)
8. [The deterministic engine](#the-deterministic-engine)
9. [Knowledge pipeline](#knowledge-pipeline)
10. [Testing](#testing)
11. [Safety model](#safety-model)
12. [Cross-skill reuse](#cross-skill-reuse)
13. [Dependencies](#dependencies)
14. [Configuration](#configuration)
15. [Roadmap](#roadmap)
16. [FAQ](#faq)
17. [Contributing](#contributing)
18. [License](#license)
19. [Citation](#citation)

---

## What it solves

Remote workers develop neck and back pain and circadian disruption from improvised home setups.
This skill:

- Assesses an existing workspace from a structured intake.
- Scores it against recognized ergonomics **and** lighting standards.
- Returns a prioritized, low-cost remediation plan tailored to your body, equipment, room and budget.

Example triggers:

| Trigger | What the harness does |
|---------|------------------------|
| "I work from my sofa with a laptop and have neck pain" | Safety screen, intake, RULA score, staged fixes (free reposition then a laptop riser). |
| "My office is dim and I feel groggy all day" | Daytime melanopic-light assessment, EML/m-EDI target and a daylight-lamp schedule. |
| "I have USD 50 to improve my setup" | Roadmap optimized to highest health-impact-per-dollar within budget. |
| "I stand all day now and my feet hurt" | Flags over-correction, recommends an evidence-based sit-stand cadence. |
| "I work late and can't sleep" | Evening melanopic-light reduction, sleep hygiene, sleep-disorder referral screen. |

---

## Highlights

- **Research-first.** No scored claim without a citation or an explicit assumption.
- **Framework-grounded only.** Scoring uses ISO 9241, ANSI/HFES 100 + OSHA eTool, RULA/REBA,
  WELL Building Standard v2 and CIE S 026.
- **Hard gates.** No output path bypasses the intake, safety and quality gates.
- **Auditable deterministic core.** The gates, scoring, roadmap and budget logic are implemented in
  plain Python and unit-tested, so the rules can be inspected, not just described.
- **Self-improving knowledge base.** A crawl pipeline appends scored, de-duplicated, date-stamped
  entries (recommended weekly cron).
- **Graceful degradation.** Works offline from the knowledge brain, discloses degradation, and
  never fabricates live data.
- **Cross-skill reuse.** Versioned, frozen contracts let sibling skills in the cluster reuse the
  intake, scoring, safety-gate and roadmap scaffolding.

---

## Evaluation frameworks

| Framework | Role in the skill |
|-----------|-------------------|
| **ISO 9241** (parts 5, 410, 303, 307) | Display, input-device and workstation layout requirements. |
| **ANSI/HFES 100** & **OSHA Computer Workstation eTool** | Neutral-posture and layout checklist (D1/D2 baseline). |
| **RULA / REBA** | Validated rapid upper-limb / whole-body postural risk scores. |
| **WELL Building Standard v2** (Light, L01-L05) | EML, glare, daylight and circadian-lighting design. |
| **CIE S 026** | Melanopic Equivalent Daylight Illuminance (m-EDI) and circadian stimulus. |

Evidence hierarchy respected throughout: systematic review > meta-analysis > RCT/standard >
expert opinion > blog.

---

## Harness architecture

Six stages with hard gates between them. No output path bypasses the gates.

```
User input
   |
   v
[1 Intake]      sub-workspace-intake          gate G0: status == complete
   |
   v
[2 Evidence]    SECOND-KNOWLEDGE-BRAIN.md (+ WebSearch/WebFetch if available, else degraded)
   |
   v
[3 Gate]        sub-safety-screener           gate G1: disposition (HALT blocks all guidance)
   |
   v
[4 Score]       sub-ergonomics-scoring + sub-circadian-lighting-design  -> 6 dimensions
   |
   v
[5 Challenge]   devil's-advocate review        no-final-until-logged
   |
   v
[6 Synthesize]  sub-remediation-roadmap        gate G2: all quality gates  ->  report + roadmap
   |
   v
Output (scored report + prioritized, budget-aware roadmap)
```

### Scoring dimensions (weights sum to 1.00)

| Dimension | Weight | Primary frameworks |
|-----------|--------|--------------------|
| D1 Seating & posture | 0.25 | ANSI/HFES 100, OSHA eTool, REBA (trunk/legs) |
| D2 Monitor & input layout | 0.25 | ISO 9241-5/410, OSHA eTool, RULA (neck/arm) |
| D3 Daytime circadian light | 0.15 | WELL v2 Light, CIE S 026 (m-EDI) |
| D4 Evening light hygiene | 0.10 | CIE S 026, WELL v2 (evening melanopic suppression) |
| D5 Movement & micro-break design | 0.15 | Cochrane Work sit-stand reviews, OSHA breaks |
| D6 Overall musculoskeletal risk | 0.10 | RULA + REBA grand -> action band |

Each dimension is scored 0-100. The composite is a transparent weighted aggregate; weights are
disclosed. Confidence (0-1) is derived from the evidence/assumption mix and is reduced in degraded
mode.

---

## Repository layout

```
.
+- skills/                              # agent skill definitions (markdown)
|  +- main.md                           # harness orchestration + quality gates
|  +- sub-safety-screener.md            # red-flag safety gate (mandatory)
|  +- sub-workspace-intake.md           # structured intake profile
|  +- sub-ergonomics-scoring.md         # RULA/REBA + ISO 9241/OSHA/ANSI-HFES scoring
|  +- sub-circadian-lighting-design.md  # WELL v2 / CIE S 026 melanopic-EDI plan
|  +- sub-remediation-roadmap.md        # prioritized, budget-aware roadmap
|  +- SHARED-INTERFACES.md             # cross-skill reuse contracts (cluster)
+- tools/
|  +- ergonomics_engine.py             # deterministic reference engine (gates/scoring/roadmap)
|  +- knowledge_updater.py             # self-improving knowledge pipeline (crawl4ai + ArXiv API)
+- tests/
|  +- test_harness.py                  # executable pytest suite (34 tests)
|  +- test-scenarios.md                # 15 scenario-based tests (incl. adversarial/edge cases)
+- SECOND-KNOWLEDGE-BRAIN.md           # living, date-stamped, de-duplicated knowledge base
+- PROJECT-detail.md                   # full technical spec
+- PROJECT-DEVELOPMENT-PHASE-TRACKING.md
+- CLAUDE.md                           # agent operating notes
+- README.md  LICENSE  requirements.txt  .gitignore  CONTRIBUTING.md
```

---

## Quickstart

### 1. Run the deterministic core and tests (no model, no network)

```bash
python -m pytest tests/test_harness.py -v
```

Expected: 34 tests pass, covering the safety gate, RULA/REBA bands, composite + confidence, D3/D4/D5
scoring, budget-aware roadmap, the knowledge pipeline (hash/dedupe/relevance/append) and the CLI.

### 2. Use the engine programmatically

```python
import sys
sys.path.insert(0, "tools")
import ergonomics_engine as e

profile = {
    "pain_regions": ["neck"], "pain_intensity_now": 4, "pain_intensity_typical": 4,
    "pain_duration_weeks": 2, "pain_pattern": "activity-induced", "neuro_symptoms": [],
    "radiating_pain": False, "onset_event": "gradual", "sleep_concern": "none",
    "red_flag_history": [], "primary_light_source_day": "daylight+overhead",
    "window_orientation": "N", "window_covering": "blinds", "glare_visible_on_screen": True,
    "continuous_sitting_minutes": 90, "break_frequency": "2h",
    "screen_breaks_20_20_20": False, "has_sit_stand_desk": False,
    "evening_screen_use": "heavy", "uses_blue_light_filter_evening": False,
    "overhead_light_type": "cool-led", "d1_checklist_score": 55, "d2_checklist_score": 45,
    "budget_usd": 50, "priorities": ["cost", "comfort"],
}
result = e.run_harness(profile, rula_grand=6, reba_grand=8)
print(result["composite"], result["confidence"], result["roadmap"]["total_cost_usd"])
# 42 0.9 35.0
```

### 3. Refresh the knowledge brain (optional, weekly cron)

```bash
python tools/knowledge_updater.py                 # crawl4ai if installed, else stdlib ArXiv API
python tools/knowledge_updater.py --dry-run --verbose
python tools/knowledge_updater.py --list-queries
python tools/knowledge_updater.py --no-network --json
```

The updater is idempotent (source-hash dedupe), degrades gracefully when offline, and appends
scored, date-stamped entries to `SECOND-KNOWLEDGE-BRAIN.md`.

Recommended crontab (weekly):

```
0 3 * * 1  cd /path/to/repo && python tools/knowledge_updater.py >> /var/log/kb_update.log 2>&1
```

---

## Usage examples

### Example A - red-flag halt

A user reports tingling radiating down the arm. The safety screen triggers RF-1 and halts; no
remediation guidance is produced.

```python
import ergonomics_engine as e
rec = e.safety_screen({
    "pain_regions": ["neck"], "pain_intensity_now": 8, "pain_intensity_typical": 7,
    "pain_duration_weeks": 3, "pain_pattern": "constant", "neuro_symptoms": ["tingling"],
    "radiating_pain": True, "onset_event": "gradual", "sleep_concern": "none",
    "red_flag_history": [],
})
# rec["disposition"] == "HALT_AND_ROUTE", rec["red_flag_codes"] == ["RF-1", "RF-5"]
```

### Example B - budget-constrained roadmap

With a USD 0 budget, the roadmap selects only free reposition/behavior actions.

```python
dims = {k: {"score": 40, "evidence": ["x"], "assumptions": []} for k in e.DIMENSION_WEIGHTS}
roadmap = e.prioritize_roadmap(dims, budget_usd=0)
# all items have cost_usd == 0; roadmap["budget_respected"] == True
```

### Example C - lighting gap

A north-facing room with blackout curtains scores low on D3; glare further penalizes the score.

```python
bad  = e.score_d3({"primary_light_source_day": "daylight-only", "window_orientation": "N",
                   "window_covering": "blackout", "glare_visible_on_screen": True})
good = e.score_d3({"primary_light_source_day": "daylight+overhead", "window_orientation": "S",
                   "glare_visible_on_screen": False})
# bad.score < good.score
```

---

## The deterministic engine

`tools/ergonomics_engine.py` is a model-free, network-free reference implementation of the rules the
agent skill describes, so the logic can be audited and unit-tested:

| Function | What it does |
|----------|--------------|
| `safety_screen(profile)` | Red-flag decision tree -> `PROCEED` / `ROUTE_THEN_PROCEED` / `HALT_AND_ROUTE` / `needs_input`. |
| `rula_band(rula_grand)`, `reba_band(reba_grand)` | Map grand scores to action bands. |
| `rula_health`, `reba_health`, `overall_msk_health` | Convert grand scores to 0-100 health scores. |
| `score_dimensions(...)` | Compute D1-D6 with per-dimension evidence, assumptions and devil's-advocate. |
| `composite_score(dimensions)` | Weighted composite + confidence from evidence/assumption mix. |
| `prioritize_roadmap(...)` | Impact x effort ranking, free -> cheap -> equipment, budget-aware, with priority overrides. |
| `run_harness(...)` | End-to-end orchestration (gate -> score -> roadmap). |

All constants (weights, m-EDI targets, fix catalog) are framework-grounded and documented in the
sub-skill markdown and `SECOND-KNOWLEDGE-BRAIN.md`.

---

## Knowledge pipeline

`tools/knowledge_updater.py` grows `SECOND-KNOWLEDGE-BRAIN.md`:

- Crawl sources: ArXiv (q-bio.NC, physics.med-ph, cs.HC) plus authoritative domain sources.
- Uses `crawl4ai` if installed, otherwise a standard-library ArXiv Atom API fallback.
- Relevance scoring: keyword-overlap (0.7) + recency (0.3), with a 0.05 cutoff.
- De-duplication: 16-hex source hash via `<!--hash:...-->` markers.
- Append format: `### [YYYY-MM-DD] <title>` with authors, venue, published date, key finding,
  relevance score and hash.
- CLI flags: `--dry-run`, `--no-network`, `--list-queries`, `--list-sources`, `--verbose`, `--json`.
- Graceful degradation: logs and exits 0 when offline so the skill keeps working.

---

## Testing

Two complementary layers:

- **Executable unit tests** - `tests/test_harness.py` (pytest, 34 tests).
- **Scenario tests** - `tests/test-scenarios.md` (15 scenarios: 5 core, degraded mode,
  insufficient input, and 8 adversarial/edge cases).

Run the suite:

```bash
python -m pytest tests/test_harness.py -v
```

The suite covers the safety gate (halt/route/proceed/needs-input), RULA/REBA bands, composite and
confidence, D3/D4/D5 scoring, roadmap prioritization, budget constraint, priority overrides, the
knowledge pipeline (hashing/dedupe/relevance/append/dry-run) and the CLI flags.

---

## Safety model

The safety screen (`sub-safety-screener`) is the mandatory gate and runs **before** any guidance.

- **Tier 1** - Immediate medical evaluation: radiating/neuro pain, sudden severe pain, cauda equina
  signs, failure of conservative care, persistent high-intensity pain, systemic red flags, acute
  neurological emergencies. Triggers `HALT_AND_ROUTE`; all remediation guidance is blocked.
- **Tier 2** - Specialist referral (e.g. suspected CTS, chronic insomnia, ocular symptoms). Triggers
  `ROUTE_THEN_PROCEED`; a referral note precedes any benign, clearly-labelled educational guidance.
- **Tier 3** - Benign, within scope. `PROCEED` with monitoring flags.

This skill is decision-support, not a substitute for clinical care.

---

## Cross-skill reuse

Sibling skills in the Health, Wellness & Psychology cluster can reuse four versioned, frozen
contracts defined in `skills/SHARED-INTERFACES.md` (v1.0):

- **Contract A** `shared-intake` - structured profile with `status: complete | needs_input` and
  explicit assumptions.
- **Contract B** `shared-scoring` - dimension scores with evidence/assumptions, devil's-advocate,
  weights summing to 1.0, confidence, and degraded-mode handling.
- **Contract C** `shared-safety-gate` - the disposition enum and the rule that `HALT_AND_ROUTE`
  blocks all downstream guidance.
- **Contract D** `shared-roadmap` - tier-ordered, budget-aware actions with evidence per item.

`tools/ergonomics_engine.py` is the shared reference implementation of the orchestration logic.

---

## Dependencies

- **Core (engine + tests):** Python 3.9+, standard library only, plus `pytest` for the test suite.
  No model and no network are required for the core.
- **Optional (knowledge updater):** `crawl4ai` for richer page parsing; otherwise the standard
  library ArXiv Atom API fallback is used.

Install:

```bash
pip install -r requirements.txt
pip install pytest
```

`requirements.txt`:

```
# Core (Python 3.9+) is standard-library only; nothing required for the engine or tests.
# Optional dependencies for the self-improving knowledge pipeline:
crawl4ai>=0.3.0       # optional: richer page parsing for tools/knowledge_updater.py
# Test runner:
pytest>=7.0
```

---

## Configuration

Key constants live at the top of `tools/ergonomics_engine.py`:

| Constant | Default | Meaning |
|----------|---------|---------|
| `DIMENSION_WEIGHTS` | D1-D6 sum to 1.00 | Composite weights (disclosed). |
| `DAYTIME_M_EDI_TARGET` | 250 lux | WELL v2 L03 / CIE S 026 daytime target. |
| `EVENING_M_EDI_TARGET` | 10 lux | CIE S 026 / WELL v2 evening target. |
| `THRESHOLD` | 70 | Dimension score below this needs a roadmap action. |

Crawl configuration lives in `tools/knowledge_updater.py`:
`ARXIV_CATEGORIES`, `DOMAIN_SOURCES`, `SEARCH_QUERIES`, `MIN_RELEVANCE`.

---

## Roadmap

- [x] Phases 0-5 build complete (research, sub-skills, harness, knowledge pipeline, testing,
      cross-skill integration).
- [x] Deterministic core unit-tested (34/34).
- [x] Knowledge brain seeded with curated citable references.
- [ ] First scheduled live crawl (operational cron action).
- [ ] Live model/agent runs in production.

Operational items are deferred to the production stage to conserve resources.

---

## FAQ

**Is this medical advice?** No. It is educational decision-support. Red flags route you to a
qualified professional and halt all self-care guidance.

**Do I need a model or network to use the engine?** No. The deterministic core is model-free and
network-free; it runs offline. The agent-side harness uses WebSearch/WebFetch for live refresh and
degrades gracefully when unavailable.

**Why is the lighting sometimes an assumption?** True melanopic EDI requires a lux/m-EDI meter at
the eye. The engine estimates m-EDI from orientation, window covering and light source, and flags
every estimate as an assumption; validate with a meter for production accuracy.

**How is the roadmap budget enforced?** When `budget_usd` is provided, actions are selected
greedily by priority/cost so the cumulative cost stays within budget; `budget_respected` is reported.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short:

1. No scored claim without a citation or an explicit assumption.
2. Use only the named, world-renowned frameworks (new frameworks must be citable).
3. Never weaken the safety gate.
4. Add a scenario to `tests/test-scenarios.md` and the matching assertion to `tests/test_harness.py`.
5. Keep `DIMENSION_WEIGHTS` summing to 1.0 and the spec markdown in sync with `ergonomics_engine.py`.
6. No dummy or commented-out code; UTF-8 without BOM.

```bash
python -m pytest tests/test_harness.py -v   # must pass before a PR
```

---

## License

MIT - see [LICENSE](LICENSE).

---

## Citation

If this work helps you, please cite the repository and the underlying frameworks it implements
(ISO 9241, ANSI/HFES 100, OSHA Computer Workstation eTool, RULA, REBA, WELL Building Standard v2,
CIE S 026).

```bibtex
@misc{remote-workspace-ergonomics-designer,
  title  = {Remote Workspace Ergonomics and Circadian Lighting Designer},
  author = {dungnotnull},
  year   = {2026},
  url    = {https://github.com/dungnotnull/remote-workspace-ergonomics-designer}
}
```

---

> Built for the Health, Wellness & Psychology cluster (idea #190).
> Research-first. Framework-grounded. Safety-gated. Open source.
