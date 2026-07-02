---
name: remote-workspace-ergonomics-designer__sub-ergonomics-scoring
description: Sub-skill of remote-workspace-ergonomics-designer - Scores posture and layout against RULA/REBA + ISO 9241/OSHA checklist into a multi-dimensional ergonomics score with per-dimension evidence.
---

## Purpose
Convert the validated workspace profile into a transparent, multi-dimensional ergonomics score.
Scoring is **framework-grounded only**: RULA/REBA for postural load, ISO 9241 + ANSI/HFES 100 +
OSHA Computer Workstation eTool for layout, with every score carrying a citation or explicit
assumption. This sub-skill runs **after** the safety screen has returned PROCEED.

## Inputs
- The complete structured profile from `sub-workspace-intake`.
- The safety record from `sub-safety-screener` (must be `PROCEED` or `ROUTE_THEN_PROCEED`).
- Relevant entries from `SECOND-KNOWLEDGE-BRAIN.md` (refresh via WebSearch/WebFetch when available).

## Dimensions & Weights
The composite uses disclosed weights; dimensions map 1:1 to the named frameworks.

| # | Dimension | Weight | Primary framework(s) |
|---|-----------|--------|----------------------|
| D1 | Seating & posture | 0.25 | ANSI/HFES 100, OSHA eTool, REBA (trunk/legs) |
| D2 | Monitor & input layout | 0.25 | ISO 9241-5/110, OSHA eTool, RULA (neck/upper-arm) |
| D3 | Daytime circadian light | 0.15 | WELL v2 Light, CIE S 026 melanopic EDI |
| D4 | Evening light hygiene | 0.10 | CIE S 026, WELL v2 (evening melanopic suppression) |
| D5 | Movement & micro-break design | 0.15 | Cochrane Work sit-stand reviews, OSHA breaks |
| D6 | Overall musculoskeletal risk | 0.10 | RULA/REBA grand score -> action band |
| | **Total** | **1.00** | |

Each dimension is scored 0-100 (higher = healthier). The composite = sum(weight_i * score_i).

## Scoring Procedure

### D1 - Seating & posture (0-100)
Apply ANSI/HFES 100 + OSHA neutral-posture checklist items; combine with REBA trunk/leg sub-scores.
Checklist (each item pass = +points, partial = half, fail = 0; total scaled to 100):

| Item | Target (neutral) | Source |
|------|------------------|--------|
| Seat pan height | popliteal height +/- 2 cm, feet flat or footrest | OSHA eTool |
| Thigh-trunk angle | 95-120 deg (open hip) | ANSI/HFES 100 |
| Backrest lumbar support | contact at lumbar curve, reclined 100-110 deg | OSHA eTool |
| Knee angle | 90-110 deg, >= 5 cm popliteal clearance | ISO 9241-5 |
| Feet support | flat floor or footrest, no dangling | OSHA eTool |
| Armrest use | shoulders relaxed, elbows 90-120 deg, no contact pressure | OSHA eTool |
| Wrist posture | straight, no ulnar deviation > 15 deg | ISO 9241-410 |
| Trunk recline | 100-130 deg supported | REBA trunk A |

Compute REBA trunk (A: 1=neutral-upright ... 5=flexed>60), leg (B), then table C. Higher REBA =
worse; convert to 0-100 via `score = 100 - (reba_sub * 20)` capped. Merge with checklist via
`D1 = 0.6*checklist + 0.4*reba_derived`.

### D2 - Monitor & input layout (0-100)
ISO 9241-5 (display) + ISO 9241-410 (input) + OSHA + RULA neck/upper-arm:

| Item | Target | Source |
|------|--------|-------|
| Monitor top height | at or just below seated eye height | ISO 9241-5, OSHA |
| Monitor distance | arm's length, 50-70 cm (text size scaled) | ISO 9241-303 |
| Viewing angle | 0-35 deg below horizontal gaze | ISO 9241-5 |
| Screen center | 15-25 deg below eye line | OSHA eTool |
| Keyboard height | at elbow height +/- 2 cm | OSHA, ANSI/HFES 100 |
| Mouse placement | same plane, within shoulder width | OSHA eTool |
| Wrist/forearm | forearm parallel to floor, wrists straight | ISO 9241-410 |
| Head/neck | neutral, no forward tilt > 20 deg | RULA neck A |
| Laptop use | external keyboard+mouse OR riser; never laptop-only | OSHA eTool |

RULA neck (A 1-6), upper-arm (B 1-6), lower-arm, wrist -> table A,B,C -> grand RULA (1-7).
Convert RULA grand to 0-100: `score = round(100 - (rula-1)/6*100)`. Merge:
`D2 = 0.5*checklist + 0.5*rula_derived`.

