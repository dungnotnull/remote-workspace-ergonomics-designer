---
name: remote-workspace-ergonomics-designer__sub-remediation-roadmap
description: Sub-skill of remote-workspace-ergonomics-designer - Prioritizes remediation actions by health-impact vs cost/effort into a staged, budget-aware roadmap (free reposition -> cheap accessory -> equipment purchase).
---

## Purpose
Convert the scored dimension record and lighting plan into a single prioritized, actionable,
budget-aware roadmap. Each action is ranked by **impact x effort** (health impact per unit of cost/
disruption), grouped into cost tiers, and constrained by the user's stated `budget_usd` when
provided. This is the final synthesis stage of the harness.

## Inputs
- Scoring record from `sub-ergonomics-scoring` (all dimensions, composite, RULA/REBA, action_band).
- Lighting plan from `sub-circadian-lighting-design`.
- Safety record (PROCEED/ROUTE_THEN_PROCEED) and any monitor_flags.
- Profile `budget_usd` and `priorities` from intake.
- `SECOND-KNOWLEDGE-BRAIN.md` entries; refresh prices/availability via WebSearch when available.

## Fix Catalog (seed; extend from knowledge brain)
Each action has: `id`, `dimension` (D1-D6), `tier`, `cost_usd` (typical), `effort` (1-5), `impact`
(1-5), `evidence` (citation/assumption), `steps`. Effort 1 = minutes/no spend; 5 = days/heavy spend.

### Free tier (reposition / behavior, cost ~0 USD)
| id | Dimension | Action | effort | impact | Evidence |
|----|-----------|--------|--------|--------|----------|
| F1 | D1 | Adjust chair height to popliteal height; add a footrest from a stable book/box if feet dangle | 1 | 4 | OSHA eTool |
| F2 | D2 | Move monitor so top edge is at/below eye level at arm's-length (50-70 cm) | 1 | 5 | ISO 9241-5, OSHA |
| F3 | D2 | If laptop-only: stack books as a riser + use any external keyboard/mouse you own | 1 | 5 | OSHA eTool |
| F4 | D1 | Recline backrest 100-110 deg with lumbar contact; rest forearms on desk/armrests | 1 | 3 | ANSI/HFES 100 |
| F5 | D5 | Set a 30-45 min timer; stand/stretch each interval | 1 | 4 | OSHA, Cochrane |
| F6 | D5 | 20-20-20 visual break every 20 min | 1 | 3 | OSHA |
| F7 | D3 | Turn desk to face the window during day; open sheers for daylight | 1 | 4 | WELL v2 L02 |
| F8 | D4 | Activate OS warm-shift/blue-light filter at sunset; dim overheads | 1 | 4 | CIE S 026 |
| F9 | D2 | Move mouse beside keyboard on same plane; reduce shoulder abduction | 1 | 3 | OSHA |
| F10 | D3 | Tilt/angle screen or add matte anti-glare to remove visible glare | 1 | 3 | ISO 9241-307 |

### Cheap accessory tier (<= ~40 USD each)
| id | Dimension | Action | cost | effort | impact | Evidence |
|----|-----------|--------|------|--------|--------|----------|
| C1 | D2 | Laptop riser (adjustable) | 20 | 2 | 5 | OSHA |
| C2 | D1 | External keyboard + mouse (wired/budget) | 30 | 2 | 5 | OSHA, ISO 9241-410 |
| C3 | D1 | Footrest (angled, adjustable) | 25 | 2 | 3 | OSHA |
| C4 | D3 | 4000-6500 K desk task lamp (daytime boost) | 35 | 2 | 3 | CIE S 026 |
| C5 | D4 | Warm (<= 2700 K) LED bulbs for evening fixtures | 15 | 1 | 3 | CIE S 026 |
| C6 | D2 | Anti-glare screen film / matte panel | 20 | 2 | 2 | ISO 9241-307 |
| C7 | D1 | Lumbar support cushion | 25 | 2 | 3 | ANSI/HFES 100 |

