from __future__ import annotations

from enum import StrEnum
from typing import Any

INCISAL_TARGET_MM = 2.0
INCISAL_GOOD_MM = (1.75, 2.25)
INCISAL_AVERAGE_MM = (1.5, 2.5)
AXIAL_GOOD_MM = (1.0, 1.5)
AXIAL_AVERAGE_MM = (0.7, 1.8)
TAPER_GOOD_DEG = (10.0, 12.0)
TAPER_AVERAGE_DEG = (8.0, 15.0)
FINISH_LINE_GOOD_WIDTH_MM = (1.0, 1.5)
FINISH_LINE_AVERAGE_WIDTH_MM = (0.7, 2.0)
FINISH_LINE_GOOD_CONTINUITY = 0.95
FINISH_LINE_AVERAGE_CONTINUITY = 0.75
FINISH_LINE_FAIL_CONTINUITY = 0.5
FINISH_LINE_GOOD_WAVINESS_MM = 0.35
FINISH_LINE_AVERAGE_WAVINESS_MM = 0.8
FINISH_LINE_MIN_BOUNDARY_POINTS = 30
SURFACE_GOOD_ROUGHNESS_UM = 50.0
SURFACE_AVERAGE_ROUGHNESS_UM = 120.0
SURFACE_GOOD_CREASE_FRACTION = 0.002
SURFACE_AVERAGE_CREASE_FRACTION = 0.01
SURFACE_FAIL_CREASE_FRACTION = 0.02
SURFACE_GOOD_SHARPNESS_DEG = 20.0
SURFACE_AVERAGE_SHARPNESS_DEG = 35.0
SURFACE_GOOD_RESIDUAL_UM = 120.0
SURFACE_FAIL_RESIDUAL_UM = 400.0
VERDICT_GOOD_RATIO = 0.9
VERDICT_AVERAGE_RATIO = 0.6


class Grade(StrEnum):
    GOOD = "tot"
    AVERAGE = "trung_binh"
    POOR = "kem"
    FAIL = "truot"
    NOT_EVALUABLE = "khong_danh_gia_duoc"


_GRADE_FACTOR = {
    Grade.GOOD: 1.0,
    Grade.AVERAGE: 0.5,
    Grade.POOR: 0.0,
    Grade.FAIL: 0.0,
}

_GRADE_ORDER = {
    Grade.GOOD: 0,
    Grade.AVERAGE: 1,
    Grade.POOR: 2,
    Grade.FAIL: 3,
    Grade.NOT_EVALUABLE: 4,
}


def worst_grade(*grades: Grade) -> Grade:
    evaluated = [grade for grade in grades if grade != Grade.NOT_EVALUABLE]
    if not evaluated:
        return Grade.NOT_EVALUABLE
    return max(evaluated, key=lambda grade: _GRADE_ORDER[grade])


def range_grade(
    value: float | None,
    good_range: tuple[float, float],
    average_range: tuple[float, float],
) -> Grade:
    if value is None:
        return Grade.NOT_EVALUABLE
    if good_range[0] <= value <= good_range[1]:
        return Grade.GOOD
    if average_range[0] <= value <= average_range[1]:
        return Grade.AVERAGE
    return Grade.POOR


def taper_grade(value: float | None) -> Grade:
    if value is None:
        return Grade.NOT_EVALUABLE
    taper = abs(value)
    return range_grade(taper, TAPER_GOOD_DEG, TAPER_AVERAGE_DEG)


def finish_line_grade(metrics: dict[str, Any] | None) -> Grade:
    if not metrics:
        return Grade.NOT_EVALUABLE
    continuity = float(metrics.get("continuity", 0.0))
    boundary_points = int(metrics.get("boundary_points", 0))
    waviness = float(metrics.get("waviness_mm", 0.0))
    width = metrics.get("width_mm")
    if (
        boundary_points < FINISH_LINE_MIN_BOUNDARY_POINTS
        or continuity < FINISH_LINE_FAIL_CONTINUITY
    ):
        return Grade.FAIL
    if width is None:
        return Grade.POOR
    width = float(width)
    if (
        continuity >= FINISH_LINE_GOOD_CONTINUITY
        and FINISH_LINE_GOOD_WIDTH_MM[0] <= width <= FINISH_LINE_GOOD_WIDTH_MM[1]
        and waviness <= FINISH_LINE_GOOD_WAVINESS_MM
    ):
        return Grade.GOOD
    if (
        continuity >= FINISH_LINE_AVERAGE_CONTINUITY
        and FINISH_LINE_AVERAGE_WIDTH_MM[0] <= width <= FINISH_LINE_AVERAGE_WIDTH_MM[1]
        and waviness <= FINISH_LINE_AVERAGE_WAVINESS_MM
    ):
        return Grade.AVERAGE
    return Grade.POOR


