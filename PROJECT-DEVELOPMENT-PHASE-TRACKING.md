# PROJECT-DEVELOPMENT-PHASE-TRACKING.md - Remote Workspace Ergonomics & Circadian Lighting Designer

Idea #190 - `remote-workspace-ergonomics-designer` - Cluster: Health, Wellness & Psychology

## Phase 0 - Research & Skill Architecture
- **Tasks:** map the domain; select world-renowned frameworks; define scoring dimensions; identify authoritative sources.
- **Deliverables:** framework list, source list, scoring rubric.
- **Success criteria:** every scoring dimension maps to a named, citable framework.
- **Evidence:** `SECOND-KNOWLEDGE-BRAIN.md` (frameworks + curated citable references), `PROJECT-detail.md` (scoring dimensions D1-D6 mapped to ISO 9241, ANSI/HFES 100 + OSHA, RULA/REBA, WELL v2, CIE S 026).
- **Status:** 100% Complete.

## Phase 1 - Core Sub-Skills
- **Tasks:** implement intake, the gate sub-skill, the scoring engine and the roadmap builder (>= 3 sub-skills total).
- **Deliverables:** `skills/sub-*.md` files.
- **Success criteria:** each sub-skill has clear inputs/outputs and a quality gate.
- **Evidence:** 5 production-grade sub-skills authored with full input/output schemas, framework rubrics and quality gates:
  `sub-safety-screener.md` (red-flag catalog + decision tree), `sub-workspace-intake.md` (full structured intake form),
  `sub-ergonomics-scoring.md` (RULA/REBA + ISO 9241/OSHA/ANSI-HFES dimension weights & conversion tables),
  `sub-circadian-lighting-design.md` (WELL v2 / CIE S 026 m-EDI targets + fixture/schedule plan),
  `sub-remediation-roadmap.md` (fix catalog + prioritization algorithm).
- **Status:** 100% Complete (5 sub-skills, production-grade).

## Phase 2 - Main Harness + Quality Gates
- **Tasks:** wire the stages in `skills/main.md`; encode the safety gate and the devil's-advocate review.
- **Deliverables:** `skills/main.md`.
- **Success criteria:** no output path bypasses the gates.
- **Evidence:** `skills/main.md` encodes the six-stage flow with hard gates G0 (intake complete), G1 (safety disposition), G2 (all quality gates), the mandatory devil's-advocate protocol (no-final-until-logged), and degraded/offline-mode handling. `HALT_AND_ROUTE` blocks all remediation guidance.
- **Status:** 100% Complete.

## Phase 3 - SECOND-KNOWLEDGE-BRAIN Pipeline
- **Tasks:** author the knowledge brain v1; implement `tools/knowledge_updater.py` (crawl4ai + WebSearch) with de-duplication and date-stamped append.
- **Deliverables:** `SECOND-KNOWLEDGE-BRAIN.md`, `tools/knowledge_updater.py`.
- **Success criteria:** pipeline appends scored, de-duplicated entries; weekly cron documented.
- **Evidence:** `SECOND-KNOWLEDGE-BRAIN.md` seeded with curated citable references (RULA, REBA, ISO 9241, OSHA, ANSI/HFES 100, CIE S 026, WELL v2, Cochrane Work) + DOI/source links and relevance scores. `tools/knowledge_updater.py` hardened to production grade: stdlib-only core, crawl4ai + stdlib ArXiv Atom-API fallback, CLI flags (--dry-run/--no-network/--list-queries/--list-sources/--verbose/--json), source-hash dedupe, recency-boosted relevance scoring, retries, graceful degradation, importable/unit-tested. Weekly cron documented in `README.md`.
- **Status:** 100% Complete (pipeline ready; first live crawl is an operational run, out of scope for build completion).

## Phase 4 - Testing & Validation
- **Tasks:** author >= 5 test scenarios; dry-run the harness against them.
- **Deliverables:** `tests/test-scenarios.md`.
- **Success criteria:** all scenarios pass their gates; edge cases identified.
- **Evidence:** 15 scenarios in `tests/test-scenarios.md` (5 core + degraded mode + insufficient input + 8 adversarial/edge cases). Deterministic core implemented in `tools/ergonomics_engine.py` (safety gate, RULA/REBA bands, composite+confidence, D3/D4/D5 scoring, budget-aware roadmap prioritization, full `run_harness`). Executable suite `tests/test_harness.py` - **34 tests, all passing** - covers gates, scoring, roadmap, budget, knowledge pipeline (hash/dedupe/relevance/append) and CLI.
- **Status:** 100% Complete (incl. adversarial/edge cases).

## Phase 5 - Integration & Cross-Skill Wiring
- **Tasks:** connect shared cluster sub-skills (intake/scoring/roadmap) for reuse across the `health-wellness` cluster.
- **Deliverables:** documented shared-sub-skill interfaces.
- **Success criteria:** sibling skills can reuse this skill's intake/scoring patterns.
- **Evidence:** `skills/SHARED-INTERFACES.md` (v1.0) defines four versioned, frozen contracts - Contract A `shared-intake`, Contract B `shared-scoring`, Contract C `shared-safety-gate`, Contract D `shared-roadmap` - with stability guarantees and a sibling-skill adoption checklist. `tools/ergonomics_engine.py` is the shared reference implementation of the orchestration logic. Cross-skill reference wired into `skills/main.md`.
- **Status:** 100% Complete.

## OpenSource Readiness (cross-cutting)
- `README.md`, `LICENSE` (MIT), `requirements.txt`, `.gitignore`, `CONTRIBUTING.md` authored.
- All Python modules parse and import; full pytest suite green (34/34).
- All markdown UTF-8 without BOM; no dummy/commented-out code.

## Effort Estimate
| Phase | Effort |
|------|--------|
| 0 Research | 0.5 d |
| 1 Sub-skills | 1.0 d |
| 2 Harness | 0.5 d |
| 3 Knowledge pipeline | 0.5 d |
| 4 Testing | 0.5 d |
| 5 Integration | 0.5 d |

## Overall Build Status
**100% Complete** - all phases (0-5) done; production-grade, opensource-ready, deterministic core
unit-tested (34/34). Operational items out of build scope (first scheduled live crawl, live model
runs) are explicitly deferred to the production/operations stage to conserve resources, per project
directive.
