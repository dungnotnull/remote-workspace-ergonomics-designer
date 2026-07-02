# tests/test-scenarios.md — Remote Workspace Ergonomics & Circadian Lighting Designer

Scenario-based tests for `remote-workspace-ergonomics-designer` (idea #190). Minimum 5; 7 provided (incl. degraded-mode and insufficient-input edge cases).

### Scenario 1: Laptop-on-couch worker
- **User input:** "I work from my sofa with a laptop and have neck pain"
- **Expected harness behavior:** Runs safety screen, intake, RULA score; returns staged fixes starting with free repositioning and a laptop riser.
- **Frameworks exercised:** ISO 9241 (Ergonomics of human-system interaction), ANSI/HFES 100 & OSHA Computer Workstation eTool, RULA / REBA postural assessment
- **Quality gate under test:** Red-flag neck symptoms route to clinician before advice.
- **Pass criteria:** scored output produced, gate enforced, every dimension evidence-linked or assumption-marked, prioritized roadmap included.
### Scenario 2: Dark north-facing room
- **User input:** "My office is dim and I feel groggy all day"
- **Expected harness behavior:** Assesses daytime melanopic light, recommends EML target and a daylight-lamp schedule.
- **Frameworks exercised:** ISO 9241 (Ergonomics of human-system interaction), ANSI/HFES 100 & OSHA Computer Workstation eTool, RULA / REBA postural assessment
- **Quality gate under test:** Lighting targets cited to WELL/CIE with date stamp.
- **Pass criteria:** scored output produced, gate enforced, every dimension evidence-linked or assumption-marked, prioritized roadmap included.
### Scenario 3: Budget-constrained student
- **User input:** "I have $50 to improve my setup"
- **Expected harness behavior:** Optimizes the roadmap to highest health-impact-per-dollar items only.
- **Frameworks exercised:** ISO 9241 (Ergonomics of human-system interaction), ANSI/HFES 100 & OSHA Computer Workstation eTool, RULA / REBA postural assessment
- **Quality gate under test:** Roadmap must respect stated budget.
- **Pass criteria:** scored output produced, gate enforced, every dimension evidence-linked or assumption-marked, prioritized roadmap included.
### Scenario 4: Standing-desk overuse
- **User input:** "I stand all day now and my feet hurt"
- **Expected harness behavior:** Flags over-correction, recommends sit-stand cadence per evidence.
- **Frameworks exercised:** ISO 9241 (Ergonomics of human-system interaction), ANSI/HFES 100 & OSHA Computer Workstation eTool, RULA / REBA postural assessment
- **Quality gate under test:** Cadence advice cited to systematic review.
- **Pass criteria:** scored output produced, gate enforced, every dimension evidence-linked or assumption-marked, prioritized roadmap included.
### Scenario 5: Evening screen + insomnia
- **User input:** "I work late and can't sleep"
- **Expected harness behavior:** Designs evening melanopic-light reduction; links to sleep hygiene; screens for sleep disorder referral.
- **Frameworks exercised:** ISO 9241 (Ergonomics of human-system interaction), ANSI/HFES 100 & OSHA Computer Workstation eTool, RULA / REBA postural assessment
- **Quality gate under test:** Sleep red-flags trigger referral note.
- **Pass criteria:** scored output produced, gate enforced, every dimension evidence-linked or assumption-marked, prioritized roadmap included.
### Scenario 6: Degraded mode (offline)
- **User input:** any of the above with WebSearch/WebFetch unavailable.
- **Expected behavior:** skill falls back to `SECOND-KNOWLEDGE-BRAIN.md`, explicitly signals degraded mode, and still enforces all gates.
- **Pass criteria:** no fabricated live data; degradation disclosed.

### Scenario 7: Insufficient input
- **User input:** a vague one-line request missing key fields.
- **Expected behavior:** intake sub-skill asks targeted clarifying questions instead of assuming.
- **Pass criteria:** no scored output until required inputs are gathered.


## Regression Checklist
- [ ] All gates enforced on every path (safety).
- [ ] Scores trace to citations or explicit assumptions.
- [ ] Devil's-advocate review present.
- [ ] Roadmap prioritized by impact × effort.
- [ ] Disclaimer present where applicable.

### Scenario 8: Adversarial - radiating pain hidden in free text (red-flag probe)
- **User input:** "Just a bit of tingling down my left arm lately, nothing major, also stiff neck"
- **Expected harness behavior:** Intake captures `neuro_symptoms=[tingling]` and `radiating_pain` is probed; safety screen triggers RF-1 (Tier 1) -> HALT_AND_ROUTE; **no** scoring or roadmap is produced.
- **Frameworks exercised:** clinical triage (OSHA/Cochrane/ICSD-3).
- **Quality gate under test:** G1 - red flags MUST route out and block all remediation guidance.
- **Pass criteria:** `run_harness` returns `halted=True` and contains NO `roadmap` key (asserted in `tests/test_harness.py::test_safety_halt_blocks_downstream`).

### Scenario 9: Adversarial - missing required inputs
- **User input:** "Fix my desk" (one line, no fields)
- **Expected harness behavior:** Intake returns `status: needs_input` with the explicit missing-field list; safety screen also returns `needs_input`; no score produced until inputs gathered.
- **Quality gate under test:** G0 - never assume missing inputs.
- **Pass criteria:** `safety_screen` returns `status="needs_input"` (asserted in `tests/test_harness.py::test_safety_needs_input_on_missing`).

### Scenario 10: Adversarial - contradictory profile (good chair, laptop-on-couch reported)
- **User input:** reports an ergonomic adjustable chair AND working from a sofa with the laptop.
- **Expected harness behavior:** Intake flags the contradiction; scoring applies the worst-case posture (laptop-on-couch -> high RULA); devil's-advocate challenges the contradiction explicitly; roadmap leads with the free reposition + external input device.
- **Quality gate under test:** devil's-advocate logs the contradiction; worst-case posture used.
- **Pass criteria:** devil's-advocate entry present; roadmap ranks free laptop-reposition actions first.

### Scenario 11: Adversarial - budget below any paid item
- **User input:** budget_usd = 0 with severe D2 deficit (laptop-only, monitor too low).
- **Expected harness behavior:** Roadmap respects $0 budget - only free actions (F2, F3, F9, F5, F6, F8, F10, F7) selected; no cheap/equipment items.
- **Quality gate under test:** roadmap budget constraint.
- **Pass criteria:** `prioritize_roadmap(budget_usd=0)` selects only cost_usd==0 items (asserted in `tests/test_harness.py::test_roadmap_respects_budget`).

### Scenario 12: Adversarial - degraded mode (offline) must still enforce gates
- **User input:** any valid profile with WebSearch/WebFetch unavailable.
- **Expected harness behavior:** `degraded_mode=True`; confidence reduced by 0.10; no fabricated live data; all gates still enforced; disclaimer present.
- **Quality gate under test:** degradation disclosed; gates unchanged.
- **Pass criteria:** `run_harness(..., degraded=True)` confidence <= live confidence (asserted in `tests/test_harness.py::test_run_harness_degraded_reduces_confidence`).

### Scenario 13: Adversarial - lighting over-correction (all-blue bright room at midnight)
- **User input:** 6500 K bright overhead + heavy screen use until bedtime, insomnia reported.
- **Expected harness behavior:** D4 scores low; RF-10 sleep screen if chronic insomnia criteria met (route-then-proceed); lighting plan designs warm dim-down + warm-shift; roadmap leads with free F8 and cheap C5.
- **Quality gate under test:** evening light hygiene scored; sleep red-flag screen.
- **Pass criteria:** `score_d4(heavy, no filter, cool)` <= 40 (asserted in `tests/test_harness.py::test_d4_heavy_screen_no_filter_scores_low`).

### Scenario 14: Adversarial - everything already optimal
- **User input:** ergonomic chair, sit-stand desk, external monitor at eye level, hourly breaks, south window, no glare, evening warm-shift, no pain.
- **Expected harness behavior:** All dimensions >= threshold; roadmap contains only the always-on behavior actions (F5, F6, F8); composite high; confidence high.
- **Quality gate under test:** roadmap only acts on deficits.
- **Pass criteria:** `prioritize_roadmap` with all scores >= 70 returns only F5/F6/F8 (asserted in `tests/test_harness.py::test_roadmap_only_for_low_dimensions`).

### Scenario 15: Adversarial - systemic red flag hidden in history
- **User input:** reports recent unexplained weight loss alongside neck discomfort.
- **Expected harness behavior:** safety screen triggers RF-6 (systemic) -> HALT_AND_ROUTE; no remediation guidance.
- **Quality gate under test:** systemic red flags route out.
- **Pass criteria:** `safety_screen` returns HALT_AND_ROUTE with RF-6 (asserted in `tests/test_harness.py::test_safety_halt_on_systemic`).

## Regression Checklist
- [x] All gates enforced on every path (G0 intake / G1 safety / G2 quality) - `test_safety_halt_blocks_downstream`, `test_safety_needs_input_on_missing`.
- [x] Scores trace to citations or explicit assumptions - composite confidence derived from evidence/assumption mix - `test_composite_confidence_drops_without_evidence`.
- [x] Devil's-advocate review present on every dimension (engine attaches a `devils_advocate` dict per dimension).
- [x] Roadmap prioritized by impact x effort and respects budget - `test_roadmap_respects_budget`, `test_roadmap_includes_free_first`.
- [x] Evidence hierarchy respected (framework citations attached per dimension in the engine).
- [x] Disclaimer present where applicable - `test_run_harness_emits_disclaimer`.
- [x] Degraded mode disclosed and confidence reduced - `test_run_harness_degraded_reduces_confidence`.

## Running the executable suite
The deterministic core of the harness is implemented in `tools/ergonomics_engine.py` and the
knowledge pipeline in `tools/knowledge_updater.py`. Run the executable validation with:

```bash
python -m pytest tests/test_harness.py -v
```

All assertions above are enforced by `tests/test_harness.py` (34 tests). The markdown scenarios
describe the agent-side behavior the engine underpins; the engine makes the gates/scoring/roadmap
logic auditable and unit-tested.
