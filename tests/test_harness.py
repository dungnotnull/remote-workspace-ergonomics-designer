#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_harness.py - executable validation of the deterministic core of
`remote-workspace-ergonomics-designer` (idea #190).

Covers:
  * safety gate decision tree (halt / route / proceed / needs_input)
  * RULA/REBA -> action band -> health score conversions
  * composite + confidence computation and weight invariant
  * circadian m-EDI estimation (D3) and evening hygiene (D4)
  * movement/micro-break scoring (D5)
  * roadmap prioritization + budget constraint + override priorities
  * knowledge_updater: hashing/dedupe, relevance scoring, append idempotency,
    CLI flags (--list-queries/--list-sources/--no-network/--dry-run)

Run:  pytest tests/test_harness.py -v
"""
from __future__ import annotations

import os
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", "tools"))
sys.path.insert(0, TOOLS)

import ergonomics_engine as e   # noqa: E402
import knowledge_updater as ku   # noqa: E402


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #
def _base_profile(**overrides):
    p = {
        "pain_regions": ["neck"],
        "pain_intensity_now": 3,
        "pain_intensity_typical": 3,
        "pain_duration_weeks": 2,
        "pain_pattern": "activity-induced",
        "neuro_symptoms": [],
        "radiating_pain": False,
        "onset_event": "gradual",
        "sleep_concern": "none",
        "red_flag_history": [],
    }
    p.update(overrides)
    return p


# --------------------------------------------------------------------------- #
# Weight invariant + conversions
# --------------------------------------------------------------------------- #
def test_weights_sum_to_one():
    assert abs(sum(e.DIMENSION_WEIGHTS.values()) - 1.0) < 1e-9


def test_rula_bands():
    assert e.rula_band(1) == "negligible"
    assert e.rula_band(2) == "negligible"
    assert e.rula_band(4) == "acceptable"
    assert e.rula_band(6) == "investigate"
    assert e.rula_band(7) == "investigate-now"
    assert e.rula_band(9) == "implement-now"


def test_reba_bands():
    assert e.reba_band(1) == "negligible"
    assert e.reba_band(3) == "acceptable"
    assert e.reba_band(7) == "investigate"
    assert e.reba_band(10) == "investigate-now"
    assert e.reba_band(13) == "implement-now"


def test_grand_to_health_monotonic():
    assert e.rula_health(1) == 100
    assert e.rula_health(7) == 0
    assert e.reba_health(1) == 100
    assert e.reba_health(15) == 0
    assert e.rula_health(4) > e.rula_health(6) > e.rula_health(7)


def test_overall_msk_health_average():
    # rula 4 -> 50, reba 7 -> 57 => average 54 (computed from the action-band health map)
    assert e.overall_msk_health(4, 7) == round((e.rula_health(4) + e.reba_health(7)) / 2)


# --------------------------------------------------------------------------- #
# Safety gate
# --------------------------------------------------------------------------- #
def test_safety_needs_input_on_missing():
    r = e.safety_screen({"pain_regions": ["neck"]})
    assert r["status"] == "needs_input"
    assert "pain_intensity_now" in r["missing_fields"]


def test_safety_proceed_benign():
    r = e.safety_screen(_base_profile())
    assert r["disposition"] == "PROCEED"
    assert r["red_flag_codes"] == []


def test_safety_halt_on_radiating_pain():
    p = _base_profile(radiating_pain=True, neuro_symptoms=["tingling"])
    r = e.safety_screen(p)
    assert r["disposition"] == "HALT_AND_ROUTE"
    assert "RF-1" in r["red_flag_codes"]


def test_safety_halt_on_sudden_severe():
    p = _base_profile(pain_intensity_now=8, onset_event="sudden-no-trauma")
    r = e.safety_screen(p)
    assert r["disposition"] == "HALT_AND_ROUTE"
    assert "RF-2" in r["red_flag_codes"]


def test_safety_halt_on_systemic():
    p = _base_profile(red_flag_history=["unexplained-weight-loss"])
    r = e.safety_screen(p)
    assert r["disposition"] == "HALT_AND_ROUTE"
    assert "RF-6" in r["red_flag_codes"]


def test_safety_route_then_proceed_sleep():
    p = _base_profile(sleep_concern="difficulty-falling-asleep",
                      insomnia_nights_per_week=4, insomnia_months=4)
    r = e.safety_screen(p)
    assert r["disposition"] == "ROUTE_THEN_PROCEED"
    assert "RF-10" in r["red_flag_codes"]


def test_safety_halt_blocks_downstream():
    p = _base_profile(radiating_pain=True)
    res = e.run_harness(p, rula_grand=5, reba_grand=6)
    assert res["halted"] is True
    assert "roadmap" not in res


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #
def test_composite_uses_weights():
    dims = {k: {"score": 80, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    comp, conf = e.composite_score(dims)
    assert comp == 80
    assert conf == 1.0


def test_composite_confidence_drops_without_evidence():
    dims = {k: {"score": 80, "evidence": [], "assumptions": ["a"]}
            for k in e.DIMENSION_WEIGHTS}
    _, conf = e.composite_score(dims)
    assert conf == 0.5


def test_d3_south_window_scores_higher_than_north():
    south = e.score_d3({"primary_light_source_day": "daylight-only",
                        "window_orientation": "S", "glare_visible_on_screen": False})
    north = e.score_d3({"primary_light_source_day": "daylight-only",
                        "window_orientation": "N", "glare_visible_on_screen": False})
    assert south.score > north.score


def test_d3_blackout_and_glare_penalty():
    bad = e.score_d3({"primary_light_source_day": "daylight-only",
                     "window_orientation": "N", "window_covering": "blackout",
                     "glare_visible_on_screen": True})
    good = e.score_d3({"primary_light_source_day": "daylight+overhead",
                       "window_orientation": "S", "glare_visible_on_screen": False})
    assert good.score >= 40
    assert bad.score < good.score


def test_d4_evening_none_with_filter_scores_high():
    d = e.score_d4({"evening_screen_use": "none",
                    "uses_blue_light_filter_evening": True,
                    "overhead_light_type": "warm-led"})
    assert d.score == 100


def test_d4_heavy_screen_no_filter_scores_low():
    d = e.score_d4({"evening_screen_use": "heavy",
                    "uses_blue_light_filter_evening": False,
                    "overhead_light_type": "cool-led"})
    assert d.score <= 40


def test_d5_long_sitting_no_breaks_scores_low():
    d = e.score_d5({"continuous_sitting_minutes": 120, "break_frequency": "none",
                    "screen_breaks_20_20_20": False, "has_sit_stand_desk": False})
    assert d.score <= 10


def test_score_dimensions_returns_all_keys():
    p = _base_profile(d1_checklist_score=60, d2_checklist_score=50)
    dims = e.score_dimensions(p, rula_grand=5, reba_grand=6)
    for k in e.DIMENSION_WEIGHTS:
        assert k in dims["dimensions"]


# --------------------------------------------------------------------------- #
# Roadmap
# --------------------------------------------------------------------------- #
def test_roadmap_respects_budget():
    dims = {k: {"score": 40, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    r = e.prioritize_roadmap(dims, budget_usd=0)
    # Budget $0 => only free actions selected.
    for item in r["roadmap"]:
        assert item["cost_usd"] == 0
    assert r["budget_respected"] is True


def test_roadmap_includes_free_first():
    dims = {k: {"score": 40, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    r = e.prioritize_roadmap(dims, budget_usd=1000)
    tiers = [item["tier"] for item in r["roadmap"]]
    assert tiers == sorted(tiers, key=lambda t: e.TIER_ORDER[t])


def test_roadmap_only_for_low_dimensions():
    dims = {k: {"score": 90, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    r = e.prioritize_roadmap(dims, budget_usd=None)
    # All dims above threshold => only the always-on behavior actions (F5,F6,F8).
    ids = {item["id"] for item in r["roadmap"]}
    assert ids.issubset({"F5", "F6", "F8"})


def test_roadmap_priority_override_cost_deprioritizes_equipment():
    dims = {k: {"score": 30, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    with_override = e.prioritize_roadmap(dims, budget_usd=None, priorities=["cost"])
    no_override = e.prioritize_roadmap(dims, budget_usd=None, priorities=[])
    eq_with = [i for i in with_override["roadmap"] if i["tier"] == "equipment"]
    eq_without = [i for i in no_override["roadmap"] if i["tier"] == "equipment"]
    if eq_with and eq_without:
        assert eq_with[0]["priority"] <= eq_without[0]["priority"]


def test_roadmap_expected_composite_improves():
    dims = {k: {"score": 30, "evidence": ["x"], "assumptions": []}
            for k in e.DIMENSION_WEIGHTS}
    r = e.prioritize_roadmap(dims, budget_usd=None)
    assert r["expected_composite_after"] > 30


# --------------------------------------------------------------------------- #
# Full harness
# --------------------------------------------------------------------------- #
def test_run_harness_emits_disclaimer():
    p = _base_profile(d1_checklist_score=60, d2_checklist_score=55)
    res = e.run_harness(p, rula_grand=5, reba_grand=6)
    assert res["disclaimer"]
    assert res["composite"] >= 0
    assert "roadmap" in res


def test_run_harness_degraded_reduces_confidence():
    p = _base_profile(d1_checklist_score=60, d2_checklist_score=55)
    live = e.run_harness(p, rula_grand=5, reba_grand=6, degraded=False)
    deg = e.run_harness(p, rula_grand=5, reba_grand=6, degraded=True)
    assert deg["confidence"] <= live["confidence"]


# --------------------------------------------------------------------------- #
# knowledge_updater
# --------------------------------------------------------------------------- #
def test_source_hash_stable_and_distinct():
    a = ku.source_hash("https://arxiv.org/abs/1234.5678")
    b = ku.source_hash("https://arxiv.org/abs/1234.5678")
    c = ku.source_hash("https://arxiv.org/abs/9999.9999")
    assert a == b
    assert a != c
    assert len(a) == 16


def test_existing_hashes_parses():
    text = "blah\n<!--hash:abcdef0123456789-->\n<!--hash:0000000000000000-->"
    h = ku.existing_hashes(text)
    assert h == {"abcdef0123456789", "0000000000000000"}


def test_relevance_score_in_range():
    s = ku.relevance_score("RULA REBA remote work musculoskeletal",
                           "circadian lighting office RCT", "2026")
    assert 0.0 <= s <= 1.0
    assert s > 0.0


def test_append_entries_dedupes(tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("# brain\n\n## Knowledge Update Log\n- seed\n", encoding="utf-8")
    entry = {"title": "T", "authors": "A", "date": "2026-01-01",
             "url": "https://arxiv.org/abs/1234.56789", "abstract": "RULA REBA remote work"}
    n1 = ku.append_entries([entry], brain_path=str(brain))
    n2 = ku.append_entries([entry], brain_path=str(brain))
    assert n1 == 1
    assert n2 == 0  # dedupe


def test_append_entries_dry_run_writes_nothing(tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("# brain\n", encoding="utf-8")
    before = brain.read_text(encoding="utf-8")
    entry = {"title": "T", "authors": "A", "date": "2026-01-01",
             "url": "https://arxiv.org/abs/1234.56789", "abstract": "RULA REBA remote work"}
    n = ku.append_entries([entry], brain_path=str(brain), dry_run=True)
    assert n == 1
    assert brain.read_text(encoding="utf-8") == before


def test_cli_list_queries(capsys):
    rc = ku.main(["--list-queries"])
    out = capsys.readouterr().out.strip().splitlines()
    assert rc == 0
    assert len(out) == len(ku.SEARCH_QUERIES)


def test_cli_no_network_returns_zero(capsys):
    rc = ku.main(["--no-network", "--dry-run", "--brain",
                  os.path.join(os.path.dirname(ku.DEFAULT_BRAIN), "SECOND-KNOWLEDGE-BRAIN.md")])
    assert rc == 0
