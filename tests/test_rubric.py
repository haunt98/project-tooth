from __future__ import annotations

from dental_standards.rubric import (
    ADJACENT_ADVICE,
    BEVEL_AT_LEAST_TWO_ADVICE,
    BEVEL_UNDER_TWO_ADVICE,
    FINISH_LINE_DEFECT_ADVICE,
    FINISH_LINE_NARROW_ADVICE,
    FINISH_LINE_SUPRA_ADVICE,
    FINISH_LINE_WIDE_ADVICE,
    GENERAL_REDUCTION_ADVICE,
    PLANE_UNSET_APPLY_ADVICE,
    PLANE_UNSET_DO_NOT_APPLY_ADVICE,
    SMOOTHNESS_ADVICE,
    TAPER_HIGH_HIGH_HALF_ADVICE,
    TAPER_HIGH_LOW_HALF_ADVICE,
    TAPER_LOW_ADVICE,
    TRANSITION_ADVICE,
    UNDERCUT_HIGH_HALF_ADVICE,
    UNDERCUT_LOW_HALF_ADVICE,
    score_rubric,
)


def good_report():
    return {
        "registration": {"method": "centroid+icp", "rmse_mm": 0.1},
        "features": {
            "reduction": {
                "incisal": {"median_mm": 1.8, "count": 100},
                "labial": {"median_mm": 1.2, "count": 100},
                "lingual": {"median_mm": 1.2, "count": 100},
                "mesial": {"median_mm": 1.2, "count": 100},
                "distal": {"median_mm": 1.2, "count": 100},
            },
            "plane": {
                "labial_plane_angle_deg": 35.0,
                "labial_axis_angle_deg": 80.0,
                "lingual_plane_angle_deg": 30.0,
                "lingual_axis_angle_deg": 75.0,
                "incisal_bevel_angle_deg": 40.0,
                "incisal_bevel_tilt_labial": -0.3,
                "incisal_bevel_residual_mm": 0.02,
                "incisal_bevel_points": 80.0,
            },
            "surface_taper": {
                "labial_taper_deg": 6.0,
                "labial_taper_sectors": 6,
                "labial_taper_residual_mm": 0.2,
                "labial_taper_spread_deg": 1.0,
                "lingual_taper_deg": 6.0,
                "lingual_taper_sectors": 6,
                "lingual_taper_residual_mm": 0.2,
                "lingual_taper_spread_deg": 1.0,
                "mesial_taper_deg": 6.0,
                "mesial_taper_sectors": 6,
                "mesial_taper_residual_mm": 0.2,
                "mesial_taper_spread_deg": 1.0,
                "distal_taper_deg": 6.0,
                "distal_taper_sectors": 6,
                "distal_taper_residual_mm": 0.2,
                "distal_taper_spread_deg": 1.0,
            },
            "wall_halves": {
                "labial_lower_mm": 1.2,
                "labial_upper_mm": 1.2,
                "lingual_lower_mm": 1.2,
                "lingual_upper_mm": 1.2,
                "mesial_lower_mm": 1.2,
                "mesial_upper_mm": 1.2,
                "distal_lower_mm": 1.2,
                "distal_upper_mm": 1.2,
            },
            "finish_line": {
                "finish_line_type": "chamfer",
                "width_mm": 0.5,
                "continuity": 0.99,
                "fragments": 1,
                "max_gap_mm": 0.05,
                "waviness_mm": 0.1,
                "boundary_points": 200,
                "ring_radius_mm": 2.5,
                "height_range_mm": 2.0,
            },
            "prepared_surface": {
                "points": 5000.0,
                "roughness_um": 20.0,
                "residual_p95_um": 40.0,
                "crease_fraction": 0.0,
                "sharpness_deg": 6.0,
            },
        },
    }


def criterion(report, key):
    return next(item for item in report["rubric"]["criteria"] if item["key"] == key)


def advice_messages(report, criterion_key=None):
    return [
        item["message"]
        for item in report["rubric"]["advice"]
        if criterion_key is None or item["criterion"] == criterion_key
    ]


def test_score_rubric_good_report_scores_full():
    report = good_report()
    report["rubric"] = score_rubric(report)
    rubric = report["rubric"]
    assert rubric["score"] == 17.0
    assert rubric["evaluated_max_points"] == 17.0
    assert rubric["max_points"] == 20.0
    assert rubric["percent"] == 100.0
    assert rubric["grade"] == "tot"
    assert rubric["advice"] == []
    assert criterion(report, "adjacent_integrity")["grade"] == "khong_danh_gia_duoc"


