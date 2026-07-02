# CLAUDE.md - Remote Workspace Ergonomics & Circadian Lighting Designer

**Skill name:** `remote-workspace-ergonomics-designer`
**Source idea:** #190 (ideas.md)
**Cluster:** Health, Wellness & Psychology (`health-wellness`)
**Tagline:** Designs a home workstation for musculoskeletal health and circadian-aligned lighting, scored against recognized ergonomics and lighting standards.
**Current phase:** Build complete (Phases 0-5). Operational stage deferred (live crawl/model runs per directive).

## Problem This Skill Solves
Remote workers develop neck/back pain and circadian disruption from improvised home setups. This skill assesses an existing workspace, scores it against ergonomics and lighting standards, and returns a prioritized, low-cost remediation plan tailored to the user's body, equipment and room.

## Harness Flow Summary
1. **Intake** -> `sub-workspace-intake` gathers structured inputs (gate G0: status==complete).
2. **Research / evidence sync** -> consult `SECOND-KNOWLEDGE-BRAIN.md`; refresh via WebSearch/WebFetch when available; degraded mode when offline.
3. **Gate** -> safety screen (`sub-safety-screener`) runs before analysis (gate G1: disposition).
4. **Analysis / scoring** -> `sub-ergonomics-scoring` + `sub-circadian-lighting-design` score against the named frameworks.
5. **Challenge** -> devil's-advocate review stress-tests assumptions and evidence (no-final-until-logged).
6. **Synthesize** -> `sub-remediation-roadmap` produces the scored deliverable + prioritized roadmap (gate G2: all quality gates).

**Safety gate:** `sub-safety-screener` MUST run before any guidance is produced. Red-flag findings route the user to a qualified professional; this skill is decision-support, not a substitute for professional care.

## Sub-skills
- `skills/sub-safety-screener.md` - Screen for red-flag symptoms (radiating pain, numbness, severe RSI, sleep-disorder red flags) that require a clinician, before issuing any self-care guidance.
- `skills/sub-workspace-intake.md` - Capture anthropometrics, equipment, room geometry, window orientation, current pain map and work pattern into a structured profile.
- `skills/sub-ergonomics-scoring.md` - Score posture and layout via RULA/REBA + ISO 9241/OSHA/ANSI-HFES into a multi-dimensional ergonomics score.
- `skills/sub-circadian-lighting-design.md` - Assess daytime/evening melanopic light exposure against WELL/CIE targets and design a fixture + schedule plan.
- `skills/sub-remediation-roadmap.md` - Prioritize fixes by health-impact vs cost/effort (free reposition -> cheap accessory -> equipment purchase).
- `skills/SHARED-INTERFACES.md` - v1.0 cross-skill reuse contracts (intake/scoring/safety-gate/roadmap) for the `health-wellness` cluster.

## Evaluation Frameworks (world-renowned, citable)
- **ISO 9241** (parts 5, 410, 303, 307) - display, input-device and workstation layout.
- **ANSI/HFES 100** & **OSHA Computer Workstation eTool** - neutral posture, monitor height, chair and keyboard placement.
- **RULA / REBA** - validated rapid upper-limb / whole-body postural assessment scores.
- **WELL Building Standard v2 (Light concept L01-L05)** - equivalent melanopic lux, glare and circadian lighting design.
- **CIE S 026** - melanopic Equivalent Daylight Illuminance (m-EDI) and circadian stimulus.

## Tools
- `tools/ergonomics_engine.py` - deterministic reference implementation of the safety gate, RULA/REBA bands, composite+confidence, D3/D4/D5 scoring and the budget-aware roadmap. Importable, unit-tested (no model, no network).
- `tools/knowledge_updater.py` - crawl4ai + stdlib ArXiv API pipeline that grows `SECOND-KNOWLEDGE-BRAIN.md` (recommended weekly cron; idempotent; degrades gracefully).
- `WebSearch`, `WebFetch` - live evidence and trend updates (graceful degradation to the knowledge brain when unavailable).
- `Read`, `Write`, `Bash`.

## Tests
- `tests/test_harness.py` - 34 executable tests (pytest) covering gates, scoring, roadmap, budget, knowledge pipeline and CLI.
- `tests/test-scenarios.md` - 15 scenario-based tests (core + degraded mode + insufficient input + 8 adversarial/edge cases).
- Run: `python -m pytest tests/test_harness.py -v`

## Knowledge Sources
- ArXiv categories: q-bio.NC, physics.med-ph, cs.HC.
- [PubMed (occupational ergonomics)](https://pubmed.ncbi.nlm.nih.gov/) - peer-reviewed RCTs and reviews.
- [OSHA Computer Workstations eTool](https://www.osha.gov/etools/computer-workstations) - authoritative workstation checklist.
- [WELL Building Standard](https://standard.wellcertified.com/) - light & ergonomics concept requirements and EML targets.
- [CIE (International Commission on Illumination)](https://cie.co.at/) - photometric standards incl. melanopic EDI.
- [Cochrane Work reviews](https://work.cochrane.org/) - systematic reviews of workplace interventions.

## Build Status
- [x] All phases (0-5) complete; production-grade; opensource-ready.
- [x] Deterministic core unit-tested (34/34 passing).
- [x] Knowledge brain seeded with curated citable references.
- [ ] First scheduled live crawl (operational/production stage - deferred to conserve resources).
- [ ] Live model/agent runs in production (deferred per directive).

## Related Root Docs
- `PROJECT-detail.md` - full technical spec.
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` - phase roadmap (100% complete).
- `SECOND-KNOWLEDGE-BRAIN.md` - living domain knowledge base.
- `README.md`, `CONTRIBUTING.md`, `LICENSE`, `requirements.txt` - opensource essentials.
