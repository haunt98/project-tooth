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


class Grade(StrEnum):
    GOOD = "tot"
    AVERAGE = "trung_binh"
    POOR = "kem"
    NOT_EVALUABLE = "khong_danh_gia_duoc"


_GRADE_FACTOR = {
    Grade.GOOD: 1.0,
    Grade.AVERAGE: 0.5,
    Grade.POOR: 0.0,
}

_GRADE_ORDER = {
    Grade.GOOD: 0,
    Grade.AVERAGE: 1,
    Grade.POOR: 2,
    Grade.NOT_EVALUABLE: 3,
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


def _median_or_none(feature: dict[str, Any] | None) -> float | None:
    if not feature:
        return None
    value = feature.get("median_mm")
    return None if value is None else float(value)


def _taper_or_none(feature: dict[str, Any], key: str) -> float | None:
    value = feature.get(key)
    return None if value is None else float(value)


def score_features(features: dict[str, Any]) -> dict[str, Any]:
    reduction = features.get("reduction", {})
    taper = features.get("taper", {})
    finish_line = features.get("finish_line", {})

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
    labial_taper_grade = range_grade(labial_taper, TAPER_GOOD_DEG, TAPER_AVERAGE_DEG)
    lingual_taper_grade = range_grade(lingual_taper, TAPER_GOOD_DEG, TAPER_AVERAGE_DEG)
    mesial_taper_grade = range_grade(mesial_taper, TAPER_GOOD_DEG, TAPER_AVERAGE_DEG)
    distal_taper_grade = range_grade(distal_taper, TAPER_GOOD_DEG, TAPER_AVERAGE_DEG)
    proximal_taper_grade = worst_grade(mesial_taper_grade, distal_taper_grade)

    labial_grade = worst_grade(labial_reduction_grade, labial_taper_grade)
    lingual_grade = worst_grade(lingual_reduction_grade, lingual_taper_grade)
    proximal_grade = worst_grade(proximal_reduction_grade, proximal_taper_grade)

    continuity = finish_line.get("continuity")
    width = finish_line.get("width_mm")
    if continuity is not None:
        continuity = float(continuity)
    if width is not None:
        width = float(width)
    if continuity is None or width is None:
        finish_line_grade = Grade.NOT_EVALUABLE
    elif (
        continuity >= 0.9 and FINISH_LINE_GOOD_WIDTH_MM[0] <= width <= FINISH_LINE_GOOD_WIDTH_MM[1]
    ):
        finish_line_grade = Grade.GOOD
    elif (
        continuity >= 0.7
        and FINISH_LINE_AVERAGE_WIDTH_MM[0] <= width <= FINISH_LINE_AVERAGE_WIDTH_MM[1]
    ):
        finish_line_grade = Grade.AVERAGE
    else:
        finish_line_grade = Grade.POOR

    criteria: list[dict[str, Any]] = []

    def add(key: str, label: str, weight: float, grade: Grade, value: str, reason: str) -> None:
        criteria.append(
            {
                "key": key,
                "label": label,
                "weight": weight,
                "status": grade.value,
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
        "none" if incisal_reduction is None else f"{incisal_reduction:.2f} mm",
        f"Target {INCISAL_TARGET_MM:.1f} mm; good {INCISAL_GOOD_MM}, average {INCISAL_AVERAGE_MM}.",
    )
    add(
        "labial_surface",
        "Mai mat ngoai",
        2.0,
        labial_grade,
        f"reduction={labial_reduction}, taper={labial_taper}",
        "Worst grade of labial reduction and labial taper.",
    )
    add(
        "lingual_surface",
        "Mai mat trong",
        1.5,
        lingual_grade,
        f"reduction={lingual_reduction}, taper={lingual_taper}",
        "Worst grade of lingual reduction and lingual taper.",
    )
    add(
        "proximal_surface",
        "Mai mot ben",
        1.5,
        proximal_grade,
        f"mesial=({mesial_reduction}, {mesial_taper}), distal=({distal_reduction}, {distal_taper})",
        "Worst grade of mesial and distal reduction and taper.",
    )
    add(
        "finish_line",
        "Duong hoan tat",
        2.0,
        finish_line_grade,
        "none"
        if finish_line_grade == Grade.NOT_EVALUABLE
        else f"continuity={continuity}, width={width}",
        "Proxy metrics; confirm definition of finish-line width with a prosthodontist.",
    )
    add(
        "prepared_surface",
        "Be mat cui rang",
        0.5,
        Grade.NOT_EVALUABLE,
        "manual",
        "Surface smoothness and rounded line angles need expert visual confirmation.",
    )

    evaluated_weight = sum(
        criterion["weight"]
        for criterion in criteria
        if criterion["status"] != Grade.NOT_EVALUABLE.value
    )
    score = sum(
        criterion["weight"] * _GRADE_FACTOR[Grade(criterion["status"])]
        for criterion in criteria
        if criterion["status"] != Grade.NOT_EVALUABLE.value
    )
    return {
        "criteria": criteria,
        "score": round(score, 3),
        "evaluated_weight": round(evaluated_weight, 3),
        "total_weight": round(sum(criterion["weight"] for criterion in criteria), 3),
        "normalized_score": round(score / evaluated_weight, 3) if evaluated_weight else None,
    }
