from __future__ import annotations

from enum import StrEnum
from typing import Any

SURFACE_LABELS = {
    "incisal": "Rìa cắn",
    "labial": "Mặt ngoài",
    "lingual": "Mặt trong",
    "mesial": "Mặt gần",
    "distal": "Mặt xa",
}

MAX_POINTS = {
    "shape_reduction": 4,
    "taper": 3,
    "transitions": 3,
    "finish_line": 4,
    "surface_smoothness": 3,
    "adjacent_integrity": 3,
}

CRITERION_LABELS = {
    "shape_reduction": "Hình thể và độ mài giảm kích thước",
    "taper": "Độ thuôn",
    "transitions": "Các góc chuyển tiếp",
    "finish_line": "Đường hoàn tất",
    "surface_smoothness": "Độ mịn của bề mặt phục hình",
    "adjacent_integrity": "Độ nguyên vẹn của mô răng liền kề",
}

MAX_REGISTRATION_RMSE_MM = 0.3
MIN_PREPARED_SURFACE_POINTS = 400
MAX_PLANE_ANGLE_DEG = 12.0
MAX_HORIZONTAL_PLANE_ANGLE_DEG = 25.0
MIN_BEVEL_ANGLE_DEG = 12.0
UNCLEAR_BEVEL_ANGLE_DEG = 20.0
MAX_BEVEL_OUTWARD_TILT = 0.2
MAX_TAPER_RESIDUAL_MM = 0.8
MAX_TAPER_SPREAD_DEG = 12.0
MAX_TAPER_ANGLE_DEG = 40.0
MIN_RING_RADIUS_MM = 1.5
MIN_RING_CONTINUITY = 0.6
MAX_RING_HEIGHT_RANGE_MM = 5.0
MAX_FINISH_LINE_WAVINESS_MM = 0.35
CONTINUOUS_FINISH_LINE = 0.95
MIN_TRUSTED_FINISH_LINE_CONTINUITY = 0.5
GOOD_TO_THRESHOLD = 0.85
FAIR_TO_THRESHOLD = 0.65
AVERAGE_TO_THRESHOLD = 0.45

