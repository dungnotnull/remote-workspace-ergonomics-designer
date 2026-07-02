---
name: remote-workspace-ergonomics-designer__sub-workspace-intake
description: Sub-skill of remote-workspace-ergonomics-designer - Captures anthropometrics, equipment, room geometry, window orientation, current pain map and work pattern into a structured profile that downstream sub-skills score against named frameworks.
---

## Purpose
Capture a complete, normalized workspace profile so every downstream sub-skill scores against the
same ground truth. Intake is the first stage of the harness; it must be **complete before** the
safety screen and scoring run. Missing inputs are requested explicitly, never assumed.

## Inputs (collected from the user)
Intake is a guided interview. Ask targeted questions for any blank required field; offer sensible
free-text fallbacks only when a field is genuinely optional. Required fields are marked [req].

### A. User & anthropometrics
| Field | Type | Req | Notes |
|-------|------|-----|-------|
| `height_cm` | number | req | standing height; used to derive target desk/monitor heights |
| `seated_height_cm` | number | opt | if unknown, estimate from height (0.52 x height) and flag assumption |
| `eye_height_seated_cm` | number | opt | if unknown, estimate from seated height + head length, flag assumption |
| `popliteal_height_cm` | number | opt | back-of-knee to floor seated; if unknown estimate 0.25 x height, flag assumption |
| `dominant_hand` | enum L/R | opt | for one-sided input layout checks |
| `wears_glasses_bifocal` | bool | opt | bifocal/progressive users tilt head differently - affects monitor height |

### B. Equipment
| Field | Type | Req | Notes |
|-------|------|-----|-------|
| `chair_type` | enum | req | office-ergonomic / dining-chair / sofa / stool / floor / standing / other |
| `chair_adjustable_height` | bool | req | seat pan height adjustable? |
| `chair_adjustable_backrest` | bool | opt | lumbar/back support present and adjustable? |
| `chair_armrests` | enum | req | none / fixed / adjustable |
| `desk_type` | enum | req | fixed-desk / sit-stand / dining-table / coffee-table / lap / other |
| `desk_surface_height_cm` | number | req | measured; if unknown ask for "elbow height when typing" |
| `monitor_type` | enum | req | external-monitor / laptop-screen / dual-monitor / kvm |
| `monitor_count` | int | opt | count of displays |
| `monitor_size_inch` | number | opt | diagonal screen size |
| `monitor_arm_or_stand` | enum | opt | fixed-base / height-adjustable-stand / monitor-arm / stack-of-books |
| `input_devices` | enum | req | laptop-keyboard-trackpad / external-keyboard / external-mouse / external-both / other |
| `monitor_top_height_cm` | number | opt | top edge of screen above floor; if unknown ask relative to eye level |
| `monitor_distance_cm` | number | opt | eye-to-screen distance |
| `keyboard_height_cm` | number | opt | home-row height above floor |
| `footrest_used` | bool | opt | feet fully supported when seated? |

### C. Room & environment
| Field | Type | Req | Notes |
|-------|------|-----|-------|
| `room_label` | string | opt | e.g. "spare bedroom" |
| `window_orientation` | enum | opt | N / NE / E / SE / S / SW / W / NW / none |
| `window_count` | int | opt | number of windows |
| `window_covering` | enum | opt | none / blinds / curtains / blackout / privacy-film |
| `primary_light_source_day` | enum | req | daylight-only / daylight+overhead / daylight+desk-lamp / artificial-only |
| `overhead_light_type` | enum | opt | warm-led / cool-led / fluorescent / incandescent / mixed / none |
| `overhead_lumens_estimate` | number | opt | approximate if known |
| `task_light_present` | bool | opt | dedicated desk/task lamp? |
| `task_light_color_kelvin` | number | opt | if known |
| `glare_visible_on_screen` | bool | req | visible glare/reflections on screen during day? |
| `ceiling_height_cm` | number | opt | for fixture placement advice |
| `room_dimensions_m` | string | opt | e.g. "3.5 x 4.0" |
| `latitude_approx` | string | opt | for sunrise/sunset-based circadian schedule; city or lat/lon |

