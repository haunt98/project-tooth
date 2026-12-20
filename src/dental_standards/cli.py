from __future__ import annotations

import argparse
import json
from enum import Enum
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import KDTree

from .geometry import (
    ToothAxes,
    adjacent_tissue_summary,
    auto_roi,
    build_axes,
    classify_surfaces,
    finish_line_ring,
    icp,
    nearest_distances,
    pca_initial_alignment,
    plane_summary,
    prepared_surface_summary,
    radial_taper_summary,
    reduction_summary,
    taper_summary,
    wall_half_reduction_summary,
)
from .rubric import score_rubric
from .scoring import score_features
from .stl import IndexedMesh, Mesh, load_binary_stl, transform_mesh, weld_mesh


def vector_argument(text: str) -> np.ndarray:
    values = [float(part) for part in text.split(",")]
    if len(values) != 3:
        raise argparse.ArgumentTypeError("expected three comma-separated numbers")
    return np.array(values, dtype=np.float64)


def to_jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, dict):
        return {key: to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(item) for item in value]
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dental-standards",
        description="Analyze a before/after pair of crown-preparation STL files.",
    )
    parser.add_argument(
        "--before",
        type=Path,
        default=Path("data/R1-4, B_UpperJaw.stl"),
        help="STL of the intact tooth",
    )
    parser.add_argument(
        "--after",
        type=Path,
        default=Path("data/R1-4, A_UpperJaw.stl"),
        help="STL of the prepared tooth",
    )
    parser.add_argument("--output", type=Path, default=Path("report.json"))
    parser.add_argument("--roi", choices=("auto", "center"), default="auto")
    parser.add_argument("--roi-center", type=vector_argument)
    parser.add_argument("--roi-radius-mm", type=float, default=3.5)
    parser.add_argument("--roi-cluster-radius-mm", type=float, default=2.0)
    parser.add_argument("--roi-min-distance-mm", type=float, default=0.6)
    parser.add_argument("--roi-max-distance-mm", type=float, default=3.0)
    parser.add_argument("--roi-strategy", choices=("anterior", "largest"), default="anterior")
    parser.add_argument("--detail-radius-mm", type=float, default=6.0)
    parser.add_argument("--prepared-threshold-mm", type=float, default=0.3)
    parser.add_argument("--incisal-axis", type=vector_argument, default=np.array([0.0, 0.0, 1.0]))
    parser.add_argument("--labial-axis", type=vector_argument, default=np.array([0.0, -1.0, 0.0]))
    parser.add_argument("--sample-points", type=int, default=20000)
    parser.add_argument("--target-points", type=int, default=120000)
    parser.add_argument("--icp-iterations", type=int, default=25)
    parser.add_argument("--max-correspondence-mm", type=float, default=2.0)
    parser.add_argument("--no-register", action="store_true")
    return parser


def select_roi(
    points: np.ndarray,
    distances: np.ndarray,
    axes: ToothAxes,
    args: argparse.Namespace,
) -> tuple[np.ndarray, np.ndarray, int, str]:
    if args.roi == "center":
        if args.roi_center is None:
            raise ValueError("--roi-center is required when --roi center is used")
        center = np.asarray(args.roi_center, dtype=np.float64)
        tree = KDTree(points)
        mask = np.array(tree.query_ball_point(center, args.roi_radius_mm), dtype=np.int64)
        if mask.size == 0:
            raise ValueError("ROI contains no mesh points; increase --roi-radius-mm")
        return center, mask, int(mask.size), "center"
    center, mask, cluster_size = auto_roi(
        points=points,
        distances=distances,
        min_distance_mm=args.roi_min_distance_mm,
        max_distance_mm=args.roi_max_distance_mm,
        cluster_radius_mm=args.roi_cluster_radius_mm,
        roi_radius_mm=args.roi_radius_mm,
        labial_axis=axes.labial,
        strategy=args.roi_strategy,
    )
    return center, mask, cluster_size, f"auto:{args.roi_strategy}"