### Equipment tier (> ~40 USD)
| id | Dimension | Action | cost | effort | impact | Evidence |
|----|-----------|--------|------|--------|--------|----------|
| E1 | D1 | Adjustable ergonomic chair (height + backrest + armrests) | 200-500 | 4 | 5 | ANSI/HFES 100 |
| E2 | D1/D5 | Sit-stand desk (height-adjustable) | 250-600 | 4 | 4 | Cochrane Work |
| E3 | D2 | Monitor arm (full motion, height) | 80-150 | 3 | 4 | OSHA |
| E4 | D3 | Tunable-white melanopic-EDI task/panel (>= 250 lux m-EDI) | 80-200 | 3 | 5 | WELL v2 L03, CIE S 026 |
| E5 | D3 | External monitor (if laptop-only and budget allows) | 120-300 | 3 | 4 | ISO 9241-5 |
| E6 | D4 | Smart-lighting scene with sunset schedule | 100-200 | 4 | 4 | CIE S 026 |

## Prioritization Algorithm
1. **Candidate selection**: for each dimension with score < 70 (or in investigate+ action band),
   pull catalog actions whose `dimension` matches; also include cross-cutting behavior actions (F5,
   F6, F8) for all users.
2. **Score each candidate**: `priority = impact * (6 - effort) * dimension_gap_weight`.
   `dimension_gap_weight = max(0, (70 - dimension_score) / 70)` so worse dimensions dominate.
3. **Filter by budget**: if `budget_usd` is set, only include actions whose cumulative cost stays
   within budget; maximize total impact within the budget (greedy by priority/cost). If budget is
   null, present all tiers grouped.
4. **Order**: by `tier` (free -> cheap -> equipment) then by descending `priority`.
5. **Respect priorities override**: if user `priorities` includes `cost`, deprioritize equipment tier;
   if `sleep`, elevate D3/D4 actions; if `comfort`, elevate D1/D2.
6. **De-duplicate**: skip an action if its effect is already covered by a higher-priority one (e.g.
   F2 monitor reposition makes E3 monitor arm lower priority unless F2 impossible).
7. **Attach evidence** (citation or assumption) and concrete steps to every action.
8. **Add monitor/escalation flags** from the safety record (e.g. "reassess in 2 weeks; escalate if
   pain persists > 6 weeks or worsens").

## Roadmap Output Structure
```yaml
roadmap:
  - rank: 1
    tier: free
    id: F2
    dimension: D2
    action: "Move monitor top to eye level at arm's length"
    cost_usd: 0
    effort: 1
    impact: 5
    priority: <number>
    rationale: "D2 score < threshold; highest impact-per-effort; ISO 9241-5"
    steps: ["...", "..."]
    evidence: "ISO 9241-5; OSHA Computer Workstation eTool"
    monitor_flag: "..."
  - rank: 2
    tier: cheap
    ...
budget_respected: bool
total_cost_usd: <number | null>
expected_composite_after: int 0-100      # estimate of composite if roadmap fully applied
safety_monitoring: [ ... ]
devils_advocate: { challenge: str, adjustment: str }
sources: [ ... ]
```

## Devil's-Advocate (roadmap level)
Challenge: "Will the user actually adopt these? Which high-impact item is least likely to stick?
Is a cheaper item almost as good as the equipment-tier one? Could the cheapest change be the
biggest win?" Record the adjustment (e.g. promote an under-rated free action, demote a low-adoption
equipment item).

## Quality Gate
- [ ] Every action has a citation or explicit assumption.
- [ ] Roadmap is sorted free -> cheap -> equipment and by priority within tier.
- [ ] `budget_usd` constraint enforced when provided (cumulative cost <= budget).
- [ ] Each dimension below threshold has at least one matching action.
- [ ] Safety monitor/escalation flags present.
- [ ] Devil's-advocate review logged; output is structured and downstream-consumable.