### D3 - Daytime circadian light (0-100)
WELL v2 L01/EML + CIE S 026 melanopic Equivalent Daylight Illuminance (m-EDI):

| Item | Target | Source |
|------|--------|-------|
| Daytime m-EDI at eye | >= 250 lux morning-noon (WELL v2 feature L03); >= 150 lux baseline | CIE S 026, WELL v2 |
| Daylight access | window in view; not blackout during day | WELL v2 L02 |
| Glare control | no visible screen glare; UGR <= 19 | ISO 9241-307, WELL v2 L05 |
| Color temperature | 4000-6500 K daytime task | CIE, WELL v2 |
| Light distribution | vertical (wall/wash) over flat ceiling, low contrast | WELL v2 L02 |

Estimate m-EDI from `primary_light_source_day`, orientation, covering, latitude; flag as
assumption. `D3 = m_EDI_score` (250+ => 100, 150 => 70, < 100 => < 40), reduced by glare penalty.

### D4 - Evening light hygiene (0-100)
CIE S 026 evening m-EDI + WELL v2 evening melanopic suppression:

| Item | Target | Source |
|------|--------|-------|
| Evening m-EDI (2h pre-bed) | <= 10 lux at eye | CIE S 026, WELL v2 |
| Screen use pre-bed | none / reduced; warm shift | CIE S 026 |
| Blue-light filter | active after sunset | consensus, flag assumption |
| Overhead light warmth | <= 2700 K evening | CIE, WELL v2 |

`D4` = weighted pass/partial/fail of the four items, scaled 0-100.

### D5 - Movement & micro-break design (0-100)
Cochrane Work sit-stand reviews + OSHA micro-break guidance:

| Item | Target | Source |
|------|--------|-------|
| Longest unbroken seated stretch | <= 30-45 min | OSHA, Cochrane reviews |
| Break frequency | hourly stand/stretch; sit-stand rotation | Cochrane Work |
| 20-20-20 visual breaks | every 20 min | AAO consensus, OSHA |
| Sit-stand ratio | 1:1 to 2:1 (sit:stand) by time when sit-stand desk present | systematic reviews |
| Postural variety | >= 3 posture changes/hour | Cochrane Work |

`D5` = weighted checklist scaled to 100.

### D6 - Overall musculoskeletal risk (0-100)
Combine RULA grand (upper limb) and REBA grand (whole body) into a single risk band, then invert to
a 0-100 health score:

| RULA/REBA grand | Action band | Risk score contribution |
|-----------------|-------------|-------------------------|
| 1-2 | negligible | 95-100 |
| 3-4 | acceptable, investigate | 75-94 |
| 5-6 | investigate soon, change | 50-74 |
| 7-8 | investigate immediately | 25-49 |
| 9+ | implement now | 0-24 |

`D6 = (rula_health + reba_health) / 2`.

## Composite & Confidence
- `composite = sum(weight_i * score_i)` over D1-D6.
- `confidence` (0-1) = average of (evidence_available ? 1 : 0.5 if assumption : 0.3) per dimension,
  reduced by 0.15 if any required field was an assumption and by 0.1 if in degraded/offline mode.

## Devil's-Advocate Challenge (per dimension)
Before finalizing each score, the analyst must ask: "What would make this score wrong?"
- Disconfirming posture: could the user actually sit differently than reported?
- Lighting: is the latitude/assumed daylight wrong (e.g. basement)?
- Record the strongest counter-argument and the adjustment made (or "no change, argument rejected
  because ..."). The harness must run this; output is not final until logged.

## Outputs (structured record)
```yaml
dimensions:
  D1: { score: int 0-100, weight: 0.25, framework: [...], evidence: [...], assumptions: [...],
         devils_advocate: { challenge: str, adjustment: str } }
  D2: { ... }
  D3: { ... }
  D4: { ... }
  D5: { ... }
  D6: { ... }
composite: int 0-100
confidence: float 0-1
rula_grand: int 1-7
reba_grand: int 1-15
action_band: enum (negligible | acceptable | investigate | investigate-now | implement-now)
degraded_mode: bool
sources: [citation, ...]
```

## Quality Gate
- [ ] Safety screen disposition was PROCEED or ROUTE_THEN_PROCEED.
- [ ] Every dimension score has a citation **or** an explicit assumption.
- [ ] Weights sum to 1.00 and are disclosed.
- [ ] Devil's-advocate challenge logged per dimension.
- [ ] Composite and confidence computed and present.
- [ ] Output is structured and downstream-consumable.