GENERAL_REDUCTION_ADVICE = (
    "Hãy mài và kiểm soát khoảng cách một cách chậm rãi; trong quá trình thực hiện, "
    "nên kiểm tra lặp lại bằng dấu cao su để đảm bảo độ giảm kích thước chính xác."
)
REDUCTION_BAND_ADVICE = {
    "slightly_low": "Bạn sắp làm đúng rồi, chỉ cần mài thêm một chút nữa nhé.",
    "slightly_high": (
        "Bạn sắp làm đúng rồi, nhưng đang hơi quá tay, nên hãy chú ý kiểm soát ở các lần sau"
    ),
    "low": (
        "Độ giảm kích thước vẫn còn thiếu khá nhiều so với chuẩn, hãy mài thêm có kiểm soát nhé"
    ),
    "high": (
        "Bạn đã mài vượt mức chuẩn khá rõ, hãy giảm tốc độ và kiểm soát lại khoảng cách ở các "
        "lần sau."
    ),
    "very_low": (
        "Độ giảm kích thước hiện vẫn còn quá ít so với chuẩn; bạn cần mài thêm nhiều hơn và "
        "kiểm tra thường xuyên để đạt đúng độ sâu."
    ),
    "very_high": (
        "Bạn đã mài vượt mức chuẩn khá nhiều; hãy dừng lại rà soát lại thao tác, giảm lực và "
        "kiểm soát khoảng cách chặt chẽ hơn ở các lần sau."
    ),
}
PLANE_UNSET_APPLY_ADVICE = (
    "Các mặt bình diện có đủ nhưng chưa rõ ranh giới. Bạn hãy nghiêng mũi khoan thêm theo hướng "
    "tự nhiên của từng bình diện để làm rõ chúng trên cùng một mặt răng — chỉ mài thêm một chút "
    "và luôn kiểm soát khoảng cách cho phép."
)
PLANE_UNSET_DO_NOT_APPLY_ADVICE = (
    "Độ giảm kích thước đã đủ hoặc chạm ngưỡng, nên không mài thêm nữa. Lần sau hãy đặt mũi "
    "khoan đúng trục tự nhiên của từng bình diện trước khi mài, quan sát giữa các quãng nghỉ và "
    "giữ mũi khoan song song với hướng đã chọn ban đầu."
)
BEVEL_UNDER_TWO_ADVICE = (
    "Vì độ giảm kích thước mặt cắn còn dưới 2 mm, bạn có thể mài vát thêm một chút theo hướng tự "
    "nhiên của rìa cắn (nghiêng trong) nhưng vẫn kiểm soát chặt khoảng cách. Lần sau hãy canh góc "
    "nghiêng trước khi mài và kiểm tra thường xuyên giữa các quãng nghỉ."
)
BEVEL_AT_LEAST_TWO_ADVICE = (
    "Mặt vát của rìa cắn chưa rõ, nhưng độ giảm kích thước mặt cắn đã đạt hoặc vượt ngưỡng 2 mm "
    "nên không mài thêm nữa để tránh làm yếu mô răng. Lần sau hãy xác định đúng hướng vát ngay từ "
    "đầu, quan sát giữa các quãng nghỉ và giữ mũi khoan ổn định theo trục đã chọn."
)
TAPER_LOW_ADVICE = (
    "Thành răng đang tạo với thành trục răng một góc trong khoảng 0 đến dưới 3 độ, chưa đạt độ "
    "hội tụ mong muốn. Có thể hiệu chỉnh tối thiểu bằng cách đặt mũi khoan song song để tận dụng "
    "độ thuôn vốn có của mũi khoan, tránh nghiêng quá mức; cần đối chiếu định kỳ trong suốt quá "
    "trình mài."
)
TAPER_HIGH_LOW_HALF_ADVICE = (
    "Thành răng đang tạo với thành trục răng một góc vượt ngưỡng 8 độ; hiện tại mức giảm nửa mặt "
    "dưới về phía đường hoàn tất còn dưới 1,5 mm, có thể hiệu chỉnh tối thiểu tại vùng này nhưng "
    "phải bảo tồn phần trên gần mặt cắn. Cần kiểm tra định kỳ để kiểm soát độ hội tụ."
)
TAPER_HIGH_HIGH_HALF_ADVICE = (
    "Thành răng đang tạo với thành trục răng một góc vượt ngưỡng 8 độ và mức giảm nửa mặt dưới đã "
    "đạt hoặc vượt 1,5 mm; không nên tiếp tục giảm kích thước. Cần đánh giá lại trục mài và đối "
    "chiếu sớm hơn ở các lần thực hành sau."
)
UNDERCUT_LOW_HALF_ADVICE = (
    "Xuất hiện vùng lẹm bất lợi cho phục hình. Hiện tại mức giảm nửa mặt trên về phía mặt cắn còn "
    "dưới 1,5 mm, có thể hiệu chỉnh tối thiểu nhưng phải bảo tồn nửa mặt dưới; cần kiểm tra định "
    "kỳ để kiểm soát độ thuôn."
)
UNDERCUT_HIGH_HALF_ADVICE = (
    "Xuất hiện vùng lẹm bất lợi cho phục hình và mức giảm nửa mặt trên đã đạt hoặc vượt 1,5 mm; "
    "không nên tiếp tục giảm kích thước. Cần đánh giá lại trục mài và đối chiếu sớm hơn ở các lần "
    "thực hành sau."
)
TRANSITION_ADVICE = {
    1: "Sắp được rùi, hãy dùng mũi khoan mịn bo tròn các góc cạnh thêm một chút nhé",
    2: "Cũng tương đối rồi, hãy dùng mũi khoan mịn bo tròn các góc cạnh thêm nữa nhé",
    3: "Các góc cạnh chuyển tiếp còn vuông lắm, hãy dùng mũi khoan mịn bo tròn nhiều chút nhé",
}
FINISH_LINE_NARROW_ADVICE = (
    "Đường hoàn tất chưa đúng thiết kế chuẩn (chamfer/shoulder) nhưng còn thiếu độ rộng "
    "(chamfer < 0,8 mm hoặc shoulder < 1,2 mm), bạn có thể mài chỉnh thêm nhẹ theo đúng biên dạng "
    "chuẩn."
)
FINISH_LINE_WIDE_ADVICE = (
    "Đường hoàn tất chưa đúng thiết kế chuẩn (chamfer/shoulder) và đã vượt ngưỡng "
    "(chamfer > 0,8 mm hoặc shoulder > 1,2 mm), hãy dừng mài thêm, rút kinh nghiệm cho lần sau "
    "nhớ kiểm soát lực, không tì mũi khoan vào thành để tránh làm rộng đường hoàn tất."
)
FINISH_LINE_SUPRA_ADVICE = (
    "Đường hoàn tất còn hơi cao, hãy mài thêm nhé, nhưng luôn chú ý kích thước chuẩn"
)
FINISH_LINE_DEFECT_ADVICE = (
    "Đường hoàn tất chưa đạt lắm, bạn hãy rà lại thám trâm và dùng mũi khoan kiểm soát lực nhẹ "
    "nhàng để hoàn thiện đường hoàn tất hơn nhé"
)
SMOOTHNESS_ADVICE = {
    1: (
        "Bề mặt cùi răng còn một số gờ lồi hoặc vùng gồ ghề nhỏ, còn một số bậc nhấp nhô nhỏ tại "
        "vùng chuyển tiếp. Bạn hãy kiểm tra lại hướng di chuyển của mũi khoan và làm đều vùng tiếp "
        "giáp bằng thao tác hoàn thiện nhẹ nhàng. Chú ý không làm mất các góc chuyển tiếp giải phẫu "
        "cần thiết, giữ nguyên hình thể và độ thuôn đã đạt được nhé. Mình đề xuất bạn dùng mũi "
        "khoan mài mịn với kích thước phù hợp nè."
    ),
    2: (
        "Bề mặt cùi răng chưa đồng đều, còn nhiều gờ lồi, bậc nhấp nhô và vùng gồ ghề, cho thấy quá "
        "trình chuyển tiếp giữa các vùng mài chưa đồng đều. Bạn cần thực hiện thao tác mài theo "
        "trình tự, từng vùng có hệ thống và tránh tạo các vùng lồi lõm do mài không đều kiểm soát "
        "sự tiếp xúc của mũi khoan với bề mặt răng, duy trì hướng di chuyển ổn định và kiểm tra sự "
        "liên tục giữa các vùng sau mỗi giai đoạn sửa soạn. Sau khi hoàn thiện, hãy kiểm tra lại "
        "hình thể và kích thước cùi răng nhé."
    ),
    3: (
        "Bề mặt cùi răng còn nhiều bất thường hình học, ảnh hưởng đáng kể đến độ đồng đều và tính "
        "liên tục. Bạn cần rà soát lại toàn bộ quá trình sửa soạn, xác định các vùng có khuyết tật "
        "và thực hiện hoàn thiện theo hướng dẫn của giảng viên. Đặc biệt, cần tránh mài thêm quá "
        "mức để loại bỏ khuyết tật vì có thể làm thay đổi độ thuôn, kích thước và hình thể cùi "
        "răng đã đạt yêu cầu."
    ),
}
ADJACENT_NOT_EVALUABLE_NOTE = (
    "Không đủ dữ liệu bề mặt hai răng kế cận (mặt gần/mặt xa) trong vùng phân tích để đối chiếu "
    "trước/sau."
)
ADJACENT_LESION_LABELS = {
    "scratch": "Vết xước bề mặt",
    "groove": "Rãnh do mũi khoan",
    "defect": "Khuyết mô răng",
    "chip_crack": "Mẻ hoặc nứt mô răng",
}
ADJACENT_ADVICE = {
    ("scratch", 1): (
        "Răng liền kề đã xuất hiện một số vết xước nhỏ trên bề mặt. Trong những lần thực hành tiếp "
        "theo, bạn cần chú ý kiểm soát hướng di chuyển của mũi khoan, tránh để dụng cụ tiếp xúc "
        "với mặt bên của răng kế cận. Hãy duy trì khoảng cách an toàn và sử dụng phương tiện bảo "
        "vệ răng liền kề khi sửa soạn nhé."
    ),
    ("scratch", 2): (
        "Răng liền kề xuất hiện nhiều vết xước, cho thấy quá trình kiểm soát dụng cụ chưa tốt. Bạn "
        "cần chú ý hơn đến hướng nghiêng và biên độ di chuyển của mũi khoan, đặc biệt tại vùng "
        "tiếp xúc giữa hai răng. Trong những lần thực hành sau, hãy sử dụng dải bảo vệ hoặc dụng "
        "cụ bảo vệ mặt bên răng kế cận để hạn chế tiếp xúc ngoài ý muốn."
    ),
    ("groove", 1): (
        "Răng liền kề đã xuất hiện rãnh nhỏ nghi ngờ do tiếp xúc với mũi khoan. Bạn cần chú ý kiểm "
        "soát đầu mũi khoan khi thao tác ở vùng mặt bên, tránh để phần thân hoặc đầu dụng cụ chạm "
        "vào răng kế cận. Hãy sử dụng phương tiện bảo vệ phù hợp và duy trì tầm nhìn tốt trong "
        "suốt quá trình sửa soạn."
    ),
    ("groove", 2): (
        "Răng liền kề đã xuất hiện rãnh do tiếp xúc với dụng cụ sửa soạn, cho thấy nguy cơ mất mô "
        "răng. Bạn cần dừng thao tác tại vùng này, đánh giá tổn thương và chú ý bảo vệ răng kế cận "
        "tốt hơn trong những lần thực hành tiếp theo."
    ),
    ("defect", 1): (
        "Răng liền kề xuất hiện vùng khuyết khu trú, cho thấy đã có sự mất mô răng ngoài ý muốn. "
        "Bạn cần chú ý giữ khoảng cách giữa mũi khoan và răng kế cận, đặc biệt khi sửa soạn vùng "
        "mặt bên. Trong những lần thực hành tiếp theo, hãy sử dụng dải bảo vệ kim loại hoặc phương "
        "tiện bảo vệ thích hợp để hạn chế nguy cơ tổn thương."
    ),
    ("defect", 2): (
        "Răng liền kề đã xuất hiện vùng mất mô răng rõ rệt, làm thay đổi hình thái bề mặt ban đầu. "
        "Bạn cần dừng thao tác, đánh giá mức độ tổn thương và có hướng xử trí phù hợp. Trong những "
        "lần thực hành tiếp theo, hãy kiểm soát chặt chẽ vị trí đầu mũi khoan, sử dụng dụng cụ "
        "bảo vệ răng kế cận và tránh đưa mũi khoan quá sát mặt bên răng."
    ),
    ("chip_crack", 1): (
        "Răng liền kề có dấu hiệu mẻ răng khu trú. Bạn cần chú ý kiểm soát lực tác động và hướng "
        "di chuyển của dụng cụ, tránh để mũi khoan va chạm trực tiếp vào răng kế cận. Hãy sử dụng "
        "phương tiện bảo vệ phù hợp khi sửa soạn các mặt bên và báo cáo giảng viên để đánh giá "
        "vùng men bị tổn thương."
    ),
    ("chip_crack", 2): (
        "Răng liền kề có dấu hiệu tổn thương cấu trúc, nghi ngờ mẻ hoặc nứt mô răng. Bạn cần dừng "
        "thao tác và thông báo ngay cho giảng viên để kiểm tra lâm sàng, xác định mức độ tổn thương "
        "và hướng xử trí. Không tự ý mài hoặc loại bỏ vùng tổn thương khi chưa có đánh giá chuyên "
        "môn. Trong những lần thực hành tiếp theo, hãy chú ý bảo vệ răng kế cận và kiểm soát lực, "
        "hướng thao tác của dụng cụ."
    ),
}
MARGIN_ABOVE_GINGIVA_MM = 0.5
BAND_DESCRIPTIONS = {
    "slightly_low": "thiếu nhẹ so với khoảng chuẩn",
    "slightly_high": "vượt nhẹ so với khoảng chuẩn",
    "low": "thiếu khá nhiều so với khoảng chuẩn",
    "high": "vượt chuẩn khá rõ",
    "very_low": "thiếu rất nhiều so với khoảng chuẩn",
    "very_high": "vượt chuẩn rất nhiều",
}