def prepared_surface_grade(metrics: dict[str, Any] | None) -> Grade:
    if not metrics:
        return Grade.NOT_EVALUABLE
    roughness = metrics.get("roughness_um")
    crease_fraction = metrics.get("crease_fraction")
    sharpness = metrics.get("sharpness_deg")
    residual = metrics.get("residual_p95_um")
    if roughness is None or crease_fraction is None or sharpness is None or residual is None:
        return Grade.NOT_EVALUABLE
    roughness = float(roughness)
    crease_fraction = float(crease_fraction)
    sharpness = float(sharpness)
    residual = float(residual)
    if crease_fraction > SURFACE_FAIL_CREASE_FRACTION or residual > SURFACE_FAIL_RESIDUAL_UM:
        return Grade.FAIL
    if (
        roughness <= SURFACE_GOOD_ROUGHNESS_UM
        and crease_fraction <= SURFACE_GOOD_CREASE_FRACTION
        and sharpness <= SURFACE_GOOD_SHARPNESS_DEG
        and residual <= SURFACE_GOOD_RESIDUAL_UM
    ):
        return Grade.GOOD
    if (
        roughness <= SURFACE_AVERAGE_ROUGHNESS_UM
        and crease_fraction <= SURFACE_AVERAGE_CREASE_FRACTION
        and sharpness <= SURFACE_AVERAGE_SHARPNESS_DEG
    ):
        return Grade.AVERAGE
    return Grade.POOR


def _median_or_none(feature: dict[str, Any] | None) -> float | None:
    if not feature:
        return None
    value = feature.get("median_mm")
    return None if value is None else float(value)


def _taper_or_none(feature: dict[str, Any], key: str) -> float | None:
    value = feature.get(key)
    return None if value is None else float(value)


def _format_mm(value: float | None) -> str:
    return "none" if value is None else f"{value:.2f} mm"


def _format_deg(value: float | None) -> str:
    return "none" if value is None else f"{value:.1f} deg"


def verdict(criteria: list[dict[str, Any]]) -> Grade:
    evaluated = [
        criterion for criterion in criteria if criterion["status"] != Grade.NOT_EVALUABLE.value
    ]
    if not evaluated:
        return Grade.NOT_EVALUABLE
    if any(criterion["status"] == Grade.FAIL.value for criterion in evaluated):
        return Grade.FAIL
    possible = sum(float(criterion["weight"]) for criterion in evaluated)
    earned = sum(float(criterion["points"]) for criterion in evaluated)
    ratio = earned / possible if possible else 0.0
    if ratio >= VERDICT_GOOD_RATIO:
        return Grade.GOOD
    if ratio >= VERDICT_AVERAGE_RATIO:
        return Grade.AVERAGE
    return Grade.POOR


