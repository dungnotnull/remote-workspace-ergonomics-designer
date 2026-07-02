---
name: remote-workspace-ergonomics-designer__sub-safety-screener
description: Sub-skill of remote-workspace-ergonomics-designer - Screens for red-flag symptoms (radiating pain, numbness, severe RSI, sleep-disorder red flags) that require a clinician before any self-care guidance is produced.
---

## Purpose
Screen for red-flag symptoms that require a qualified professional before any self-care or
remediation guidance is produced. This sub-skill is the **mandatory safety gate** of the harness:
no downstream scoring, lighting design or roadmap may run until this gate has been passed.

It is **decision-support, not a diagnosis** (see Disclaimer). It routes users out of the
self-care flow when clinical evaluation is indicated.

## Inputs (required)
A structured intake record with at least the following fields (collected by `sub-workspace-intake`
or supplied directly by the user). Missing fields must be requested explicitly; never assume.

| Field | Type | Notes |
|-------|------|-------|
| `pain_regions` | list[enum] | neck, upper-back, lower-back, shoulder-L/R, elbow-L/R, wrist-L/R, hand-L/R, hip, knee, foot |
| `pain_intensity_now` | int 0-10 | current NRS |
| `pain_intensity_typical` | int 0-10 | typical/average NRS over last 2 weeks |
| `pain_duration_weeks` | number | how long the problem has persisted |
| `pain_pattern` | enum | constant / intermittent / activity-induced / nocturnal |
| `neuro_symptoms` | list[enum] | none, numbness, tingling, weakness, loss-of-coordination |
| `radiating_pain` | bool | pain radiates below elbow or below knee |
| `onset_event` | enum | gradual / sudden-trauma / sudden-no-trauma / unknown |
| `sleep_concern` | enum | none / difficulty-falling-asleep / difficulty-staying-asleep / excessive-daytime-sleepiness / shift-work |
| `prior_diagnoses` | list[string] | known musculoskeletal / neurological / sleep diagnoses |
| `red_flag_history` | list[enum] | cancer, recent-infection, unexplained-weight-loss, fever, IV-drug-use, prolonged-corticosteroid-use |

## Red-Flag Catalog
The following indicators trigger a **halt-and-route**. Each is mapped to the type of professional
the user should be directed to and the rationale. Indicators are drawn from published clinical
triage guidance for musculoskeletal and sleep disorders (e.g. OSHA symptom-based screening,
Cochrane/ACP low-back-pain triage, ICSD-3 insomnia screening prompts).

### Tier 1 - Immediate medical evaluation (route now, halt all guidance)
| Code | Indicator | Route to | Rationale |
|------|-----------|----------|-----------|
| RF-1 | Radiating pain below the elbow or knee, OR unilateral numbness/tingling/weakness in a dermatomal distribution | Physician (possible radiculopathy / nerve compression) | Neurological deficit requires clinical evaluation; self-care guidance may delay care. |
| RF-2 | Sudden-onset severe pain (NRS >= 7) with no clear mechanism, or acute trauma | Physician / urgent care | Possible fracture, dissection, or acute injury requiring imaging. |
| RF-3 | Loss of bowel/bladder control, saddle anaesthesia, or progressive bilateral leg weakness | Emergency department (possible cauda equina) | Red-flag for cauda equina syndrome - surgical emergency. |
| RF-4 | Severe/worsening symptoms despite >= 2 weeks of conservative change | Physician | Failure of conservative management warrants clinical reassessment. |
| RF-5 | Pain lasting >= 6 weeks and not improving, or pain intensity >= 7 sustained | Physician | Persistent high-intensity pain warrants evaluation before continuing self-care. |
| RF-6 | Unexplained weight loss, fever, night sweats, history of cancer | Physician (possible serious systemic cause) | Systemic red flags require medical work-up before ergonomic advice. |
| RF-7 | Drop attacks, sudden visual loss, sudden severe headache, or loss of coordination | Emergency / neurology | Neurological emergency. |

### Tier 2 - Specialist referral (route before continuing; may offer benign general guidance with disclaimer)
| Code | Indicator | Route to | Rationale |
|------|-----------|----------|-----------|
| RF-8 | Suspected carpal-tunnel-like symptoms (nocturnal hand numbness, thenar distribution) persisting >= 4 weeks | Physician (possible CTS) | Nerve-compression syndrome requiring clinical confirmation. |
| RF-9 | Symptoms provoked only by specific posture but fully resolve off-posture and intensity <= 4 | Ergonomist/physiotherapist | Likely postural; appropriate for this skill with monitoring. |
| RF-10 | Sleep concern present with chronic insomnia (>= 3 nights/week for >= 3 months) or excessive daytime sleepiness | Physician / sleep specialist (ICSD-3 screen) | Possible sleep disorder requiring clinical work-up; screen with STOP-BANG / insomnia prompts. |
| RF-11 | Severe photophobia, eye pain, or sudden vision change | Ophthalmologist | Possible ocular pathology; not a lighting-fix problem. |

### Tier 3 - Proceed with monitoring (benign, within scope)
- Activity-induced, intermittent discomfort; intensity <= 4; fully reversible; no neurological signs;
  duration < 6 weeks; no Tier-1/2 red flags. -> **Proceed** to scoring; flag "monitor and escalate if
  worsening" in the deliverable.

## Procedure
1. **Validate inputs.** Confirm every required field is present and within range. If a required
   field is missing or ambiguous, return `status: needs_input` with the exact missing-field list -
   do not guess. Never infer a red flag is absent because a field was not supplied.
2. **Run the red-flag decision tree** against the catalog above, in Tier order:
   - If **any** Tier-1 indicator present -> `disposition: HALT_AND_ROUTE`, set `route_to`,
     `red_flag_codes`, and `halt_reason`; do **not** produce any remediation guidance.
   - Else if **any** Tier-2 indicator present -> `disposition: ROUTE_THEN_PROCEED`; produce a brief
     professional-referral note first, then may continue to benign, non-clinical general guidance
     only (clearly labelled as educational, not a substitute for the clinical evaluation).
   - Else if only Tier-3 -> `disposition: PROCEED`.
3. **Generate the safety record** (structured, downstream-consumable; no prose-only output).
4. **Attach evidence/citation** for each triggered red flag (the framework/clinical-triage source
   the indicator derives from) or mark it as an explicit clinical-assumption.
5. **Never override the gate.** No other sub-skill may bypass this record.

## Outputs (structured record)
```yaml
status: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE | needs_input
disposition: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE
red_flag_codes: [RF-x, ...]            # empty when PROCEED
route_to: <professional>               # present when disposition != PROCEED
halt_reason: <short clinical rationale>
missing_fields: [field, ...]           # present when status == needs_input
monitor_flags: [string, ...]           # e.g. "escalate if pain worsens or persists >6w"
evidence:                              # per triggered code
  - code: RF-x
    source: <named triage guidance / framework>
    note: <why it triggered>
disclaimer: <standard disclaimer string>
```

## Quality Gate
- [ ] All required inputs present (else `needs_input` returned, never assumed).
- [ ] Every triggered red-flag code is mapped to a route and a citable/assumption-marked rationale.
- [ ] `HALT_AND_ROUTE` produces **no** remediation guidance downstream.
- [ ] Output is structured (not prose-only) and downstream-consumable.
- [ ] Disclaimer present on every disposition.
