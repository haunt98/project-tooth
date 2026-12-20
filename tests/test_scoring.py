from __future__ import annotations

from dental_standards.scoring import (
    Grade,
    finish_line_grade,
    range_grade,
    score_features,
    taper_grade,
    verdict,
    worst_grade,
)


def good_features():
    return {
        "reduction": {
            "incisal": {"median_mm": 2.0},
            "labial": {"median_mm": 1.2},
            "lingual": {"median_mm": 1.2},
            "mesial": {"median_mm": 1.2},
            "distal": {"median_mm": 1.2},
        },
        "taper": {
            "labial_taper_deg": 11.0,
            "lingual_taper_deg": 11.0,
            "mesial_taper_deg": 11.0,
            "distal_taper_deg": 11.0,
        },
        "finish_line": {
            "continuity": 1.0,
            "width_mm": 1.2,
            "waviness_mm": 0.1,
            "max_gap_mm": 0.0,
            "boundary_points": 400,
        },
    }


def poor_features():
    return {
        "reduction": {
            "incisal": {"median_mm": 3.5},
            "labial": {"median_mm": 0.4},
            "lingual": {"median_mm": 0.4},
            "mesial": {"median_mm": 0.4},
            "distal": {"median_mm": 0.4},
        },
        "taper": {
            "labial_taper_deg": 22.0,
            "lingual_taper_deg": 22.0,
            "mesial_taper_deg": 22.0,
            "distal_taper_deg": 22.0,
        },
        "finish_line": {
            "continuity": 0.4,
            "width_mm": 3.0,
            "waviness_mm": 1.2,
            "max_gap_mm": 4.0,
            "boundary_points": 200,
        },
    }


def test_range_grade():
    assert range_grade(2.0, (1.75, 2.25), (1.5, 2.5)) == Grade.GOOD
    assert range_grade(1.6, (1.75, 2.25), (1.5, 2.5)) == Grade.AVERAGE
    assert range_grade(3.0, (1.75, 2.25), (1.5, 2.5)) == Grade.POOR
    assert range_grade(None, (1.75, 2.25), (1.5, 2.5)) == Grade.NOT_EVALUABLE


def test_taper_grade_uses_absolute_value():
    assert taper_grade(11.0) == Grade.GOOD
    assert taper_grade(-11.0) == Grade.GOOD
    assert taper_grade(9.0) == Grade.AVERAGE
    assert taper_grade(30.0) == Grade.POOR
    assert taper_grade(None) == Grade.NOT_EVALUABLE


def test_worst_grade_ignores_not_evaluable():
    assert worst_grade(Grade.GOOD, Grade.NOT_EVALUABLE) == Grade.GOOD
    assert worst_grade(Grade.GOOD, Grade.AVERAGE) == Grade.AVERAGE
    assert worst_grade(Grade.POOR, Grade.AVERAGE) == Grade.POOR
    assert worst_grade(Grade.FAIL, Grade.POOR) == Grade.FAIL


def test_finish_line_grade_requires_identifiable_ring():
    assert finish_line_grade({"continuity": 0.3, "boundary_points": 200}) == Grade.FAIL
    assert finish_line_grade({"continuity": 1.0, "boundary_points": 10}) == Grade.FAIL
    assert finish_line_grade(None) == Grade.NOT_EVALUABLE


def test_finish_line_grade_grades_continuity_width_and_waviness():
    good = {"continuity": 1.0, "width_mm": 1.2, "waviness_mm": 0.1, "boundary_points": 300}
    average = {"continuity": 0.8, "width_mm": 1.8, "waviness_mm": 0.6, "boundary_points": 300}
    poor = {"continuity": 0.6, "width_mm": 1.2, "waviness_mm": 0.1, "boundary_points": 300}
    assert finish_line_grade(good) == Grade.GOOD
    assert finish_line_grade(average) == Grade.AVERAGE
    assert finish_line_grade(poor) == Grade.POOR


def test_verdict_returns_fail_when_any_criterion_fails():
    criteria = [
        {"status": Grade.GOOD.value, "weight": 1.0, "points": 1.0},
        {"status": Grade.FAIL.value, "weight": 1.0, "points": 0.0},
    ]
    assert verdict(criteria) == Grade.FAIL


def test_verdict_uses_weighted_ratio():
    criteria = [
        {"status": Grade.GOOD.value, "weight": 3.0, "points": 3.0},
        {"status": Grade.AVERAGE.value, "weight": 1.0, "points": 0.5},
    ]
    assert verdict(criteria) == Grade.AVERAGE
    weak = [
        {"status": Grade.AVERAGE.value, "weight": 1.0, "points": 0.5},
        {"status": Grade.POOR.value, "weight": 3.0, "points": 0.0},
    ]
    assert verdict(weak) == Grade.POOR


def test_score_good_features():
    report = score_features(good_features())
    assert report["score"] == 8.5
    assert report["evaluated_weight"] == 8.5
    assert report["total_weight"] == 9.0
    assert report["manual_weight"] == 0.5
    assert report["normalized_score"] == 1.0
    assert report["percent"] == 94.4
    assert report["verdict"] == Grade.GOOD.value
    statuses = {criterion["key"]: criterion["status"] for criterion in report["criteria"]}
    assert statuses["labial_surface"] == Grade.GOOD.value
    assert statuses["finish_line"] == Grade.GOOD.value
    assert statuses["model_setup"] == Grade.NOT_EVALUABLE.value
    assert "prepared_surface" not in statuses


def test_score_poor_features():
    report = score_features(poor_features())
    assert report["score"] == 0.0
    assert report["evaluated_weight"] == 8.5
    assert report["total_weight"] == 9.0
    assert report["normalized_score"] == 0.0
    assert report["percent"] == 0.0
    assert report["verdict"] == Grade.FAIL.value
    statuses = {criterion["key"]: criterion["status"] for criterion in report["criteria"]}
    assert statuses["incisal_reduction"] == Grade.POOR.value
    assert statuses["finish_line"] == Grade.FAIL.value
    assert "prepared_surface" not in statuses


def test_score_features_marks_unmeasured_items_not_evaluable():
    report = score_features({})
    assert report["score"] == 0.0
    assert report["evaluated_weight"] == 0.0
    assert report["normalized_score"] is None
    assert report["verdict"] == Grade.NOT_EVALUABLE.value