GRADE_LABELS = {
    "tot": "Tốt",
    "kha": "Khá",
    "trung_binh": "Trung bình",
    "khong_dat": "Không đạt",
    "khong_danh_gia_duoc": "Không đánh giá được",
}


class RubricGrade(StrEnum):
    GOOD = "tot"
    FAIR = "kha"
    AVERAGE = "trung_binh"
    FAIL = "khong_dat"
    NOT_EVALUABLE = "khong_danh_gia_duoc"


def _grade_for(points: float, max_points: float) -> RubricGrade:
    if points >= max_points:
        return RubricGrade.GOOD
    if max_points >= 4 and points >= max_points - 1:
        return RubricGrade.GOOD
    if points >= 2:
        return RubricGrade.FAIR
    if points >= 1:
        return RubricGrade.AVERAGE
    return RubricGrade.FAIL


def _reduction_band(surface: str, value: float) -> tuple[str, int]:
    if surface == "incisal":
        if value < 1.0:
            return "very_low", 3
        if value < 1.2:
            return "low", 2
        if value < 1.5:
            return "slightly_low", 1
        if value <= 2.0:
            return "good", 0
        if value <= 2.3:
            return "slightly_high", 1
        if value <= 2.5:
            return "high", 2
        return "very_high", 3
    if value < 0.5:
        return "very_low", 3
    if value < 0.7:
        return "low", 2
    if value < 1.0:
        return "slightly_low", 1
    if value <= 1.5:
        return "good", 0
    if value <= 1.8:
        return "slightly_high", 1
    if value <= 2.0:
        return "high", 2
    return "very_high", 3


