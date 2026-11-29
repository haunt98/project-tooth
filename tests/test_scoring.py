from __future__ import annotations

from dental_standards.scoring import Grade, range_grade, score_features, worst_grade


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
        "finish_line": {"continuity": 1.0, "width_mm": 1.2},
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
        "finish_line": {"continuity": 0.4, "width_mm": 3.0},
    }


def test_range_grade():
    assert range_grade(2.0, (1.75, 2.25), (1.5, 2.5)) == Grade.GOOD
    assert range_grade(1.6, (1.75, 2.25), (1.5, 2.5)) == Grade.AVERAGE
    assert range_grade(3.0, (1.75, 2.25), (1.5, 2.5)) == Grade.POOR
    assert range_grade(None, (1.75, 2.25), (1.5, 2.5)) == Grade.NOT_EVALUABLE


def test_worst_grade_ignores_not_evaluable():
    assert worst_grade(Grade.GOOD, Grade.NOT_EVALUABLE) == Grade.GOOD
    assert worst_grade(Grade.GOOD, Grade.AVERAGE) == Grade.AVERAGE
    assert worst_grade(Grade.POOR, Grade.AVERAGE) == Grade.POOR


def test_score_good_features():
    report = score_features(good_features())
    assert report["score"] == 8.5
    assert report["evaluated_weight"] == 8.5
    assert report["total_weight"] == 9.5
    assert report["normalized_score"] == 1.0
    statuses = {criterion["key"]: criterion["status"] for criterion in report["criteria"]}
    assert statuses["labial_surface"] == Grade.GOOD.value
    assert statuses["model_setup"] == Grade.NOT_EVALUABLE.value


def test_score_poor_features():
    report = score_features(poor_features())
    assert report["score"] == 0.0
    assert report["evaluated_weight"] == 8.5
    assert report["normalized_score"] == 0.0
    statuses = {criterion["key"]: criterion["status"] for criterion in report["criteria"]}
    assert statuses["incisal_reduction"] == Grade.POOR.value
    assert statuses["finish_line"] == Grade.POOR.value