def score_features(features: dict[str, Any]) -> dict[str, Any]:
    reduction = features.get("reduction", {})
    taper = features.get("taper", {})
    finish_line = features.get("finish_line", {})
    prepared_surface = features.get("prepared_surface", {})

    incisal_reduction = _median_or_none(reduction.get("incisal"))
    labial_reduction = _median_or_none(reduction.get("labial"))
    lingual_reduction = _median_or_none(reduction.get("lingual"))
    mesial_reduction = _median_or_none(reduction.get("mesial"))
    distal_reduction = _median_or_none(reduction.get("distal"))

    incisal_grade = range_grade(incisal_reduction, INCISAL_GOOD_MM, INCISAL_AVERAGE_MM)
    labial_reduction_grade = range_grade(labial_reduction, AXIAL_GOOD_MM, AXIAL_AVERAGE_MM)
    lingual_reduction_grade = range_grade(lingual_reduction, AXIAL_GOOD_MM, AXIAL_AVERAGE_MM)
    mesial_reduction_grade = range_grade(mesial_reduction, AXIAL_GOOD_MM, AXIAL_AVERAGE_MM)
    distal_reduction_grade = range_grade(distal_reduction, AXIAL_GOOD_MM, AXIAL_AVERAGE_MM)
    proximal_reduction_grade = worst_grade(mesial_reduction_grade, distal_reduction_grade)

    labial_taper = _taper_or_none(taper, "labial_taper_deg")
    lingual_taper = _taper_or_none(taper, "lingual_taper_deg")
    mesial_taper = _taper_or_none(taper, "mesial_taper_deg")
    distal_taper = _taper_or_none(taper, "distal_taper_deg")
    labial_taper_grade = taper_grade(labial_taper)
    lingual_taper_grade = taper_grade(lingual_taper)
    mesial_taper_grade = taper_grade(mesial_taper)
    distal_taper_grade = taper_grade(distal_taper)
    proximal_taper_grade = worst_grade(mesial_taper_grade, distal_taper_grade)

    labial_grade = worst_grade(labial_reduction_grade, labial_taper_grade)
    lingual_grade = worst_grade(lingual_reduction_grade, lingual_taper_grade)
    proximal_grade = worst_grade(proximal_reduction_grade, proximal_taper_grade)

    criteria: list[dict[str, Any]] = []

    def add(key: str, label: str, weight: float, grade: Grade, value: str, reason: str) -> None:
        criteria.append(
            {
                "key": key,
                "label": label,
                "weight": weight,
                "status": grade.value,
                "points": round(weight * _GRADE_FACTOR.get(grade, 0.0), 3),
                "value": value,
                "reason": reason,
            }
        )

    add(
        "model_setup",
        "Chuan bi mau ham",
        0.5,
        Grade.NOT_EVALUABLE,
        "manual",
        "Requires visual check of plaster cleanup, contact points and gingival margins.",
    )
    add(
        "incisal_reduction",
        "Mai ha thap ria can",
        1.5,
        incisal_grade,
        _format_mm(incisal_reduction),
        f"Target {INCISAL_TARGET_MM:.1f} mm; good {INCISAL_GOOD_MM}, average {INCISAL_AVERAGE_MM}.",
    )
    add(
        "labial_surface",
        "Mai mat ngoai",
        2.0,
        labial_grade,
        f"reduction={_format_mm(labial_reduction)}, taper={_format_deg(labial_taper)}",
        "Worst grade of labial reduction and absolute labial taper.",
    )
    add(
        "lingual_surface",
        "Mai mat trong",
        1.5,
        lingual_grade,
        f"reduction={_format_mm(lingual_reduction)}, taper={_format_deg(lingual_taper)}",
        "Worst grade of lingual reduction and absolute lingual taper.",
    )
    add(
        "proximal_surface",
        "Mai mot ben",
        1.5,
        proximal_grade,
        f"mesial=({_format_mm(mesial_reduction)}, {_format_deg(mesial_taper)}), "
        f"distal=({_format_mm(distal_reduction)}, {_format_deg(distal_taper)})",
        "Worst grade of mesial and distal reduction and taper.",
    )
    add(
        "finish_line",
        "Duong hoan tat",
        2.0,
        finish_line_grade(finish_line),
        "none"
        if finish_line_grade(finish_line) == Grade.NOT_EVALUABLE
        else (
            f"continuity={float(finish_line.get('continuity', 0.0)):.2f}, "
            f"width={_format_mm(finish_line.get('width_mm'))}, "
            f"waviness={_format_mm(finish_line.get('waviness_mm'))}, "
            f"gap={_format_mm(finish_line.get('max_gap_mm'))}"
        ),
        "Ring extraction around the insertion axis: continuity, chamfer width and waviness.",
    )
    add(
        "prepared_surface",
        "Be mat cui rang",
        1.0,
        prepared_surface_grade(prepared_surface),
        "none"
        if prepared_surface_grade(prepared_surface) == Grade.NOT_EVALUABLE
        else (
            f"roughness={float(prepared_surface.get('roughness_um', 0.0)):.1f} um, "
            f"residual_p95={float(prepared_surface.get('residual_p95_um', 0.0)):.1f} um, "
            f"crease={float(prepared_surface.get('crease_fraction', 0.0)):.4f}, "
            f"sharpness={float(prepared_surface.get('sharpness_deg', 0.0)):.1f} deg"
        ),
        "Smoothness, ledge (khac) and line-angle roundness of the prepared stump.",
    )

    evaluated_criteria = [
        criterion for criterion in criteria if criterion["status"] != Grade.NOT_EVALUABLE.value
    ]
    total_weight = sum(float(criterion["weight"]) for criterion in criteria)
    evaluated_weight = sum(float(criterion["weight"]) for criterion in evaluated_criteria)
    score = sum(float(criterion["points"]) for criterion in evaluated_criteria)
    return {
        "criteria": criteria,
        "score": round(score, 3),
        "evaluated_weight": round(evaluated_weight, 3),
        "total_weight": round(total_weight, 3),
        "manual_weight": round(total_weight - evaluated_weight, 3),
        "normalized_score": round(score / evaluated_weight, 3) if evaluated_weight else None,
        "percent": round(100.0 * score / total_weight, 1) if total_weight else None,
        "verdict": verdict(criteria).value,
    }