def test_reduction_bands_and_messages():
    report = good_report()
    report["features"]["reduction"]["labial"]["median_mm"] = 0.9
    report["rubric"] = score_rubric(report)
    item = criterion(report, "shape_reduction")
    assert item["points"] == 3.0
    assert item["grade"] == "tot"
    assert item["deductions"][0]["points"] == 1
    messages = advice_messages(report, "shape_reduction")
    assert GENERAL_REDUCTION_ADVICE in messages
    assert "Bạn sắp làm đúng rồi, chỉ cần mài thêm một chút nữa nhé." in messages

    report = good_report()
    report["features"]["reduction"]["labial"]["median_mm"] = 0.4
    report["rubric"] = score_rubric(report)
    item = criterion(report, "shape_reduction")
    assert item["points"] == 1.0
    assert item["deductions"][0]["points"] == 3
    messages = advice_messages(report, "shape_reduction")
    assert (
        "Độ giảm kích thước hiện vẫn còn quá ít so với chuẩn; bạn cần mài thêm nhiều hơn và kiểm tra thường xuyên để đạt đúng độ sâu."
        in messages
    )


def test_incisal_reduction_uses_its_own_bands():
    cases = {
        1.5: ("good", 0),
        2.0: ("good", 0),
        2.1: ("slightly_high", 1),
        2.4: ("high", 2),
        2.6: ("very_high", 3),
        1.1: ("low", 2),
        0.9: ("very_low", 3),
    }
    for value, (_, expected_points) in cases.items():
        report = good_report()
        report["features"]["reduction"]["incisal"]["median_mm"] = value
        report["rubric"] = score_rubric(report)
        item = criterion(report, "shape_reduction")
        assert item["points"] == 4.0 - expected_points, value


def test_plane_clarity_deduction_and_advice_threshold():
    report = good_report()
    report["features"]["plane"]["labial_plane_angle_deg"] = 8.0
    report["rubric"] = score_rubric(report)
    item = criterion(report, "shape_reduction")
    assert item["points"] == 3.0
    assert PLANE_UNSET_APPLY_ADVICE in advice_messages(report, "shape_reduction")

    report = good_report()
    report["features"]["plane"]["labial_plane_angle_deg"] = 8.0
    report["features"]["reduction"]["labial"]["median_mm"] = 1.8
    report["rubric"] = score_rubric(report)
    assert PLANE_UNSET_DO_NOT_APPLY_ADVICE in advice_messages(report, "shape_reduction")


def test_incisal_bevel_deduction_and_advice_threshold():
    report = good_report()
    report["features"]["plane"]["incisal_bevel_angle_deg"] = 10.0
    report["features"]["plane"]["incisal_bevel_tilt_labial"] = 0.0
    report["features"]["reduction"]["incisal"]["median_mm"] = 2.1
    report["rubric"] = score_rubric(report)
    item = criterion(report, "shape_reduction")
    assert item["points"] == 1.0
    assert BEVEL_AT_LEAST_TWO_ADVICE in advice_messages(report, "shape_reduction")

    report = good_report()
    report["features"]["plane"]["incisal_bevel_angle_deg"] = 10.0
    report["features"]["plane"]["incisal_bevel_tilt_labial"] = 0.0
    report["features"]["reduction"]["incisal"]["median_mm"] = 1.3
    report["rubric"] = score_rubric(report)
    assert BEVEL_UNDER_TWO_ADVICE in advice_messages(report, "shape_reduction")


def test_taper_not_evaluable_when_ring_invalid():
    report = good_report()
    report["features"]["finish_line"]["ring_radius_mm"] = 0.3
    report["rubric"] = score_rubric(report)
    item = criterion(report, "taper")
    assert item["grade"] == "khong_danh_gia_duoc"
    assert item["points"] is None


def test_taper_bands_and_messages():
    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = 2.0
    report["rubric"] = score_rubric(report)
    item = criterion(report, "taper")
    assert item["points"] == 2.0
    assert TAPER_LOW_ADVICE in advice_messages(report, "taper")

    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = 9.0
    report["features"]["wall_halves"]["labial_lower_mm"] = 1.0
    report["rubric"] = score_rubric(report)
    item = criterion(report, "taper")
    assert item["points"] == 2.0
    assert TAPER_HIGH_LOW_HALF_ADVICE in advice_messages(report, "taper")

    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = 9.0
    report["features"]["wall_halves"]["labial_lower_mm"] = 1.8
    report["rubric"] = score_rubric(report)
    assert TAPER_HIGH_HIGH_HALF_ADVICE in advice_messages(report, "taper")

    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = 11.0
    report["rubric"] = score_rubric(report)
    assert criterion(report, "taper")["points"] == 1.0


