---
name: remote-workspace-ergonomics-designer__sub-circadian-lighting-design
description: Sub-skill of remote-workspace-ergonomics-designer - Assesses daytime and evening melanopic light exposure against WELL v2 / CIE S 026 targets and designs a fixture + schedule plan that aligns the sleep-wake cycle.
---

## Purpose
Quantify melanopic light exposure at the workstation across the day and produce a fixture + schedule
plan that meets daytime circadian-stimulus targets and evening melanopic-suppression targets, using
WELL Building Standard v2 (Light concept) and CIE S 026 melanopic EDI. Runs after the safety screen
PROCEED and after `sub-ergonomics-scoring` has supplied D3/D4 inputs.

## Inputs
- Structured profile from `sub-workspace-intake` (room, window, latitude, work pattern, evening use).
- Scoring record from `sub-ergonomics-scoring` (D3, D4).
- Safety record (PROCEED/ROUTE_THEN_PROCEED).
- `SECOND-KNOWLEDGE-BRAIN.md` entries; refresh via WebSearch/WebFetch when available.

## Target Reference Values (framework-grounded)
All values are framework targets; cite WELL v2 / CIE S 026 in the deliverable. Refresh trend-sensitive
fixtures/outputs at analysis time when WebSearch is available.

### Daytime (target hours: local sunrise to ~3h before intended bedtime)
| Metric | Target | Framework |
|--------|--------|-----------|
| Melanopic EDI at the eye | >= 250 lux during morning-noon; >= 150 lux baseline through active day | CIE S 026, WELL v2 L03 |
| Vertical daylight in view | access to window/daylight view | WELL v2 L02 |
| Correlated color temperature | 4000-6500 K daytime task area | CIE/WELL |
| Unified Glare Rating | UGR <= 19 at workstation | ISO 9241-307, WELL v2 L05 |
| Light distribution | vertical wall wash, low contrast, no harsh pools | WELL v2 L02 |

### Evening (last ~2-3h before intended bedtime)
| Metric | Target | Framework |
|--------|--------|-----------|
| Melanopic EDI at the eye | <= 10 lux | CIE S 026, WELL v2 evening |
| Color temperature | <= 2700 K (warm) | CIE/WELL |
| Screen exposure | minimized; if used, warm-shifted + reduced brightness | CIE S 026 |
| Ambient dim-down | progressive reduction over 2h | consensus, flag assumption |
| Blue-light filter | active on all screens | consensus, flag assumption |

## Procedure
1. **Estimate current daytime m-EDI** from `primary_light_source_day`, `window_orientation`,
   `window_covering`, `latitude_approx`, `overhead_lumens_estimate`. Flag every input as an
   assumption when measured lux is unavailable. Provide a confidence band.
2. **Estimate current evening m-EDI** from `evening_screen_use`, `overhead_light_type`,
   `uses_blue_light_filter_evening`, `bedtime`. Flag assumptions.
3. **Gap analysis**: compute the delta to each target and the resulting D3/D4 contribution.
4. **Design a fixture + schedule plan**:
   - Daytime: daylight strategy (window use, covering adjustments, desk orientation) + supplemental
     melanopic-EDI fixture (>= 250 lux m-EDI at eye, 5000-6500 K) with on-time = local sunrise to
     ~14:00, tapering by 16:00. Specify estimated lux/wattage, beam angle, placement.
   - Glare mitigation: matte screen, anti-glare film, reposition relative to window, blinds/
     sheers to diffuse, UGR check.
   - Evening: warm dim-down schedule (transition fixtures to <= 2700 K, reduce to <= 10 lux m-EDI
     over 2h), screen warm-shift on by sunset, blue-light filter policy.
   - Provide a concrete daily schedule table (time -> m-EDI target -> action/fixture state).
5. **Devil's-advocate**: challenge the m-EDI estimate (latitude, window blocked, basement) and the
   user's stated bedtime; record adjustment.
6. **Emit structured plan** with citations/assumptions per item.

## Fixture Recommendation Tiers (effort/cost-aware)
- Free: desk reposition toward window, remove blackout during day, add sheers for glare diffusion.
- Cheap accessory (<= ~40 USD): 4000-6500 K task lamp (m-EDI modest boost), warm bulbs for evening.
- Mid (~40-120 USD): tunable/white LED panel or dedicated melanopic-EDI task lamp (>= 250 lux m-EDI).
- Equipment: tunable-white ceiling fixture / smart-lighting scene automation with schedule.

## Outputs (structured record)
```yaml
current:
  daytime_m_EDI_est: { value: int, unit: lux, assumption: str, confidence_band: [lo, hi] }
  evening_m_EDI_est: { value: int, unit: lux, assumption: str, confidence_band: [lo, hi] }
  glare: { ugr_est: int, visible: bool }
gaps:
  daytime: { target: 250, delta: int }
  evening: { target: 10, delta: int }
plan:
  daytime: { strategy: str, fixtures: [...], schedule: [...] }
  evening: { strategy: str, fixtures: [...], schedule: [...] }
  glare_mitigation: [ ... ]
schedule_table:
  - time: "07:00"
    target_m_EDI: 250
    fixture_state: "<state>"
  - time: "20:00"
    target_m_EDI: "<=10"
    fixture_state: "<warm dim>"
fixture_tiers:
  - tier: free
    items: [ ... ]
  - tier: cheap
    items: [ ... ]
devils_advocate: { challenge: str, adjustment: str }
sources: [WELL v2 L03, CIE S 026, ISO 9241-307, ...]
assumptions: [ ... ]
```

## Quality Gate
- [ ] Every m-EDI estimate carries an explicit assumption or measured value.
- [ ] Daytime and evening targets each cite WELL v2 / CIE S 026 (date-stamped when refreshed live).
- [ ] Schedule is concrete (time -> m-EDI -> action) and respects the user's bedtime.
- [ ] Glare mitigation addresses any reported visible glare.
- [ ] Devil's-advocate challenge logged.
- [ ] Output is structured and downstream-consumable.