def register_meshes(
    before: Mesh,
    after: Mesh,
    args: argparse.Namespace,
) -> tuple[Mesh, dict[str, Any]]:
    if args.no_register:
        return before, {"method": "none"}
    pca_rotation, pca_translation = pca_initial_alignment(
        source=before.centroids,
        target=after.centroids,
        sample_size=min(args.sample_points, 12000),
        target_sample_size=min(args.target_points, 60000),
    )
    candidates: list[dict[str, Any]] = []
    for name, initial_rotation, initial_translation in (
        ("centroid+icp", None, None),
        ("pca+icp", pca_rotation, pca_translation),
    ):
        rotation, translation, info = icp(
            source=before.centroids,
            target=after.centroids,
            initial_rotation=initial_rotation,
            initial_translation=initial_translation,
            sample_size=args.sample_points,
            target_sample_size=args.target_points,
            max_iterations=args.icp_iterations,
            max_correspondence_mm=args.max_correspondence_mm,
        )
        candidates.append(
            {
                "method": name,
                "rotation": rotation,
                "translation_mm": translation,
                **info,
            }
        )
    best = min(candidates, key=lambda candidate: float(candidate["rmse_mm"]))
    return transform_mesh(before, best["rotation"], best["translation_mm"]), best


def detail_submesh(mesh: IndexedMesh, center: np.ndarray, radius_mm: float) -> IndexedMesh:
    centers = mesh.vertices[mesh.faces].mean(axis=1)
    return mesh.submesh(np.linalg.norm(centers - center, axis=1) <= radius_mm)


def analyze(args: argparse.Namespace) -> dict[str, Any]:
    before = load_binary_stl(args.before)
    after = load_binary_stl(args.after)
    registered_before, registration = register_meshes(before, after, args)

    before_mesh = weld_mesh(registered_before)
    after_mesh = weld_mesh(after)
    target_points = max(args.target_points, 200000)
    before_distances = nearest_distances(
        before_mesh.vertices, after.centroids, target_sample_size=target_points
    )
    after_distances = nearest_distances(
        after_mesh.vertices, registered_before.centroids, target_sample_size=target_points
    )

    axes = build_axes(args.incisal_axis, args.labial_axis)
    center, roi_mask, cluster_size, roi_method = select_roi(
        before_mesh.vertices, before_distances, axes, args
    )

    before_roi = before_mesh.vertices[roi_mask]
    before_roi_normals = before_mesh.vertex_normals[roi_mask]
    before_roi_distances = before_distances[roi_mask]
    labels = classify_surfaces(before_roi, before_roi_normals, center, axes)
    prepared = before_roi_distances >= args.prepared_threshold_mm

    after_tree = KDTree(after_mesh.vertices)
    after_roi = np.array(
        after_tree.query_ball_point(center, args.roi_radius_mm * 1.5), dtype=np.int64
    )
    after_roi_points = after_mesh.vertices[after_roi]
    after_prepared = after_distances[after_roi] >= args.prepared_threshold_mm
    after_labels = classify_surfaces(
        after_roi_points, after_mesh.vertex_normals[after_roi], center, axes
    )

    finish_line_mesh = detail_submesh(before_mesh, center, args.detail_radius_mm)
    finish_line_distances = nearest_distances(
        finish_line_mesh.vertices, after.centroids, target_sample_size=target_points
    )
    surface_mesh = detail_submesh(after_mesh, center, args.detail_radius_mm)
    surface_distances = nearest_distances(
        surface_mesh.vertices, registered_before.centroids, target_sample_size=target_points
    )

    finish_line_metrics = finish_line_ring(
        vertices=finish_line_mesh.vertices,
        faces=finish_line_mesh.faces,
        distances=finish_line_distances,
        axes=axes,
        prepared_threshold_mm=args.prepared_threshold_mm,
    )
    ring_center = finish_line_metrics.get("ring_center_mm")
    taper_origin = center if ring_center is None else np.asarray(ring_center, dtype=np.float64)
    prepared_detail = finish_line_distances >= args.prepared_threshold_mm
    detail_labels = classify_surfaces(
        finish_line_mesh.vertices, finish_line_mesh.vertex_normals, taper_origin, axes
    )
    prepared_roi = before_roi_distances[prepared]
    prepared_labels = labels[prepared]
    prepared_points = before_roi[prepared]

    features = {
        "reduction": reduction_summary(prepared_roi, prepared_labels),
        "taper": taper_summary(
            after_roi_points[after_prepared], after_labels[after_prepared], center, axes
        ),
        "finish_line": finish_line_metrics,
        "prepared_surface": prepared_surface_summary(
            points=surface_mesh.vertices,
            normals=surface_mesh.vertex_normals,
            distances=surface_distances,
            prepared_threshold_mm=args.prepared_threshold_mm,
        ),
        "surface_taper": radial_taper_summary(
            finish_line_mesh.vertices[prepared_detail],
            detail_labels[prepared_detail],
            taper_origin,
            axes,
        ),
        "plane": plane_summary(prepared_points, prepared_labels, center, axes),
        "wall_halves": wall_half_reduction_summary(
            prepared_points, prepared_labels, prepared_roi, center, axes
        ),
        "adjacent": adjacent_tissue_summary(
            before_mesh.vertices,
            before_mesh.faces,
            before_distances,
            center,
            axes,
            args.prepared_threshold_mm,
        ),
    }
    report = {
        "inputs": {
            "before": str(args.before),
            "after": str(args.after),
        },
        "registration": registration,
        "roi": {
            "method": roi_method,
            "center_mm": center,
            "radius_mm": args.roi_radius_mm,
            "detail_radius_mm": args.detail_radius_mm,
            "points": int(roi_mask.size),
            "prepared_points": int(prepared.sum()),
            "prepared_cluster_points": cluster_size,
        },
        "axes": {
            "incisal": axes.incisal,
            "labial": axes.labial,
            "mesial": axes.mesial,
        },
        "features": features,
        "scoring": score_features(features),
    }
    report["rubric"] = score_rubric(report)
    return report