def test_taper_undercut_scores_zero_and_advises():
    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = -3.0
    report["features"]["wall_halves"]["labial_upper_mm"] = 1.0
    report["rubric"] = score_rubric(report)
    item = criterion(report, "taper")
    assert item["points"] == 0.0
    assert item["grade"] == "khong_dat"
    assert UNDERCUT_LOW_HALF_ADVICE in advice_messages(report, "taper")

    report = good_report()
    report["features"]["surface_taper"]["labial_taper_deg"] = -3.0
    report["features"]["wall_halves"]["labial_upper_mm"] = 2.0
    report["rubric"] = score_rubric(report)
    assert UNDERCUT_HIGH_HALF_ADVICE in advice_messages(report, "taper")


def test_transition_and_smoothness_levels():
    report = good_report()
    report["features"]["prepared_surface"]["sharpness_deg"] = 25.0
    report["rubric"] = score_rubric(report)
    assert criterion(report, "transitions")["points"] == 2.0
    assert criterion(report, "surface_smoothness")["points"] == 3.0

    report = good_report()
    report["features"]["prepared_surface"]["sharpness_deg"] = 35.0
    report["rubric"] = score_rubric(report)
    assert criterion(report, "transitions")["points"] == 1.0

    report = good_report()
    report["features"]["prepared_surface"]["roughness_um"] = 300.0
    report["rubric"] = score_rubric(report)
    assert criterion(report, "surface_smoothness")["points"] == 0.0
    assert SMOOTHNESS_ADVICE[3] in advice_messages(report, "surface_smoothness")


def test_finish_line_type_size_bands():
    cases = (
        ("chamfer", 0.5, 0, "tot"),
        ("chamfer", 0.9, 1, "tot"),
        ("chamfer", 1.1, 2, "kha"),
        ("chamfer", 1.4, 3, "trung_binh"),
        ("chamfer", 1.6, 4, "khong_dat"),
        ("shoulder", 1.0, 0, "tot"),
        ("shoulder", 1.3, 1, "tot"),
        ("shoulder", 1.6, 2, "kha"),
        ("shoulder", 1.9, 3, "trung_binh"),
        ("shoulder", 2.1, 4, "khong_dat"),
    )
    for line_type, width, deduction, expected_grade in cases:
        report = good_report()
        report["features"]["finish_line"]["finish_line_type"] = line_type
        report["features"]["finish_line"]["width_mm"] = width
        report["rubric"] = score_rubric(report)
        item = criterion(report, "finish_line")
        assert item["points"] == 4.0 - deduction, (line_type, width)
        assert item["grade"] == expected_grade, (line_type, width)


def test_finish_line_continuity_and_khac():
    report = good_report()
    report["features"]["finish_line"]["waviness_mm"] = 0.6
    report["rubric"] = score_rubric(report)
    item = criterion(report, "finish_line")
    assert item["points"] == 3.0
    assert FINISH_LINE_DEFECT_ADVICE in advice_messages(report, "finish_line")

    report = good_report()
    report["features"]["finish_line"]["continuity"] = 0.7
    report["rubric"] = score_rubric(report)
    item = criterion(report, "finish_line")
    assert item["points"] == 2.0
    assert FINISH_LINE_DEFECT_ADVICE in advice_messages(report, "finish_line")
    assert "Đường hoàn tất không liên tục" in [
        advice["title"] for advice in report["rubric"]["advice"]
    ]


def test_finish_line_advice_messages_and_position():
    report = good_report()
    report["features"]["finish_line"]["width_mm"] = 0.2
    report["rubric"] = score_rubric(report)
    assert FINISH_LINE_NARROW_ADVICE in advice_messages(report, "finish_line")

    report = good_report()
    report["features"]["finish_line"]["width_mm"] = 1.4
    report["rubric"] = score_rubric(report)
    assert FINISH_LINE_WIDE_ADVICE in advice_messages(report, "finish_line")

    report = good_report()
    report["rubric"] = score_rubric(report)
    assert FINISH_LINE_SUPRA_ADVICE not in advice_messages(report, "finish_line")
    assert any(
        "Vị trí đường hoàn tất so với nướu" in note
        for note in criterion(report, "finish_line")["notes"]
    )

    report = good_report()
    report["features"]["finish_line"]["margin_above_gingiva_mm"] = 0.7
    report["rubric"] = score_rubric(report)
    assert FINISH_LINE_SUPRA_ADVICE in advice_messages(report, "finish_line")
    assert criterion(report, "finish_line")["points"] == 4.0


