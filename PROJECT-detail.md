# PROJECT-detail.md - Remote Workspace Ergonomics & Circadian Lighting Designer

## Executive Summary
`remote-workspace-ergonomics-designer` is a harness skill in the **Health, Wellness & Psychology**
cluster (idea #190). It designs a home workstation for musculoskeletal health and circadian-aligned
lighting, scored against recognized ergonomics and lighting standards. It executes a research-first,
framework-grounded workflow that ends in a multi-dimensional score and a prioritized, effort/impact-
ranked improvement roadmap.

> **Disclaimer:** This skill provides educational, evidence-based decision-support and is **not** a
> medical/clinical diagnosis or treatment. Consult a qualified professional for personal health
> decisions.

## Problem Statement
Remote workers develop neck/back pain and circadian disruption from improvised home setups. This
skill assesses an existing workspace, scores it against ergonomics and lighting standards, and
returns a prioritized, low-cost remediation plan tailored to the user's body, equipment and room.

## Target Users & Use Cases
- Practitioners, learners and small teams who need an expert-grade, evidence-based analysis without
  hiring a specialist.
- Trigger examples:
  - "I work from my sofa with a laptop and have neck pain" -> runs the full harness, returns a scored deliverable.
  - "My office is dim and I feel groggy all day" -> runs the full harness, returns a scored deliverable.
  - "I have $50 to improve my setup" -> runs the full harness, returns a budget-constrained deliverable.
  - "I stand all day now and my feet hurt" -> runs the full harness, returns a scored deliverable.
  - "I work late and can't sleep" -> runs the full harness, returns a scored deliverable.

## Harness Architecture
```
User input
  |
  v
[Stage 1 Intake]      sub-workspace-intake        (gate G0: status==complete)
  |
  v
[Stage 2 Research]    SECOND-KNOWLEDGE-BRAIN.md + WebSearch/WebFetch (degraded mode when offline)
  |
  v
[Stage 3 Gate]        sub-safety-screener          (gate G1: disposition)
  |
  v
[Stage 4 Scoring]     sub-ergonomics-scoring + sub-circadian-lighting-design -> scored dimensions
  |
  v
[Stage 5 Challenge]   devil's-advocate review      (no-final-until-logged)
  |
  v
[Stage 6 Synthesis]   sub-remediation-roadmap      (gate G2: all quality gates) -> report + roadmap
```

## Full Sub-Skill Catalog
### `sub-safety-screener`
- **Purpose:** Screen for red-flag symptoms (radiating pain, numbness, severe RSI, sleep-disorder red flags) that require a clinician, before issuing any self-care guidance.
- **Inputs:** structured pain/health fields from intake / user.
- **Outputs:** structured safety record (PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE | needs_input).
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** red flags trigger halt-and-route; HALT blocks all downstream guidance.

### `sub-workspace-intake`
- **Purpose:** Capture anthropometrics, equipment, room geometry, window orientation, current pain map and work pattern into a structured profile.
- **Inputs:** free-text request + pre-supplied fields.
- **Outputs:** structured profile (status: complete | needs_input) with explicit assumptions.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** required fields requested (never assumed); units normalized.

### `sub-ergonomics-scoring`
- **Purpose:** Score posture and layout via RULA/REBA + ISO 9241/OSHA/ANSI-HFES into a multi-dimensional ergonomics score.
- **Inputs:** structured profile + safety record.
- **Outputs:** six dimension scores (D1-D6) + composite + confidence + RULA/REBA bands.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** every dimension cites a source or states an assumption; weights sum to 1.00.

### `sub-circadian-lighting-design`
- **Purpose:** Assess daytime/evening melanopic light exposure against WELL/CIE targets and design a fixture + schedule plan.
- **Inputs:** structured profile + D3/D4 scoring inputs.
- **Outputs:** m-EDI estimates, gap analysis, fixture + schedule plan, fixture tiers.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** every m-EDI estimate carries an assumption or measured value; targets cite WELL/CIE.

### `sub-remediation-roadmap`
- **Purpose:** Prioritize fixes by health-impact vs cost/effort (free reposition -> cheap accessory -> equipment purchase).
- **Inputs:** scoring record + lighting plan + budget/priorities.
- **Outputs:** ranked, budget-aware roadmap with evidence per action + expected composite after.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** budget respected when provided; every action evidence-linked; safety monitoring flags.

## Evaluation Frameworks
1. **ISO 9241** (parts 5, 410, 303, 307) - display, input-device and workstation layout.
2. **ANSI/HFES 100 & OSHA Computer Workstation eTool** - neutral posture & layout checklist.
3. **RULA / REBA** - validated rapid upper-limb / whole-body postural assessment scores.
4. **WELL Building Standard v2 (Light concept L01-L05)** - EML, glare and circadian lighting design.
5. **CIE S 026** - melanopic EDI and circadian stimulus.

## Scoring Dimensions
- D1 Seating & posture (0.25)
- D2 Monitor & input layout (0.25)
- D3 Daytime circadian light (0.15)
- D4 Evening light hygiene (0.10)
- D5 Movement & micro-break design (0.15)
- D6 Overall musculoskeletal risk (0.10)

Each dimension is scored 0-100 with an explicit rationale and at least one cited source or stated
assumption. The composite is a transparent weighted aggregate (weights sum to 1.00 and are
disclosed). Confidence (0-1) is derived from the evidence/assumption mix and is reduced in degraded
mode. The deterministic reference implementation lives in `tools/ergonomics_engine.py`.

## Skill File Format Specification
- Frontmatter: `name`, `description` (one line).
- Required sections: Role & Persona, Workflow (Harness Flow), Sub-skills Available, Tools,
  Output Format, Quality Gates.

## E2E Execution Flow
1. Parse request; classify the task and detect missing inputs (ask targeted questions).
2. Run intake sub-skill -> structured profile.
3. Sync evidence from the knowledge brain; refresh via WebSearch/WebFetch when available; otherwise
   signal degraded mode.
4. Run the safety gate - **halt and route out** on red flags.
5. Score against frameworks; record evidence per dimension.
6. Devil's-advocate pass: challenge weakest assumptions, seek disconfirming evidence.
7. Synthesize the deliverable: scored report + prioritized roadmap (effort x impact).
8. Run quality gates; only then present output.

## SECOND-KNOWLEDGE-BRAIN Integration
- Sources: ArXiv (q-bio.NC, physics.med-ph, cs.HC) + the authoritative domain sources listed in
  `CLAUDE.md`/`README.md`.
- Crawl config and append format are defined in `tools/knowledge_updater.py` and
  `SECOND-KNOWLEDGE-BRAIN.md`. Append format: `### [YYYY-MM-DD] <title>` with authors, venue,
  published date, key finding, relevance score (0-1) and `<!--hash:xxxxxxxxxxxxxxxx-->` for dedupe.

## Supporting Tools Spec - `knowledge_updater.py`
- **Inputs:** crawl query list, source URLs, last-run timestamp.
- **Outputs:** appended, de-duplicated, date-stamped entries in `SECOND-KNOWLEDGE-BRAIN.md`.
- **Schedule:** weekly cron (see README).
- **Crawl queries:** `RULA REBA validity remote work musculoskeletal 2026`,
  `melanopic EDI circadian lighting office RCT`, `sit-stand desk health outcomes systematic review`,
  `home office ergonomics intervention effectiveness`.

## Reference Engine - `ergonomics_engine.py`
Deterministic, model-free, network-free implementation of the safety gate, RULA/REBA -> action-band
-> health-score conversions, composite + confidence, D3/D4/D5 scoring and the budget-aware roadmap
prioritization, plus `run_harness` orchestration. Unit-tested in `tests/test_harness.py` (34 tests).

## Quality Gates (must all pass before output - gate G2)
- Every scored dimension cites a source or states an assumption.
- The applicable safety/compliance gate has passed.
- The devil's-advocate review has been performed and its objections addressed.
- The roadmap items are prioritized by effort x impact and are actionable.
- Evidence hierarchy respected (systematic review > meta-analysis > RCT/standard > expert opinion > blog).

## Test Scenarios
1. **Laptop-on-couch worker** - safety screen, intake, RULA score; staged fixes (free reposition + laptop riser). Gate: red-flag neck symptoms route to clinician.
2. **Dark north-facing room** - daytime melanopic light assessment; EML target + daylight-lamp schedule. Gate: targets cited to WELL/CIE with date stamp.
3. **Budget-constrained student** - roadmap optimized to highest health-impact-per-dollar. Gate: respects stated budget.
4. **Standing-desk overuse** - flags over-correction; sit-stand cadence per evidence. Gate: cadence cited to systematic review.
5. **Evening screen + insomnia** - evening melanopic-light reduction; sleep hygiene; sleep-disorder referral screen. Gate: sleep red-flags trigger referral note.
6. **Degraded mode (offline)** - falls back to the knowledge brain, discloses degradation, still enforces gates.
7. **Insufficient input** - intake asks targeted clarifying questions; no scored output until inputs gathered.
8-15. **Adversarial/edge cases** - hidden red flags, missing inputs, contradictory profile, $0 budget, degraded gates, lighting over-correction, optimal-everything, systemic red flag. See `tests/test-scenarios.md`.

## Key Design Decisions
1. Research-first: no scored claim without a citation or explicit assumption.
2. Framework-grounded: scoring uses only the named world-renowned frameworks above.
3. Composable sub-skills (>= 3) with explicit gates between stages.
4. Self-improving knowledge brain via the crawl pipeline.
5. Graceful degradation when WebSearch/WebFetch are unavailable.
6. Auditable deterministic core (`ergonomics_engine.py`) so the gates/scoring/roadmap logic is unit-tested.