def format_score_table(scoring: dict[str, Any]) -> str:
    rows = []
    for index, criterion in enumerate(scoring["criteria"], start=1):
        points = (
            "-"
            if criterion["status"] == "khong_danh_gia_duoc"
            else f"{float(criterion['points']):.2f}"
        )
        rows.append(
            f"{index:2d} {criterion['label']:<22.22s} {float(criterion['weight']):>5.2f} "
            f"{criterion['status']:<22.22s} {points:>6s}"
        )
    header = f"{'':2s} {'tieu chi':<22.22s} {'diem':>5s} {'trang thai':<22.22s} {'dat':>6s}"
    total = (
        f"{'':2s} {'TONG':<22.22s} {float(scoring['total_weight']):>5.2f} "
        f"{'':<22.22s} {float(scoring['score']):>6.2f}"
    )
    return "\n".join([header, *rows, total])


def format_rubric_table(rubric: dict[str, Any]) -> str:
    rows = []
    for index, criterion in enumerate(rubric["criteria"], start=1):
        points = (
            "-"
            if criterion["points"] is None
            else f"{float(criterion['points']):.1f}/{float(criterion['max_points']):.0f}"
        )
        rows.append(
            f"{index:2d} {criterion['label']:<38.38s} {criterion['grade_label']:<22.22s} "
            f"{points:>7s}"
        )
    header = f"{'':2s} {'tieu chi':<38.38s} {'xep loai':<22.22s} {'diem':>7s}"
    return "\n".join([header, *rows])


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = analyze(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(to_jsonable(report), indent=2) + "\n")
    scoring = report["scoring"]
    rubric = report["rubric"]
    print(f"report: {args.output}")
    print(format_rubric_table(rubric))
    print(
        f"rubric: {rubric['score']} / {rubric['evaluated_max_points']} diem da cham "
        f"(toi da {rubric['max_points']}), {rubric['percent']}%, xep loai {rubric['grade']}"
    )
    print()
    print(format_score_table(scoring))
    print(
        f"checklist: {scoring['score']} / {scoring['total_weight']} "
        f"({scoring['percent']}%), auto-evaluated {scoring['evaluated_weight']}, "
        f"manual {scoring['manual_weight']}, verdict {scoring['verdict']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
