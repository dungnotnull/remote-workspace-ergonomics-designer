# Contributing - Remote Workspace Ergonomics & Circadian Lighting Designer

Thank you for contributing! This project is research-first, evidence-driven and framework-grounded.
All contributions must respect that discipline.

## Core principles
1. **No scored claim without a citation or an explicit assumption.**
2. **Framework-grounded only.** Scoring uses the named, world-renowned frameworks
   (ISO 9241, ANSI/HFES 100 + OSHA eTool, RULA/REBA, WELL v2, CIE S 026). New frameworks must be
   citable and world-renowned.
3. **Safety first.** The safety gate (`sub-safety-screener`) is mandatory; red flags halt guidance.
   Never weaken the gate.
4. **Evidence hierarchy:** systematic review > meta-analysis > RCT/standard > expert opinion > blog.
5. **No dummy or commented-out code.** Production-grade only.

## Adding a test scenario
1. Add the scenario to `tests/test-scenarios.md` with input, expected behavior, frameworks
   exercised, gate under test and pass criteria.
2. Add the matching executable assertion to `tests/test_harness.py` (against
   `tools/ergonomics_engine.py` or `tools/knowledge_updater.py`).
3. Run `python -m pytest tests/test_harness.py -v` and ensure all tests pass.

## Changing scoring logic
- Update `tools/ergonomics_engine.py` AND the matching sub-skill markdown together so the spec and
  the implementation stay in sync.
- Keep `DIMENSION_WEIGHTS` summing to 1.0 (asserted by the test suite).
- Bump the `SHARED-INTERFACES.md` contract version if any frozen input/output shape changes; record
  it in a `CHANGELOG.md`.

## Updating the knowledge brain
- Prefer the pipeline: `python tools/knowledge_updater.py`. Do not hand-edit hashes.
- Curated seeds may be added directly with a `<!--hash:...-->` line and a relevance score.
- Every entry needs a citation (DOI/URL) and a date stamp.

## Pull request checklist
- [ ] Tests pass: `python -m pytest tests/test_harness.py -v`.
- [ ] Every new scored claim cites a source or states an assumption.
- [ ] Safety gate behavior unchanged or strengthened.
- [ ] No dummy/commented-out code; UTF-8 without BOM.
- [ ] README / docs updated where behaviour changed.
