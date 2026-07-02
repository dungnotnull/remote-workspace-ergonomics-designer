# SHARED-INTERFACES.md - Cross-Skill Reuse Contracts (Health, Wellness & Psychology cluster)

> `remote-workspace-ergonomics-designer` (idea #190) exposes three reusable sub-skill contracts so
> sibling skills in the `health-wellness` cluster can reuse the same intake, scoring and roadmap
> patterns without re-implementing them. Each contract is a versioned, stable interface: the
> inputs/outputs are frozen; the internal procedure may evolve.

## Why share
The harness pattern (Intake -> Evidence -> Safety gate -> Score -> Devil's advocate -> Roadmap)
and its three reusable sub-skills are domain-agnostic scaffolding. Sibling skills (e.g. a sleep
coach, a posture-coaching skill, a fatigue-management skill) can plug their domain content into the
same scaffolding by conforming to these contracts.

## Versioning
Contracts are versioned `MAJOR.MINOR`. A breaking change to inputs/outputs bumps MAJOR and is
documented in `CHANGELOG`. Internal procedure changes bump MINOR. Current: **v1.0**.

---

## Contract A - `shared-intake` (from `sub-workspace-intake`)
**Purpose:** capture a structured, normalized profile with explicit assumptions; never infer a
required field silently.

**Sibling skill reuse:** replace the field tables with the sibling's domain fields, keep the
"validate -> ask targeted questions for missing required fields -> normalize units -> flag
assumptions -> emit structured record" procedure and the `status: complete | needs_input` output.

### Interface
```yaml
# Input: free-text request + any pre-supplied fields.
# Output:
status: complete | needs_input
missing_fields: [field, ...]      # present iff needs_input
profile:                         # domain-specific structured object
  <domain fields>
derived:                         # each flagged as assumption
  - field: <name>
    value: <value>
    assumption: <method/formula>
normalization_notes: [...]
```
### Stability guarantees (frozen in v1.x)
- The `status` enum and `missing_fields` semantics are frozen.
- Required fields MUST be requested, never assumed.
- Every derived/assumed value MUST carry an `assumption` note.

---

## Contract B - `shared-scoring` (from `sub-ergonomics-scoring`)
**Purpose:** produce a transparent, multi-dimensional, framework-grounded score with per-dimension
evidence/assumptions and a disclosed weighted composite + confidence.

**Sibling skill reuse:** replace the dimensions, weights and frameworks with the sibling's domain
frameworks; keep the "every score cites a source or states an assumption", "weights sum to 1.0 and
are disclosed", "confidence derived from evidence/assumption mix", and the mandatory per-dimension
devil's-advocate challenge.

### Interface
```yaml
dimensions:
  <Dx>: { score: int 0-100, weight: float, framework: [...], evidence: [...],
          assumptions: [...], devils_advocate: { challenge: str, adjustment: str } }
composite: int 0-100
confidence: float 0-1
degraded_mode: bool
sources: [citation, ...]
```
### Stability guarantees (frozen in v1.x)
- Every dimension object MUST have `score`, `weight`, `evidence` OR `assumptions`, and
  `devils_advocate`.
- `weight` values MUST sum to 1.0.
- `confidence` MUST be derivable from the evidence/assumption mix and MUST decrease in
  degraded/offline mode.

---

## Contract C - `shared-safety-gate` (from `sub-safety-screener`)
**Purpose:** a mandatory pre-output gate that halts/routes on domain red flags before any
guidance is produced.

**Sibling skill reuse:** replace the red-flag catalog with the sibling's domain red flags; keep
the Tier model, the `disposition: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE` enum, the
`needs_input` status, and the hard rule that `HALT_AND_ROUTE` blocks all downstream guidance.

### Interface
```yaml
status: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE | needs_input
disposition: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE
red_flag_codes: [...]
route_to: <professional>            # present iff disposition != PROCEED
halt_reason: <rationale>
missing_fields: [...]               # present iff needs_input
monitor_flags: [...]
evidence: [{ code, source, note }]
disclaimer: <standard disclaimer>
```
### Stability guarantees (frozen in v1.x)
- The `disposition` enum is frozen.
- `HALT_AND_ROUTE` MUST block every downstream sub-skill (no remediation guidance).
- `needs_input` MUST be returned (never assumed-absent) when required fields are missing.

---

## Contract D - `shared-roadmap` (from `sub-remediation-roadmap`)
**Purpose:** prioritize actions by impact x effort, grouped into cost tiers, respecting an optional
budget.

### Interface
```yaml
roadmap:
  - rank, tier, id, dimension, action, cost_usd, effort, impact, priority,
    rationale, steps, evidence, monitor_flag
budget_usd: <number | null>
total_cost_usd: <number>
budget_respected: bool
expected_composite_after: int 0-100
safety_monitoring: [...]
devils_advocate: { challenge, adjustment }
sources: [...]
```
### Stability guarantees (frozen in v1.x)
- Tiers ordered free -> cheap -> equipment (or sibling equivalents: lowest cost first).
- `budget_respected` MUST be true when a budget is provided and enforced.
- Every action MUST carry `evidence` (citation or explicit assumption).

---

## Reference implementation
The deterministic core of all four contracts is implemented and unit-tested in
`tools/ergonomics_engine.py` (`safety_screen`, `score_dimensions`, `composite_score`,
`prioritize_roadmap`, `run_harness`). Sibling skills can subclass/replace the framework tables and
red-flag catalog while reusing the engine for the frozen orchestration logic.

## Sibling-skill adoption checklist
- [ ] Adopt Contract A intake shape (status/missing_fields/assumptions).
- [ ] Adopt Contract B scoring shape (dimensions + composite + confidence + devil's advocate).
- [ ] Adopt Contract C safety gate (disposition enum + halt-blocks-downstream).
- [ ] Adopt Contract D roadmap shape (tier order + budget + evidence per action).
- [ ] Reuse `tools/ergonomics_engine.py` orchestration or conform to its I/O contract.
- [ ] Add a per-skill knowledge brain + crawl config (see `tools/knowledge_updater.py`).