def test_transition_advice_uses_new_messages():
    for sharpness, level in ((25.0, 1), (35.0, 2), (50.0, 3)):
        report = good_report()
        report["features"]["prepared_surface"]["sharpness_deg"] = sharpness
        report["rubric"] = score_rubric(report)
        assert TRANSITION_ADVICE[level] in advice_messages(report, "transitions")


def test_adjacent_integrity_clear_scores_full():
    report = good_report()
    report["features"]["adjacent"] = {"status": "clear", "lesions": []}
    report["rubric"] = score_rubric(report)
    item = criterion(report, "adjacent_integrity")
    assert item["points"] == 3.0
    assert item["grade"] == "tot"
    assert report["rubric"]["score"] == 20.0
    assert report["rubric"]["evaluated_max_points"] == 20.0
    assert report["rubric"]["percent"] == 100.0


def test_adjacent_integrity_lesions_deduct_and_advise():
    cases = (
        ("scratch", 1, 2.0, "kha"),
        ("scratch", 2, 1.0, "trung_binh"),
        ("groove", 1, 2.0, "kha"),
        ("groove", 2, 1.0, "trung_binh"),
        ("defect", 1, 2.0, "kha"),
        ("defect", 2, 1.0, "trung_binh"),
        ("chip_crack", 1, 2.0, "kha"),
        ("chip_crack", 2, 1.0, "trung_binh"),
        ("chip_crack", 3, 0.0, "khong_dat"),
    )
    for kind, severity, points, grade in cases:
        report = good_report()
        report["features"]["adjacent"] = {
            "status": "lesion",
            "lesions": [{"type": kind, "severity": severity}],
        }
        report["rubric"] = score_rubric(report)
        item = criterion(report, "adjacent_integrity")
        assert item["points"] == points, (kind, severity)
        assert item["grade"] == grade, (kind, severity)
        expected_message = ADJACENT_ADVICE[(kind, 2 if severity >= 2 else 1)]
        assert expected_message in advice_messages(report, "adjacent_integrity")


def test_adjacent_integrity_uses_worst_lesion_and_ignores_unknown():
    report = good_report()
    report["features"]["adjacent"] = {
        "status": "lesion",
        "lesions": [
            {"type": "scratch", "severity": 1},
            {"type": "defect", "severity": 2, "details": "mặt gần"},
            {"type": "unknown", "severity": 3},
        ],
    }
    report["rubric"] = score_rubric(report)
    item = criterion(report, "adjacent_integrity")
    assert item["points"] == 1.0
    assert item["deductions"][0]["points"] == 2
    assert "mặt gần" in item["deductions"][0]["details"][1]
    messages = advice_messages(report, "adjacent_integrity")
    assert ADJACENT_ADVICE[("scratch", 1)] in messages
    assert ADJACENT_ADVICE[("defect", 2)] in messages
    assert len(messages) == 2


def test_adjacent_integrity_not_evaluable_without_detection():
    report = good_report()
    report["rubric"] = score_rubric(report)
    assert criterion(report, "adjacent_integrity")["grade"] == "khong_danh_gia_duoc"

    report = good_report()
    report["features"]["adjacent"] = {"status": "lesion", "lesions": []}
    report["rubric"] = score_rubric(report)
    assert criterion(report, "adjacent_integrity")["grade"] == "khong_danh_gia_duoc"


def test_finish_line_not_evaluable_when_missing_or_too_partial():
    report = good_report()
    report["features"]["finish_line"] = {}
    report["rubric"] = score_rubric(report)
    assert criterion(report, "finish_line")["grade"] == "khong_danh_gia_duoc"

    report = good_report()
    report["features"]["finish_line"]["continuity"] = 0.3
    report["rubric"] = score_rubric(report)
    assert criterion(report, "finish_line")["grade"] == "khong_danh_gia_duoc"


def test_high_registration_error_blocks_everything():
    report = good_report()
    report["registration"]["rmse_mm"] = 0.45
    report["rubric"] = score_rubric(report)
    rubric = report["rubric"]
    assert all(item["grade"] == "khong_danh_gia_duoc" for item in rubric["criteria"])
    assert rubric["score"] == 0.0
    assert rubric["percent"] is None
    assert rubric["advice"] == []
    assert rubric["grade"] == "khong_danh_gia_duoc"


def test_score_rubric_handles_empty_report():
    rubric = score_rubric({})
    assert rubric["score"] == 0.0
    assert rubric["evaluated_max_points"] == 0.0
    assert rubric["grade"] == "khong_danh_gia_duoc"
    assert rubric["advice"] == []