### D. Work pattern
| Field | Type | Req | Notes |
|-------|------|-----|-------|
| `work_hours_per_day` | number | req | average |
| `work_days_per_week` | int | req | |
| `continuous_sitting_minutes` | number | req | longest typical unbroken seated stretch |
| `break_frequency` | enum | req | none / hourly / 2h / only-when-tired / irregular |
| `break_type` | enum | opt | none / stand-stretch / walk / exercise / snack |
| `screen_breaks_20_20_20` | bool | opt | follows 20-20-20 visual breaks? |
| `work_start_time` | string | opt | HH:MM local |
| `work_end_time` | string | opt | HH:MM local |
| `evening_screen_use` | enum | opt | none / light / heavy within 2h of bed |
| `bedtime` | string | opt | HH:MM local |
| `uses_blue_light_filter_evening` | bool | opt | Night-Shift/f.lux/equivalent |

### E. Current pain & health (also feeds safety screen)
| Field | Type | Req | Notes |
|-------|------|-----|-------|
| `pain_regions` | list[enum] | req | as in `sub-safety-screener` inputs |
| `pain_intensity_now` | int 0-10 | req | NRS |
| `pain_intensity_typical` | int 0-10 | req | |
| `pain_duration_weeks` | number | req | |
| `pain_pattern` | enum | req | constant / intermittent / activity-induced / nocturnal |
| `neuro_symptoms` | list[enum] | req | none / numbness / tingling / weakness / loss-of-coordination |
| `radiating_pain` | bool | req | |
| `onset_event` | enum | req | gradual / sudden-trauma / sudden-no-trauma / unknown |
| `sleep_concern` | enum | req | as in safety screen |
| `prior_diagnoses` | list[string] | opt | |
| `red_flag_history` | list[enum] | req | as in safety screen |
| `budget_usd` | number | opt | if user wants budget-constrained roadmap |
| `priorities` | list[enum] | opt | comfort / sleep / cost / appearance / speed |

## Procedure
1. **Classify the request** (free text -> required fields). Detect which fields the user already
   supplied and which are missing. Produce a `missing_fields` list.
2. **Ask targeted questions** for each missing required field, grouped to minimize round-trips
   (ideally one batched follow-up). Provide a small example or unit hint for each (e.g. "height in
   cm"). Do **not** fabricate values.
3. **Normalize and validate** every supplied value:
   - heights/lengths to centimetres (convert inches x 2.54).
   - times to 24h HH:MM local.
   - enums to the controlled vocabulary above; reject/clarify unknowns.
   - ranges: intensity 0-10, duration >= 0, hours 0-24.
4. **Derive secondary metrics** (flag each as an assumption): seated/eye/popliteal heights from
   stature when not measured; estimated melanopic daylight from orientation + covering + latitude.
5. **Emit the structured profile.** No prose-only answers.

## Outputs (structured profile)
```yaml
status: complete | needs_input
missing_fields: [field, ...]            # present when needs_input
profile:
  anthropometrics: { ... }
  equipment: { ... }
  room: { ... }
  work_pattern: { ... }
  pain_health: { ... }
  budget_usd: <number | null>
  priorities: [ ... ]
  derived:                               # each item flagged as assumption
    - field: <name>
      value: <value>
      assumption: <method / formula>
  normalization_notes: [ ... ]
```

## Quality Gate
- [ ] Every required field is present and within valid range (else `needs_input`).
- [ ] No value was inferred without being flagged as an assumption.
- [ ] Units are normalized (cm, HH:MM, controlled enums).
- [ ] Output is structured (downstream-consumable), not prose-only.
- [ ] Pain-health fields are complete enough to drive the safety screen.