def _advice(
    criterion: str,
    severity: str,
    title: str,
    message: str,
) -> dict[str, str]:
    return {
        "criterion": criterion,
        "criterion_label": CRITERION_LABELS[criterion],
        "severity": severity,
        "title": title,
        "message": message,
    }


def _deduction(rule: str, points: float, title: str, details: list[str]) -> dict[str, Any]:
    return {"rule": rule, "points": points, "title": title, "details": details}


def _criterion(
    key: str,
    *,
    grade: RubricGrade,
    points: float | None,
    deductions: list[dict[str, Any]],
    notes: list[str],
    evidence: dict[str, Any],
) -> dict[str, Any]:
    return {
        "key": key,
        "label": CRITERION_LABELS[key],
        "max_points": float(MAX_POINTS[key]),
        "points": None if points is None else float(points),
        "grade": grade.value,
        "grade_label": GRADE_LABELS[grade.value],
        "deductions": deductions,
        "notes": notes,
        "evidence": evidence,
    }


def _not_evaluable(key: str, notes: list[str], evidence: dict[str, Any]) -> dict[str, Any]:
    return _criterion(
        key,
        grade=RubricGrade.NOT_EVALUABLE,
        points=None,
        deductions=[],
        notes=notes,
        evidence=evidence,
    )


def plane_angle_missing(plane: dict[str, Any]) -> bool:
    return all(
        plane.get(f"{surface}_plane_angle_deg") is None
        and plane.get(f"{surface}_axis_angle_deg") is None
        for surface in ("labial", "lingual")
    )


