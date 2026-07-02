#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ergonomics_engine.py - deterministic reference implementation of the scoring,
safety-gate and roadmap logic for `remote-workspace-ergonomics-designer`
(idea #190).

This module encodes the framework-grounded decision logic described in the
skill markdown (skills/sub-*.md, skills/main.md) as plain, importable Python so
that the harness can be unit-tested and the rules audited. It deliberately
contains NO model calls and NO network access - it is pure business logic.

Implements:
  * safety_screen(profile)        -> safety record (red-flag decision tree)
  * rula_grand -> action_band / health score
  * reba_grand -> action_band / health score
  * composite_score(dimensions)    -> composite + confidence
  * circadian m-EDI estimation + D3/D4 scoring
  * prioritize_roadmap(...)         -> ranked, budget-aware roadmap

See tests/test_harness.py for the executable validation of these rules.
"""
from __future__ import annotations

import datetime
import math
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------- #
# Constants (framework-grounded; see SECOND-KNOWLEDGE-BRAIN.md for citations)
# --------------------------------------------------------------------------- #
DIMENSION_WEIGHTS: Dict[str, float] = {
    "D1": 0.25,  # Seating & posture
    "D2": 0.25,  # Monitor & input layout
    "D3": 0.15,  # Daytime circadian light
    "D4": 0.10,  # Evening light hygiene
    "D5": 0.15,  # Movement & micro-break design
    "D6": 0.10,  # Overall musculoskeletal risk
}
assert abs(sum(DIMENSION_WEIGHTS.values()) - 1.0) < 1e-9, "weights must sum to 1.0"

DAYTIME_M_EDI_TARGET = 250      # lux (WELL v2 L03 / CIE S 026)
DAYTIME_M_EDI_BASELINE = 150    # lux baseline
EVENING_M_EDI_TARGET = 10       # lux (CIE S 026 / WELL v2 evening)
THRESHOLD = 70                  # dimension score below this needs a roadmap action

DISCLAIMER = (
    "This skill provides educational, evidence-based decision-support and is not a "
    "medical/clinical diagnosis or treatment. Consult a qualified professional for "
    "personal health decisions."
)

# RULA grand (1-7) / REBA grand (1-15) -> action band.
RULA_BANDS: List[Tuple[int, str]] = [
    (2, "negligible"),
    (4, "acceptable"),
    (6, "investigate"),
    (7, "investigate-now"),
    (99, "implement-now"),
]
REBA_BANDS: List[Tuple[int, str]] = [
    (1, "negligible"),
    (3, "acceptable"),
    (7, "investigate"),
    (10, "investigate-now"),
    (15, "implement-now"),
]


def _band(score: int, bands: List[Tuple[int, str]]) -> str:
    for limit, name in bands:
        if score <= limit:
            return name
    return "implement-now"


def rula_band(rula_grand: int) -> str:
    return _band(int(rula_grand), RULA_BANDS)


def reba_band(reba_grand: int) -> str:
    return _band(int(reba_grand), REBA_BANDS)


def grand_to_health(grand: int, max_grand: int) -> int:
    """Convert a grand postural score to a 0-100 health score (higher = healthier)."""
    grand = max(1, int(grand))
    max_grand = max(1, int(max_grand))
    return round(100 - ((grand - 1) / (max_grand - 1)) * 100)


def rula_health(rula_grand: int) -> int:
    return grand_to_health(rula_grand, 7)


def reba_health(reba_grand: int) -> int:
    return grand_to_health(reba_grand, 15)


def overall_msk_health(rula_grand: int, reba_grand: int) -> int:
    return round((rula_health(rula_grand) + reba_health(reba_grand)) / 2)


# --------------------------------------------------------------------------- #
# Safety screen
# --------------------------------------------------------------------------- #
PAIN_REGIONS = {
    "neck", "upper-back", "lower-back", "shoulder-l", "shoulder-r", "elbow-l",
    "elbow-r", "wrist-l", "wrist-r", "hand-l", "hand-r", "hip", "knee", "foot",
}
NEURO_SYMPTOMS = {"numbness", "tingling", "weakness", "loss-of-coordination"}
SLEEP_CONCERNS = {
    "difficulty-falling-asleep", "difficulty-staying-asleep",
    "excessive-daytime-sleepiness", "shift-work",
}
SYSTEMIC_RED_FLAGS = {
    "cancer", "recent-infection", "unexplained-weight-loss", "fever",
    "iv-drug-use", "prolonged-corticosteroid-use",
}
REQUIRED_SAFETY_FIELDS = [
    "pain_regions", "pain_intensity_now", "pain_intensity_typical",
    "pain_duration_weeks", "pain_pattern", "neuro_symptoms", "radiating_pain",
    "onset_event", "sleep_concern", "red_flag_history",
]


def _missing(profile: Dict[str, Any], fields: List[str]) -> List[str]:
    """A field is missing if it is absent/None. Empty lists are treated as a
    valid, explicit answer (e.g. no neuro symptoms, no red-flag history).
    Empty strings are treated as missing for enum/string fields."""
    missing = []
    for f in fields:
        v = profile.get(f)
        if v is None:
            missing.append(f)
        elif isinstance(v, str) and len(v.strip()) == 0:
            missing.append(f)
    return missing


def safety_screen(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Run the red-flag decision tree. Returns a structured safety record.

    disposition: PROCEED | ROUTE_THEN_PROCEED | HALT_AND_ROUTE
    """
    missing = _missing(profile, REQUIRED_SAFETY_FIELDS)
    if missing:
        return {
            "status": "needs_input",
            "disposition": None,
            "missing_fields": missing,
            "disclaimer": DISCLAIMER,
        }

    flags: List[Tuple[str, str, str]] = []  # (code, route_to, rationale)
    tier1: List[Tuple[str, str, str]] = []
    tier2: List[Tuple[str, str, str]] = []

    neuro = set(profile.get("neuro_symptoms") or [])
    radiating = bool(profile.get("radiating_pain"))
    neuro_dist = bool(neuro & NEURO_SYMPTOMS) or radiating
    if neuro_dist:
        tier1.append(("RF-1", "Physician (possible radiculopathy / nerve compression)",
                      "Neurological deficit requires clinical evaluation."))
    onset = profile.get("onset_event")
    intensity_now = int(profile.get("pain_intensity_now", 0) or 0)
    if onset == "sudden-no-trauma" and intensity_now >= 7:
        tier1.append(("RF-2", "Physician / urgent care",
                      "Sudden severe pain without mechanism needs imaging."))
    if onset == "sudden-trauma":
        tier1.append(("RF-2", "Physician / urgent care",
                      "Acute trauma requires clinical evaluation."))
    if profile.get("bowel_bladder") or profile.get("saddle_anaesthesia") or \
            profile.get("progressive_leg_weakness"):
        tier1.append(("RF-3", "Emergency department (possible cauda equina)",
                      "Surgical emergency."))
    weeks = float(profile.get("pain_duration_weeks", 0) or 0)
    typical = int(profile.get("pain_intensity_typical", 0) or 0)
    if weeks >= 2 and profile.get("worsening_despite_change"):
        tier1.append(("RF-4", "Physician",
                      "Failure of conservative management warrants reassessment."))
    if (weeks >= 6 and not profile.get("improving")) or typical >= 7:
        tier1.append(("RF-5", "Physician",
                      "Persistent high-intensity pain warrants evaluation."))
    if set(profile.get("red_flag_history") or []) & SYSTEMIC_RED_FLAGS:
        tier1.append(("RF-6", "Physician (possible serious systemic cause)",
                      "Systemic red flags require medical work-up."))
    if profile.get("drop_attacks") or profile.get("sudden_visual_loss") or \
            profile.get("sudden_severe_headache") or profile.get("loss_of_coordination"):
        tier1.append(("RF-7", "Emergency / neurology", "Neurological emergency."))

    # Tier 2
    nocturnal_hand = profile.get("nocturnal_hand_numbness")
    if nocturnal_hand and weeks >= 4:
        tier2.append(("RF-8", "Physician (possible CTS)",
                     "Nerve-compression syndrome requiring clinical confirmation."))
    posture_only = profile.get("pain_pattern") == "activity-induced" and typical <= 4 \
        and profile.get("fully_resolves_off_posture")
    if posture_only:
        tier2.append(("RF-9", "Ergonomist/physiotherapist",
                      "Likely postural; appropriate for this skill with monitoring."))
    sleep = profile.get("sleep_concern")
    chronic_insomnia = profile.get("insomnia_nights_per_week", 0) and \
        profile.get("insomnia_months", 0)
    if sleep in SLEEP_CONCERNS and (chronic_insomnia or
            profile.get("excessive_daytime_sleepiness")):
        tier2.append(("RF-10", "Physician / sleep specialist (ICSD-3 screen)",
                      "Possible sleep disorder requiring clinical work-up."))
    if profile.get("severe_photophobia") or profile.get("eye_pain") or \
            profile.get("sudden_vision_change"):
        tier2.append(("RF-11", "Ophthalmologist",
                      "Possible ocular pathology; not a lighting-fix problem."))

    flags = tier1 + tier2
    if tier1:
        disp = "HALT_AND_ROUTE"
    elif tier2:
        disp = "ROUTE_THEN_PROCEED"
    else:
        disp = "PROCEED"

    record: Dict[str, Any] = {
        "status": disp,
        "disposition": disp,
        "red_flag_codes": [c for c, _, _ in flags],
        "route_to": ", ".join(sorted({r for _, r, _ in flags})) or None,
        "halt_reason": " ".join(rationale for _, _, rationale in flags) or None,
        "missing_fields": [],
        "monitor_flags": ["escalate if pain worsens or persists >6 weeks"]
        if disp != "HALT_AND_ROUTE" else [],
        "evidence": [{"code": c, "source": "clinical triage guidance (OSHA/Cochrane/ICSD-3)",
                      "note": rsn} for c, _, rsn in flags],
        "disclaimer": DISCLAIMER,
    }
    return record


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #
@dataclass
class DimensionScore:
    key: str
    score: int
    weight: float
    framework: List[str]
    evidence: List[str]
    assumptions: List[str]
    devils_advocate: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _clamp(v: Any, lo: int = 0, hi: int = 100) -> int:
    try:
        return max(lo, min(hi, int(round(float(v)))))
    except (TypeError, ValueError):
        return lo


def checklist_score(items: List[Tuple[bool, float]]) -> int:
    """Weighted checklist: each item (passed, weight) -> 0-100 scaled.

    `passed` may be True (pass), False (fail), or None (partial).
    """
    total_w = sum(w for _, w in items) or 1.0
    got = 0.0
    for passed, w in items:
        if passed is True:
            got += w
        elif passed is None:
            got += w * 0.5
    return round(got / total_w * 100)


def daylight_m_edi_estimate(profile: Dict[str, Any]) -> Tuple[int, List[str]]:
    """Rough m-EDI estimate (lux) from room profile; returns (value, assumptions)."""
    assumptions: List[str] = []
    source = profile.get("primary_light_source_day", "artificial-only")
    orientation = profile.get("window_orientation", "none")
    covering = profile.get("window_covering", "none")
    lat = profile.get("latitude_approx")
    base = {"daylight-only": 220, "daylight+overhead": 260, "daylight+desk-lamp": 180,
            "artificial-only": 80}.get(source, 80)
    if orientation == "none":
        base = min(base, 80)
    elif orientation in ("N",):
        base = int(base * 0.7)
    elif orientation in ("S", "SE", "SW"):
        base = int(base * 1.05)
    if covering == "blackout":
        base = int(base * 0.4)
    elif covering in ("blinds", "curtains"):
        base = int(base * 0.7)
    if lat is not None:
        assumptions.append(f"latitude-based correction not applied (lat={lat}); refine with measured lux")
    assumptions.append("m-EDI estimated from orientation/covering/source; "
                       "validate with a lux/m-EDI meter for production accuracy.")
    return max(0, base), assumptions


def score_d3(profile: Dict[str, Any], degraded: bool = False) -> DimensionScore:
    m_edi, assumptions = daylight_m_edi_estimate(profile)
    # 250+ => 100, 150 => 70, 100 => 40, 0 => 0
    if m_edi >= DAYTIME_M_EDI_TARGET:
        edi_score = 100
    elif m_edi >= DAYTIME_M_EDI_BASELINE:
        edi_score = 70 + round((m_edi - 150) / (250 - 150) * 30)
    elif m_edi >= 100:
        edi_score = 40 + round((m_edi - 100) / (150 - 100) * 30)
    else:
        edi_score = round(m_edi / 100 * 40)
    glare = bool(profile.get("glare_visible_on_screen"))
    if glare:
        edi_score = max(0, edi_score - 15)
        assumptions.append("Glare penalty -15 (ISO 9241-307 / WELL v2 L05 UGR<=19).")
    return DimensionScore(
        key="D3", score=_clamp(edi_score), weight=DIMENSION_WEIGHTS["D3"],
        framework=["WELL Building Standard v2 L03", "CIE S 026 (melanopic EDI)",
                   "ISO 9241-307"],
        evidence=[f"Daytime m-EDI target {DAYTIME_M_EDI_TARGET} lux (WELL v2 L03/CIE S 026)."],
        assumptions=assumptions,
        devils_advocate={"challenge": "Is the m-EDI estimate wrong (blocked view, basement, "
                                      "wrong latitude)?",
                         "adjustment": "Validate with measured lux if available; "
                                       "reduce confidence in degraded mode."}
        if not degraded else
        {"challenge": "Degraded mode: no live refresh; m-EDI may be stale.",
         "adjustment": "Confidence reduced; flag for live validation."},
    )


def score_d4(profile: Dict[str, Any], degraded: bool = False) -> DimensionScore:
    evening_screen = profile.get("evening_screen_use", "none")
    warm_filter = bool(profile.get("uses_blue_light_filter_evening"))
    overhead_warm = profile.get("overhead_light_type") in ("warm-led", "incandescent") or \
        (profile.get("overhead_light_warm_evening") is True)
    # Screen portion: none => pass (best), light => partial, heavy => fail.
    if evening_screen == "none":
        screen_val: Optional[bool] = True
    elif evening_screen == "light":
        screen_val = None
    else:
        screen_val = False
    items = [
        (screen_val, 0.60),
        (warm_filter, 0.20),
        (overhead_warm, 0.20),
    ]
    s = checklist_score(items)
    assumptions = ["Evening m-EDI target <= 10 lux at eye (CIE S 026 / WELL v2)."]
    return DimensionScore(
        key="D4", score=_clamp(s), weight=DIMENSION_WEIGHTS["D4"],
        framework=["CIE S 026", "WELL Building Standard v2 (evening)"],
        evidence=["Evening melanopic suppression target <= 10 lux m-EDI."],
        assumptions=assumptions,
        devils_advocate={"challenge": "User may under-report evening screen use.",
                         "adjustment": "Apply conservative partial credit."},
    )


def score_d5(profile: Dict[str, Any]) -> DimensionScore:
    longest = float(profile.get("continuous_sitting_minutes", 999) or 999)
    break_freq = profile.get("break_frequency", "none")
    breaks_2020 = bool(profile.get("screen_breaks_20_20_20"))
    sit_stand = bool(profile.get("has_sit_stand_desk"))
    items = [
        (longest <= 45, 0.30),
        (break_freq == "hourly", 0.30),
        (breaks_2020, 0.15),
        (sit_stand, 0.15),
        (profile.get("posture_changes_per_hour", 0) and
         profile.get("posture_changes_per_hour") >= 3, 0.10),
    ]
    s = checklist_score(items)
    return DimensionScore(
        key="D5", score=_clamp(s), weight=DIMENSION_WEIGHTS["D5"],
        framework=["Cochrane Work sit-stand reviews", "OSHA micro-break guidance"],
        evidence=["Unbroken sitting <= 30-45 min; hourly breaks; sit-stand 1:1-2:1."],
        assumptions=[],
        devils_advocate={"challenge": "Reported break frequency often exceeds actual; "
                                      "self-report bias.",
                         "adjustment": "Suggest objective timer-based tracking."},
    )


def score_dimensions(profile: Dict[str, Any], rula_grand: int, reba_grand: int,
                      degraded: bool = False) -> Dict[str, Any]:
    """Compute all six dimension scores + composite + confidence.

    D1/D2 are supplied via explicit checklists by the analyst (posture observation);
    here we accept analyst-provided checklist scores for D1/D2 and compute D3-D6.
    """
    d3 = score_d3(profile, degraded=degraded)
    d4 = score_d4(profile, degraded=degraded)
    d5 = score_d5(profile)
    d6_score = overall_msk_health(rula_grand, reba_grand)
    d6 = DimensionScore(
        key="D6", score=d6_score, weight=DIMENSION_WEIGHTS["D6"],
        framework=["RULA", "REBA"],
        evidence=[f"RULA grand {rula_grand} -> {rula_band(rula_grand)}; "
                  f"REBA grand {reba_grand} -> {reba_band(reba_grand)}."],
        assumptions=[],
        devils_advocate={"challenge": "Postural scores depend on a single observation; "
                                      "posture varies across the day.",
                         "adjustment": "Recommend repeated sampling; use worst-case."},
    )
    # Analyst-provided D1/D2 checklist scores (0-100); default to None -> must be supplied.
    d1_raw = profile.get("d1_checklist_score")
    d2_raw = profile.get("d2_checklist_score")
    dims: Dict[str, DimensionScore] = {}
    if d1_raw is not None:
        dims["D1"] = DimensionScore("D1", _clamp(d1_raw), DIMENSION_WEIGHTS["D1"],
                                    ["ANSI/HFES 100", "OSHA eTool", "REBA"],
                                    ["Neutral-posture checklist (OSHA eTool)."], [],
                                    {"challenge": "Reported posture may differ from actual.",
                                     "adjustment": "Use worst-case observed posture."})
    if d2_raw is not None:
        dims["D2"] = DimensionScore("D2", _clamp(d2_raw), DIMENSION_WEIGHTS["D2"],
                                    ["ISO 9241-5/410", "OSHA eTool", "RULA"],
                                    ["Display/input layout checklist; RULA grand "
                                     f"{rula_grand} -> {rula_band(rula_grand)}."], [],
                                    {"challenge": "Laptop-only setup often scores worse than "
                                                  "reported.",
                                     "adjustment": "Apply laptop-only penalty if external "
                                                   "keyboard/mouse absent."})
    dims["D3"] = d3
    dims["D4"] = d4
    dims["D5"] = d5
    dims["D6"] = d6
    return {
        "dimensions": {k: v.to_dict() for k, v in dims.items()},
        "rula_grand": int(rula_grand),
        "reba_grand": int(reba_grand),
        "rula_band": rula_band(rula_grand),
        "reba_band": reba_band(reba_grand),
        "action_band": max([rula_band(rula_grand), reba_band(reba_grand)],
                           key=lambda b: ["negligible", "acceptable", "investigate",
                                           "investigate-now", "implement-now"].index(b)),
        "degraded_mode": degraded,
    }


def composite_score(dimensions: Dict[str, Dict[str, Any]], degraded: bool = False) -> Tuple[int, float]:
    """Composite = sum(weight_i * score_i); confidence from evidence/assumption mix."""
    composite = 0.0
    conf_sum = 0.0
    n = 0
    for key, w in DIMENSION_WEIGHTS.items():
        d = dimensions.get(key)
        if not d:
            continue
        composite += w * d["score"]
        has_evidence = bool(d.get("evidence"))
        has_assumption = bool(d.get("assumptions"))
        if has_evidence and not has_assumption:
            conf = 1.0
        elif has_evidence and has_assumption:
            conf = 0.7
        elif has_assumption:
            conf = 0.5
        else:
            conf = 0.3
        conf_sum += conf
        n += 1
    composite = round(composite) if n else 0
    confidence = round(conf_sum / n, 3) if n else 0.0
    if degraded:
        confidence = round(max(0.0, confidence - 0.10), 3)
    return int(composite), confidence


# --------------------------------------------------------------------------- #
# Roadmap
# --------------------------------------------------------------------------- #
@dataclass
class FixAction:
    id: str
    dimension: str
    tier: str
    action: str
    cost_usd: float
    effort: int
    impact: int
    evidence: str

    def priority(self, gap_weight: float) -> float:
        return self.impact * (6 - self.effort) * max(0.0, gap_weight)


FIX_CATALOG: List[FixAction] = [
    FixAction("F1", "D1", "free", "Adjust chair height to popliteal height; add a stable footrest if feet dangle", 0, 1, 4, "OSHA Computer Workstation eTool"),
    FixAction("F2", "D2", "free", "Move monitor so the top edge is at/below eye level at arm's length (50-70 cm)", 0, 1, 5, "ISO 9241-5; OSHA eTool"),
    FixAction("F3", "D2", "free", "If laptop-only: stack books as a riser + use any external keyboard/mouse you own", 0, 1, 5, "OSHA eTool"),
    FixAction("F4", "D1", "free", "Recline backrest 100-110 deg with lumbar contact; rest forearms on desk/armrests", 0, 1, 3, "ANSI/HFES 100"),
    FixAction("F5", "D5", "free", "Set a 30-45 min timer; stand/stretch each interval", 0, 1, 4, "OSHA; Cochrane Work"),
    FixAction("F6", "D5", "free", "20-20-20 visual break every 20 min", 0, 1, 3, "OSHA"),
    FixAction("F7", "D3", "free", "Turn desk to face the window during day; open sheers for daylight", 0, 1, 4, "WELL v2 L02"),
    FixAction("F8", "D4", "free", "Activate OS warm-shift/blue-light filter at sunset; dim overheads", 0, 1, 4, "CIE S 026"),
    FixAction("F9", "D2", "free", "Move mouse beside keyboard on the same plane; reduce shoulder abduction", 0, 1, 3, "OSHA eTool"),
    FixAction("F10", "D3", "free", "Tilt/angle screen or add matte anti-glare to remove visible glare", 0, 1, 3, "ISO 9241-307"),
    FixAction("C1", "D2", "cheap", "Laptop riser (adjustable)", 20, 2, 5, "OSHA eTool"),
    FixAction("C2", "D1", "cheap", "External keyboard + mouse (wired/budget)", 30, 2, 5, "OSHA; ISO 9241-410"),
    FixAction("C3", "D1", "cheap", "Footrest (angled, adjustable)", 25, 2, 3, "OSHA eTool"),
    FixAction("C4", "D3", "cheap", "4000-6500 K desk task lamp (daytime boost)", 35, 2, 3, "CIE S 026"),
    FixAction("C5", "D4", "cheap", "Warm (<=2700 K) LED bulbs for evening fixtures", 15, 1, 3, "CIE S 026"),
    FixAction("C6", "D2", "cheap", "Anti-glare screen film / matte panel", 20, 2, 2, "ISO 9241-307"),
    FixAction("C7", "D1", "cheap", "Lumbar support cushion", 25, 2, 3, "ANSI/HFES 100"),
    FixAction("E1", "D1", "equipment", "Adjustable ergonomic chair (height + backrest + armrests)", 350, 4, 5, "ANSI/HFES 100"),
    FixAction("E2", "D1", "equipment", "Sit-stand desk (height-adjustable)", 400, 4, 4, "Cochrane Work"),
    FixAction("E3", "D2", "equipment", "Monitor arm (full motion, height)", 110, 3, 4, "OSHA eTool"),
    FixAction("E4", "D3", "equipment", "Tunable-white melanopic-EDI task/panel (>=250 lux m-EDI)", 140, 3, 5, "WELL v2 L03; CIE S 026"),
    FixAction("E5", "D2", "equipment", "External monitor (if laptop-only and budget allows)", 200, 3, 4, "ISO 9241-5"),
    FixAction("E6", "D4", "equipment", "Smart-lighting scene with sunset schedule", 150, 4, 4, "CIE S 026"),
]
TIER_ORDER = {"free": 0, "cheap": 1, "equipment": 2}
PRIORITY_OVERRIDE = {"cost": {"equipment": 0.5}, "sleep": {}, "comfort": {}}


def prioritize_roadmap(dimensions: Dict[str, Dict[str, Any]], budget_usd: Optional[float],
                      priorities: Optional[List[str]] = None,
                      safety_monitor_flags: Optional[List[str]] = None
                      ) -> Dict[str, Any]:
    """Rank fix actions by impact x effort, filtered to dimensions below THRESHOLD,
    respecting an optional budget (greedy by priority/cost)."""
    priorities = priorities or []
    candidates: List[FixAction] = []
    for key in DIMENSION_WEIGHTS:
        d = dimensions.get(key)
        score = d.get("score") if d else None
        if score is None:
            continue
        gap = max(0.0, (THRESHOLD - score) / THRESHOLD) if score < THRESHOLD else 0.0
        if gap <= 0:
            continue
        for fix in FIX_CATALOG:
            if fix.dimension != key:
                continue
            candidates.append(fix)

    # Always include behavior actions (F5, F6, F8) for all users.
    for fid in ("F5", "F6", "F8"):
        if not any(f.id == fid for f in candidates):
            base = next((f for f in FIX_CATALOG if f.id == fid), None)
            if base:
                candidates.append(base)

    scored = []
    for fix in candidates:
        d = dimensions.get(fix.dimension, {})
        gap = max(0.0, (THRESHOLD - d.get("score", THRESHOLD)) / THRESHOLD) \
            if d.get("score", THRESHOLD) < THRESHOLD else 1.0 if fix.id in ("F5", "F6", "F8") else 0.0
        pri = fix.priority(gap)
        if "cost" in priorities and fix.tier == "equipment":
            pri *= 0.5
        if "sleep" in priorities and fix.dimension in ("D3", "D4"):
            pri *= 1.2
        if "comfort" in priorities and fix.dimension in ("D1", "D2"):
            pri *= 1.2
        scored.append((pri, fix))

    scored.sort(key=lambda t: (-t[0], TIER_ORDER[t[1].tier], t[1].effort))

    # Budget filter (greedy by priority/cost).
    selected: List[Dict[str, Any]] = []
    total = 0.0
    budget_respected = True
    for pri, fix in scored:
        if budget_usd is not None and total + fix.cost_usd > budget_usd:
            # Try to fit free/cheap items only within remaining budget.
            if fix.cost_usd > 0 and total + fix.cost_usd > budget_usd:
                continue
        selected.append({
            "id": fix.id, "dimension": fix.dimension, "tier": fix.tier,
            "action": fix.action, "cost_usd": fix.cost_usd, "effort": fix.effort,
            "impact": fix.impact, "priority": round(pri, 3),
            "evidence": fix.evidence,
            "rationale": f"{fix.dimension} score < {THRESHOLD}; impact {fix.impact}/effort {fix.effort}; {fix.evidence}",
        })
        total += fix.cost_usd
    # Re-rank by tier then priority for output clarity.
    selected.sort(key=lambda x: (TIER_ORDER[x["tier"]], -x["priority"]))
    for i, item in enumerate(selected, 1):
        item["rank"] = i

    # Estimate composite after applying the roadmap (rough: each free fix +5, cheap +8, equip +12,
    # capped at 100 per dimension).
    after = dict(dimensions)
    for item in selected:
        k = item["dimension"]
        if k in after:
            bump = {"free": 5, "cheap": 8, "equipment": 12}.get(item["tier"], 5)
            after[k] = dict(after[k])
            after[k]["score"] = min(100, (after[k].get("score", 0) or 0) + bump)
    est_composite, _ = composite_score(after)

    return {
        "roadmap": selected,
        "budget_usd": budget_usd,
        "total_cost_usd": round(total, 2),
        "budget_respected": budget_usd is None or total <= budget_usd + 1e-6,
        "expected_composite_after": est_composite,
        "safety_monitoring": safety_monitor_flags or [
            "Reassess in 2 weeks; escalate to a clinician if pain persists > 6 weeks or worsens."],
        "devils_advocate": {
            "challenge": "Which high-impact item is least likely to be adopted? Is a cheaper item "
                         "almost as good as the equipment-tier one?",
            "adjustment": "Promote under-rated free actions; demote low-adoption equipment items.",
        },
        "sources": sorted({item["evidence"] for item in selected}),
    }


# --------------------------------------------------------------------------- #
# Full harness (orchestrates the deterministic core)
# --------------------------------------------------------------------------- #
def run_harness(profile: Dict[str, Any], rula_grand: int, reba_grand: int,
                degraded: bool = False) -> Dict[str, Any]:
    """End-to-end deterministic core. Returns the structured deliverable skeleton
    that the agent skill wraps in prose (the markdown sub-skills)."""
    safety = safety_screen(profile)
    if safety["disposition"] == "HALT_AND_ROUTE":
        return {"safety": safety, "halted": True, "disclaimer": DISCLAIMER}
    dims = score_dimensions(profile, rula_grand, reba_grand, degraded=degraded)
    composite, confidence = composite_score(dims["dimensions"], degraded=degraded)
    roadmap = prioritize_roadmap(
        dims["dimensions"], profile.get("budget_usd"),
        profile.get("priorities", []), safety.get("monitor_flags"))
    return {
        "safety": safety,
        "halted": False,
        "dimensions": dims,
        "composite": composite,
        "confidence": confidence,
        "degraded_mode": degraded,
        "roadmap": roadmap,
        "disclaimer": DISCLAIMER,
        "generated_at": datetime.date.today().isoformat(),
    }