def _shape_reduction(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "shape_reduction"
    reduction = features.get("reduction", {})
    plane = features.get("plane", {})
    values: dict[str, float | None] = {}
    for surface in ("labial", "lingual", "mesial", "distal", "incisal"):
        entry = reduction.get(surface) or {}
        value = entry.get("median_mm")
        values[surface] = None if value is None else float(value)
    evidence = {
        "reduction_mm": values,
        "plane_angle_deg": {
            surface: plane.get(f"{surface}_plane_angle_deg") for surface in ("labial", "lingual")
        },
        "incisal_bevel_angle_deg": plane.get("incisal_bevel_angle_deg"),
        "incisal_bevel_tilt_labial": plane.get("incisal_bevel_tilt_labial"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    if all(value is None for value in values.values()):
        return _not_evaluable(
            key, ["Chưa đo được độ giảm kích thước ở bất kỳ mặt nào."], evidence
        ), []

    deductions: list[dict[str, Any]] = []
    advice: list[dict[str, str]] = []
    notes: list[str] = []

    reduction_severity = 0
    reduction_details: list[str] = []
    surface_advice: list[dict[str, str]] = []
    for surface, value in values.items():
        label = SURFACE_LABELS[surface]
        if value is None:
            notes.append(f"Chưa đo được độ giảm kích thước {label.lower()}.")
            continue
        band, severity = _reduction_band(surface, value)
        if severity == 0:
            continue
        reduction_severity = max(reduction_severity, severity)
        reduction_details.append(f"{label}: {value:.2f} mm — {BAND_DESCRIPTIONS[band]}")
        surface_advice.append(
            _advice(
                key,
                "error" if severity >= 2 else "warning",
                f"{label} — độ giảm kích thước {value:.2f} mm",
                REDUCTION_BAND_ADVICE[band],
            )
        )
    if reduction_severity:
        deductions.append(
            _deduction(
                "reduction_amount",
                reduction_severity,
                "Độ giảm kích thước ngoài khoảng chuẩn",
                reduction_details,
            )
        )
        advice.append(
            _advice(key, "info", "Độ giảm kích thước ngoài khoảng chuẩn", GENERAL_REDUCTION_ADVICE)
        )
        advice.extend(surface_advice)

    plane_severity = 0
    plane_details: list[str] = []
    plane_issue = False
    for surface in ("labial", "lingual"):
        label = SURFACE_LABELS[surface]
        axis_angle = plane.get(f"{surface}_axis_angle_deg")
        plane_angle = plane.get(f"{surface}_plane_angle_deg")
        if axis_angle is not None and float(axis_angle) < MAX_HORIZONTAL_PLANE_ANGLE_DEG:
            plane_severity = max(plane_severity, 2)
            plane_issue = True
            plane_details.append(
                f"{label}: bề mặt là một mặt phẳng ngang, không còn bình diện rõ "
                f"(góc với trục răng {float(axis_angle):.0f}°)"
            )
        elif plane_angle is not None and float(plane_angle) < MAX_PLANE_ANGLE_DEG:
            plane_severity = max(plane_severity, 1)
            plane_issue = True
            plane_details.append(
                f"{label}: hai bình diện gần như nằm cùng một mặt phẳng "
                f"(góc {float(plane_angle):.0f}°)"
            )
    if plane_angle_missing(plane):
        notes.append("Chưa đo được độ rõ của các bình diện trên mặt ngoài/mặt trong.")
    if plane_issue:
        deductions.append(
            _deduction(
                "plane_clarity",
                plane_severity,
                "Các mặt bình diện chưa rõ",
                plane_details,
            )
        )
        outer_inner = [
            value for surface, value in values.items() if surface in ("labial", "lingual") and value
        ]
        if outer_inner:
            x = max(outer_inner)
            message = PLANE_UNSET_APPLY_ADVICE if x < 1.5 else PLANE_UNSET_DO_NOT_APPLY_ADVICE
            advice.append(
                _advice(
                    key,
                    "warning" if plane_severity == 1 else "error",
                    f"Các mặt bình diện chưa rõ (độ giảm mặt ngoài/mặt trong tối đa {x:.2f} mm)",
                    message,
                )
            )

    bevel_angle = plane.get("incisal_bevel_angle_deg")
    bevel_tilt = plane.get("incisal_bevel_tilt_labial")
    bevel_severity = 0
    if bevel_angle is None:
        notes.append("Chưa đo được mặt vát rìa cắn (không đủ điểm dữ liệu).")
    else:
        bevel_angle = float(bevel_angle)
        if bevel_tilt is not None and float(bevel_tilt) > MAX_BEVEL_OUTWARD_TILT:
            bevel_severity = 2
            bevel_detail = "Rìa cắn: mặt vát bị nghiêng ra ngoài"
        elif bevel_angle < MIN_BEVEL_ANGLE_DEG:
            bevel_severity = 2
            bevel_detail = "Rìa cắn: không có mặt vát, gần như vuông góc với trục răng"
        elif bevel_angle < UNCLEAR_BEVEL_ANGLE_DEG:
            bevel_severity = 1
            bevel_detail = f"Rìa cắn: mặt vát nghiêng trong chưa rõ ({bevel_angle:.0f}°)"
        else:
            bevel_detail = ""
    if bevel_severity:
        if plane_severity == 0:
            deductions.append(
                _deduction(
                    "incisal_bevel",
                    bevel_severity,
                    "Mặt vát rìa cắn chưa đạt",
                    [bevel_detail],
                )
            )
        else:
            deductions[-1]["points"] = max(deductions[-1]["points"], bevel_severity)
            deductions[-1]["details"].append(bevel_detail)
        y = values.get("incisal")
        if y is not None:
            advice.append(
                _advice(
                    key,
                    "warning" if bevel_severity == 1 else "error",
                    f"Mặt vát rìa cắn chưa rõ (độ giảm rìa cắn {y:.2f} mm)",
                    BEVEL_UNDER_TWO_ADVICE if y < 2.0 else BEVEL_AT_LEAST_TWO_ADVICE,
                )
            )
        else:
            notes.append("Chưa đo được độ giảm rìa cắn nên chưa chọn được lời khuyên cho mặt vát.")

    notes.append("Mặt trong mất gờ bên và vùng lẹm: chưa có phép đo riêng trong pipeline.")
    total_deduction = reduction_severity + max(plane_severity, bevel_severity)
    points = max(0.0, float(MAX_POINTS[key]) - float(total_deduction))
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key, grade=grade, points=points, deductions=deductions, notes=notes, evidence=evidence
    )
    return criterion, advice


def _taper_grade(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "taper"
    taper = features.get("surface_taper", {})
    halves = features.get("wall_halves", {})
    finish_line = features.get("finish_line", {})
    surfaces = ("labial", "lingual", "mesial", "distal")
    evidence: dict[str, Any] = {
        "Góc thuôn (°)": {
            surface: round(float(taper[f"{surface}_taper_deg"]), 1)
            for surface in surfaces
            if taper.get(f"{surface}_taper_deg") is not None
        },
        "Độ lệch so với đường thẳng (mm)": {
            surface: round(float(taper[f"{surface}_taper_residual_mm"]), 2)
            for surface in surfaces
            if taper.get(f"{surface}_taper_residual_mm") is not None
        },
        "Chênh giữa các cung (°)": {
            surface: round(float(taper[f"{surface}_taper_spread_deg"]), 2)
            for surface in surfaces
            if taper.get(f"{surface}_taper_spread_deg") is not None
        },
        "Số cung": {
            surface: int(taper[f"{surface}_taper_sectors"])
            for surface in surfaces
            if taper.get(f"{surface}_taper_sectors") is not None
        },
        "Bán kính vòng (mm)": finish_line.get("ring_radius_mm"),
        "Độ liên tục vòng": finish_line.get("continuity"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    ring_radius = finish_line.get("ring_radius_mm")
    continuity = finish_line.get("continuity")
    height_range = finish_line.get("height_range_mm")
    ring_ok = (
        ring_radius is not None
        and continuity is not None
        and float(ring_radius) >= MIN_RING_RADIUS_MM
        and float(continuity) >= MIN_RING_CONTINUITY
        and (height_range is None or float(height_range) <= MAX_RING_HEIGHT_RANGE_MM)
    )
    if not ring_ok:
        return (
            _not_evaluable(
                key,
                [
                    (
                        "Không xác định được trục răng đủ tin cậy (vòng đường hoàn tất quá nhỏ, "
                        "đứt hoặc lệch cao) nên chưa thể đo góc thuôn."
                    )
                ],
                evidence,
            ),
            [],
        )

    tapers: dict[str, float] = {}
    notes: list[str] = []
    for surface in ("labial", "lingual", "mesial", "distal"):
        value = taper.get(f"{surface}_taper_deg")
        if value is None:
            continue
        sectors = int(taper.get(f"{surface}_taper_sectors", 0))
        residual = taper.get(f"{surface}_taper_residual_mm")
        spread = taper.get(f"{surface}_taper_spread_deg")
        reliable = (
            sectors >= 2
            and residual is not None
            and float(residual) <= MAX_TAPER_RESIDUAL_MM
            and spread is not None
            and float(spread) <= MAX_TAPER_SPREAD_DEG
            and abs(float(value)) <= MAX_TAPER_ANGLE_DEG
        )
        if reliable:
            tapers[surface] = float(value)
        else:
            notes.append(
                f"{SURFACE_LABELS[surface]}: chưa đo tin cậy góc thuôn "
                f"(sectors={sectors}, residual={residual}, spread={spread})."
            )
    if not tapers:
        return (
            _not_evaluable(
                key,
                [
                    (
                        "Chưa đo được góc thuôn tin cậy ở bất kỳ thành nào "
                        "(thành cong hoặc không đủ dữ liệu)."
                    )
                ]
                + notes,
                evidence,
            ),
            [],
        )

    parallel_pairs: set[str] = set()
    pair_tier = 0
    for first, second in (("labial", "lingual"), ("mesial", "distal")):
        if first not in tapers or second not in tapers:
            continue
        total = tapers[first] + tapers[second]
        if total < 0:
            pair_tier = max(pair_tier, 3)
        elif abs(total) < 1.0 and tapers[first] >= 0 and tapers[second] >= 0:
            pair_tier = max(pair_tier, 1)
            parallel_pairs.update((first, second))

    wall_tier = 0
    wall_details: list[str] = []
    advice: list[dict[str, str]] = []
    for surface, value in tapers.items():
        label = SURFACE_LABELS[surface]
        if surface in parallel_pairs:
            continue
        if value < 0:
            tier = 3
            description = "phân kỳ, tạo vùng lẹm"
        elif value < 1.0:
            tier = 2
            description = "quá nhỏ (dưới 1°)"
        elif value < 3.0:
            tier = 1
            description = "nhỏ hơn khoảng 3-8°"
        elif value <= 8.0:
            tier = 0
            description = "trong khoảng 3-8°"
        elif value <= 10.0:
            tier = 1
            description = "lớn hơn khoảng 3-8°"
        else:
            tier = 2
            description = "quá lớn (trên 10°)"
        wall_tier = max(wall_tier, tier)
        if tier:
            wall_details.append(f"{label}: {value:.1f}° — {description}")
        if value < 0:
            q = halves.get(f"{surface}_upper_mm")
            message = (
                UNDERCUT_LOW_HALF_ADVICE
                if q is not None and float(q) < 1.5
                else UNDERCUT_HIGH_HALF_ADVICE
            )
            advice.append(
                _advice(key, "error", f"{label} — góc thuôn {value:.1f}° (phân kỳ)", message)
            )
        elif value < 3.0:
            advice.append(
                _advice(
                    key,
                    "warning" if tier == 1 else "error",
                    f"{label} — góc thuôn {value:.1f}° (quá nhỏ)",
                    TAPER_LOW_ADVICE,
                )
            )
        elif value > 8.0:
            z = halves.get(f"{surface}_lower_mm")
            message = (
                TAPER_HIGH_LOW_HALF_ADVICE
                if z is not None and float(z) < 1.5
                else TAPER_HIGH_HIGH_HALF_ADVICE
            )
            advice.append(
                _advice(
                    key,
                    "warning" if tier == 1 else "error",
                    f"{label} — góc thuôn {value:.1f}° (vượt 8°)",
                    message,
                )
            )
    details: list[str] = list(wall_details)
    if parallel_pairs:
        pairs = [
            f"{SURFACE_LABELS[first]}-{SURFACE_LABELS[second]}"
            for first, second in (("labial", "lingual"), ("mesial", "distal"))
            if first in parallel_pairs and second in parallel_pairs
        ]
        details.append(f"Hai thành đối diện song song: {', '.join(pairs)}")
        advice.append(
            _advice(
                key,
                "warning",
                f"Hai thành đối diện song song ({', '.join(pairs)})",
                TAPER_LOW_ADVICE,
            )
        )

    deduction = max(wall_tier, pair_tier)
    deductions: list[dict[str, Any]] = []
    if deduction:
        deductions.append(
            _deduction(
                "taper_angle",
                deduction,
                "Góc thuôn thành răng chưa đạt",
                details,
            )
        )
    notes.append(
        f"Thành đã đo được: {', '.join(SURFACE_LABELS[surface].lower() for surface in tapers)}."
    )
    points = max(0.0, float(MAX_POINTS[key]) - float(deduction))
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key, grade=grade, points=points, deductions=deductions, notes=notes, evidence=evidence
    )
    return criterion, advice


def _transitions(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "transitions"
    surface = features.get("prepared_surface", {})
    evidence = {
        "sharpness_deg": surface.get("sharpness_deg"),
        "crease_fraction": surface.get("crease_fraction"),
        "points": surface.get("points"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    if not surface or float(surface.get("points", 0)) < MIN_PREPARED_SURFACE_POINTS:
        return (
            _not_evaluable(
                key, ["Không đủ dữ liệu bề mặt cừi răng để chấm góc chuyển tiếp."], evidence
            ),
            [],
        )
    sharpness = float(surface.get("sharpness_deg", 0.0))
    crease = float(surface.get("crease_fraction", 0.0))
    level = 0
    if sharpness > 45.0 or crease > 0.02:
        level = 3
    elif sharpness > 30.0 or crease > 0.005:
        level = 2
    elif sharpness > 20.0 or crease > 0.002:
        level = 1
    deductions: list[dict[str, Any]] = []
    advice: list[dict[str, str]] = []
    if level:
        deductions.append(
            _deduction(
                "transition_roundness",
                level,
                "Góc chuyển tiếp chưa được bo tròn đều",
                [
                    f"Độ sắc góc chuyển tiếp (phân vị 95): {sharpness:.1f}°",
                    f"Tỉ lệ điểm có gờ gãy/khấp: {crease:.3f}",
                ],
            )
        )
        advice.append(
            _advice(
                key,
                "warning" if level == 1 else "error",
                f"Các góc chuyển tiếp chưa bo tròn đều (mức trừ {level})",
                TRANSITION_ADVICE[level],
            )
        )
    points = float(MAX_POINTS[key]) - float(level)
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key,
        grade=grade,
        points=points,
        deductions=deductions,
        notes=["Ngưỡng bo tròn góc là tạm thời; cần giảng viên xác nhận."],
        evidence=evidence,
    )
    return criterion, advice


def _finish_line(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "finish_line"
    finish = features.get("finish_line", {})
    evidence = {
        "finish_line_type": finish.get("finish_line_type"),
        "width_mm": finish.get("width_mm"),
        "margin_above_gingiva_mm": finish.get("margin_above_gingiva_mm"),
        "continuity": finish.get("continuity"),
        "fragments": finish.get("fragments"),
        "max_gap_mm": finish.get("max_gap_mm"),
        "waviness_mm": finish.get("waviness_mm"),
        "boundary_points": finish.get("boundary_points"),
        "margin_band_axis_cos": finish.get("margin_band_axis_cos"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    if not finish:
        return (
            _not_evaluable(key, ["Không dựng được đường hoàn tất từ dữ liệu."], evidence),
            [],
        )
    continuity = float(finish.get("continuity", 0.0))
    if continuity < MIN_TRUSTED_FINISH_LINE_CONTINUITY:
        return (
            _not_evaluable(
                key,
                [
                    (
                        f"Đường hoàn tất chỉ phủ {continuity * 100:.0f}% chu vi — chưa đủ liên tục "
                        "để kết luận; cần kiểm tra lại đường hoàn tất trên phần mềm 3D."
                    )
                ],
                evidence,
            ),
            [],
        )

    line_type = str(finish.get("finish_line_type", "unknown"))
    width = finish.get("width_mm")
    notes: list[str] = []
    deductions: list[dict[str, Any]] = []
    advice: list[dict[str, str]] = []
    above_gingiva = finish.get("margin_above_gingiva_mm")
    if above_gingiva is None:
        notes.append(
            "Vị trí đường hoàn tất so với nướu: chưa đo được từ dữ liệu 3D — cần người chấm."
        )
    elif float(above_gingiva) > MARGIN_ABOVE_GINGIVA_MM:
        advice.append(
            _advice(
                key,
                "warning",
                f"Đường hoàn tất ở trên nướu {float(above_gingiva):.1f} mm",
                FINISH_LINE_SUPRA_ADVICE,
            )
        )
        notes.append(f"Đường hoàn tất ở trên nướu {float(above_gingiva):.1f} mm (> 0,5 mm).")
    if line_type == "unknown":
        notes.append("Chưa phân biệt được loại đường hoàn tất (chamfer/shoulder).")
    size_tier = 0
    size_detail = ""
    if width is None:
        notes.append("Chưa đo được bề rộng đường hoàn tất.")
    else:
        width = float(width)
        if line_type == "chamfer":
            good = (0.3, 0.8)
            tiers = ((0.8, 1.0, 1), (1.0, 1.3, 2), (1.3, 1.5, 3))
        elif line_type == "shoulder":
            good = (0.8, 1.2)
            tiers = ((1.2, 1.5, 1), (1.5, 1.8, 2), (1.8, 2.0, 3))
        else:
            good = (0.3, 1.2)
            tiers = ((1.2, 1.5, 1), (1.5, 1.8, 2), (1.8, 2.0, 3))
        if width < good[0]:
            size_tier = 1
            size_detail = f"Bề rộng {width:.2f} mm nhỏ hơn khoảng {good[0]:.1f}-{good[1]:.1f} mm"
        elif width <= good[1]:
            size_tier = 0
        elif width > 2.0 and line_type in ("shoulder", "unknown"):
            size_tier = 4
            size_detail = f"Bề rộng {width:.2f} mm > 2.0 mm"
        else:
            for low, high, tier in tiers:
                if low < width <= high:
                    size_tier = tier
                    size_detail = (
                        f"Bề rộng {width:.2f} mm vượt khoảng {good[0]:.1f}-{good[1]:.1f} mm "
                        f"(mức trừ {tier})"
                    )
                    break
            else:
                size_tier = 4
                size_detail = f"Bề rộng {width:.2f} mm > 2.0 mm"
        if size_tier:
            deductions.append(
                _deduction(
                    "finish_line_width", size_tier, "Kích thước đường hoàn tất", [size_detail]
                )
            )
            advice.append(
                _advice(
                    key,
                    "warning" if size_tier == 1 else "error",
                    f"Kích thước đường hoàn tất ({line_type}) — {width:.2f} mm",
                    FINISH_LINE_NARROW_ADVICE if width < good[0] else FINISH_LINE_WIDE_ADVICE,
                )
            )
    fragments = finish.get("fragments")
    max_gap = finish.get("max_gap_mm")
    waviness = finish.get("waviness_mm")
    continuous = (
        continuity >= CONTINUOUS_FINISH_LINE
        and (fragments is None or int(fragments) <= 1)
        and (max_gap is None or float(max_gap) <= 0.5)
    )
    khac = waviness is not None and float(waviness) > MAX_FINISH_LINE_WAVINESS_MM
    continuity_tier = 0
    continuity_details: list[str] = []
    if continuous and not khac:
        continuity_tier = 0
    elif continuous and khac:
        continuity_tier = 1
        continuity_details.append(
            f"Đường hoàn tất liên tục nhưng có khấc (gợn {float(waviness):.2f} mm)"
        )
        advice.append(
            _advice(
                key,
                "warning",
                "Đường hoàn tất còn khấc",
                FINISH_LINE_DEFECT_ADVICE,
            )
        )
    else:
        continuity_tier = 2
        continuity_details.append(
            f"Đường hoàn tất không liên tục (phủ {continuity * 100:.0f}% chu vi, "
            f"{int(fragments) if fragments is not None else '?'} mảnh, "
            f"cung thiếu {float(max_gap) if max_gap is not None else 0.0:.2f} mm)"
        )
        if khac:
            continuity_details.append("Có khấc/dợn sóng")
        advice.append(
            _advice(
                key,
                "error",
                "Đường hoàn tất không liên tục",
                FINISH_LINE_DEFECT_ADVICE,
            )
        )
    if continuity_tier:
        deductions.append(
            _deduction(
                "finish_line_continuity",
                continuity_tier,
                "Độ liên tục của đường hoàn tất",
                continuity_details,
            )
        )
    total_deduction = size_tier + continuity_tier
    points = max(0.0, float(MAX_POINTS[key]) - float(total_deduction))
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key, grade=grade, points=points, deductions=deductions, notes=notes, evidence=evidence
    )
    return criterion, advice


def _surface_smoothness(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "surface_smoothness"
    surface = features.get("prepared_surface", {})
    evidence = {
        "roughness_um": surface.get("roughness_um"),
        "residual_p95_um": surface.get("residual_p95_um"),
        "points": surface.get("points"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    if not surface or float(surface.get("points", 0)) < MIN_PREPARED_SURFACE_POINTS:
        return (
            _not_evaluable(key, ["Không đủ dữ liệu bề mặt cừi răng để chấm độ mịn."], evidence),
            [],
        )
    roughness = float(surface.get("roughness_um", 0.0))
    residual = float(surface.get("residual_p95_um", roughness))
    if roughness > 250.0 or residual > 400.0:
        level = 3
    elif roughness > 120.0 or residual > 250.0:
        level = 2
    elif roughness > 50.0 or residual > 120.0:
        level = 1
    else:
        level = 0
    deductions: list[dict[str, Any]] = []
    advice: list[dict[str, str]] = []
    if level:
        deductions.append(
            _deduction(
                "surface_roughness",
                level,
                "Bề mặt cừi răng chưa nhẵn, láng",
                [
                    f"Độ nhám trung vị: {roughness:.1f} µm",
                    f"Phân vị 95 độ lệch cục bộ: {residual:.1f} µm",
                ],
            )
        )
        advice.append(
            _advice(
                key,
                "warning" if level == 1 else "error",
                f"Độ mịn bề mặt cừi răng (mức trừ {level})",
                SMOOTHNESS_ADVICE[level],
            )
        )
    points = float(MAX_POINTS[key]) - float(level)
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key,
        grade=grade,
        points=points,
        deductions=deductions,
        notes=[
            "Không đánh giá các bất thường do nhiễu quét; ngưỡng độ nhám là tạm thời.",
        ],
        evidence=evidence,
    )
    return criterion, advice


def _adjacent_integrity(
    features: dict[str, Any],
    blocked_reason: str | None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    key = "adjacent_integrity"
    adjacent = features.get("adjacent") or {}
    lesions = adjacent.get("lesions") or []
    status = adjacent.get("status")
    evidence: dict[str, Any] = {
        "Trạng thái": {
            "clear": "không phát hiện tổn thương",
            "lesion": "có tổn thương",
        }.get(str(status), "chưa có dữ liệu"),
        "Số tổn thương": len(lesions) if isinstance(lesions, list) else 0,
        "Diện tích tổn thương (mm²)": adjacent.get("lesion_total_area_mm2"),
        "Nền nhiễu (mm)": adjacent.get("baseline_mm"),
    }
    if blocked_reason is not None:
        return _not_evaluable(key, [blocked_reason], evidence), []
    if status == "clear":
        return (
            _criterion(
                key,
                grade=RubricGrade.GOOD,
                points=float(MAX_POINTS[key]),
                deductions=[],
                notes=[],
                evidence=evidence,
            ),
            [],
        )
    if status != "lesion" or not isinstance(lesions, list) or not lesions:
        return _not_evaluable(key, [ADJACENT_NOT_EVALUABLE_NOTE], evidence), []

    worst = 0
    details: list[str] = []
    advice: list[dict[str, str]] = []
    seen_advice: set[tuple[str, int]] = set()
    for lesion in lesions:
        if not isinstance(lesion, dict):
            continue
        kind = lesion.get("type")
        try:
            severity = int(lesion.get("severity") or 0)
        except (TypeError, ValueError):
            continue
        if kind not in ADJACENT_LESION_LABELS or severity not in (1, 2, 3):
            continue
        label = ADJACENT_LESION_LABELS[kind]
        worst = max(worst, severity)
        detail = f"{label} — mức trừ {severity}"
        extra = lesion.get("details")
        if extra:
            detail += f": {extra}"
        details.append(detail)
        advice_key = (str(kind), 2 if severity >= 2 else 1)
        if advice_key not in seen_advice:
            seen_advice.add(advice_key)
            advice.append(
                _advice(
                    key,
                    "error",
                    f"{label} — mức trừ {severity}",
                    ADJACENT_ADVICE[advice_key],
                )
            )
    if worst == 0:
        return _not_evaluable(key, [ADJACENT_NOT_EVALUABLE_NOTE], evidence), []
    deductions = [
        _deduction("adjacent_lesion", worst, "Tổn thương mô răng liền kề", details),
    ]
    points = max(0.0, float(MAX_POINTS[key]) - float(worst))
    grade = _grade_for(points, MAX_POINTS[key])
    criterion = _criterion(
        key, grade=grade, points=points, deductions=deductions, notes=[], evidence=evidence
    )
    return criterion, advice


def _blocked_reason(report: dict[str, Any]) -> str | None:
    registration = report.get("registration") or {}
    rmse = registration.get("rmse_mm")
    if rmse is not None and float(rmse) > MAX_REGISTRATION_RMSE_MM:
        return (
            f"Sai số đăng ký B→A ({float(rmse):.2f} mm) lớn hơn ngưỡng "
            f"{MAX_REGISTRATION_RMSE_MM:.1f} mm — dữ liệu không đủ tin cậy để chấm."
        )
    return None


def score_rubric(report: dict[str, Any]) -> dict[str, Any]:
    features = report.get("features") or {}
    blocked = _blocked_reason(report)
    criteria: list[dict[str, Any]] = []
    advice: list[dict[str, str]] = []
    builders = (
        _shape_reduction,
        _taper_grade,
        _transitions,
        _finish_line,
        _surface_smoothness,
        _adjacent_integrity,
    )
    for builder in builders:
        criterion, criterion_advice = builder(features, blocked)
        criteria.append(criterion)
        advice.extend(criterion_advice)
    evaluated = [
        criterion for criterion in criteria if criterion["grade"] != RubricGrade.NOT_EVALUABLE.value
    ]
    score = sum(float(criterion["points"]) for criterion in evaluated)
    evaluated_max = sum(float(criterion["max_points"]) for criterion in evaluated)
    max_points = sum(float(criterion["max_points"]) for criterion in criteria)
    percent = round(100.0 * score / evaluated_max, 1) if evaluated_max else None
    if percent is None:
        overall = RubricGrade.NOT_EVALUABLE
    elif percent >= 100.0 * GOOD_TO_THRESHOLD:
        overall = RubricGrade.GOOD
    elif percent >= 100.0 * FAIR_TO_THRESHOLD:
        overall = RubricGrade.FAIR
    elif percent >= 100.0 * AVERAGE_TO_THRESHOLD:
        overall = RubricGrade.AVERAGE
    else:
        overall = RubricGrade.FAIL
    return {
        "criteria": criteria,
        "score": round(score, 2),
        "evaluated_max_points": round(evaluated_max, 2),
        "max_points": round(max_points, 2),
        "percent": percent,
        "grade": overall.value,
        "grade_label": GRADE_LABELS[overall.value],
        "advice": advice,
    }
