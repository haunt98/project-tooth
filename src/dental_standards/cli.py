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
    auto_roi,
    build_axes,
    classify_surfaces,
    finish_line_summary,
    icp,
    nearest_distances,
    pca_initial_alignment,
    reduction_summary,
    taper_summary,
)
from .scoring import score_features
from .stl import Mesh, load_binary_stl, transform_mesh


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
    parser.add_argument("--incisal-axis", type=vector_argument, default=np.array([0.0, 0.0, 1.0]))
    parser.add_argument("--labial-axis", type=vector_argument, default=np.array([0.0, -1.0, 0.0]))
    parser.add_argument("--sample-points", type=int, default=20000)
    parser.add_argument("--target-points", type=int, default=120000)
    parser.add_argument("--icp-iterations", type=int, default=25)
    parser.add_argument("--max-correspondence-mm", type=float, default=2.0)
    parser.add_argument("--no-register", action="store_true")
    return parser


def select_roi(
    before: Mesh,
    distances: np.ndarray,
    axes: ToothAxes,
    args: argparse.Namespace,
) -> tuple[np.ndarray, np.ndarray, int, str]:
    if args.roi == "center":
        if args.roi_center is None:
            raise ValueError("--roi-center is required when --roi center is used")
        center = np.asarray(args.roi_center, dtype=np.float64)
        tree = KDTree(before.centroids)
        mask = np.array(tree.query_ball_point(center, args.roi_radius_mm), dtype=np.int64)
        if mask.size == 0:
            raise ValueError("ROI contains no mesh faces; increase --roi-radius-mm")
        return center, mask, int(mask.size), "center"
    center, mask, cluster_size = auto_roi(
        points=before.centroids,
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


def analyze(args: argparse.Namespace) -> dict[str, Any]:
    before = load_binary_stl(args.before)
    after = load_binary_stl(args.after)
    registered_before, registration = register_meshes(before, after, args)
    distances = nearest_distances(
        source=registered_before.centroids,
        target=after.centroids,
        target_sample_size=args.target_points,
    )
    axes = build_axes(args.incisal_axis, args.labial_axis)
    center, roi_mask, cluster_size, roi_method = select_roi(
        registered_before, distances, axes, args
    )

    before_roi = registered_before.centroids[roi_mask]
    before_roi_normals = registered_before.normals[roi_mask]
    before_roi_distances = distances[roi_mask]
    labels = classify_surfaces(before_roi, before_roi_normals, center, axes)

    after_tree = KDTree(after.centroids)
    after_roi = np.array(
        after_tree.query_ball_point(center, args.roi_radius_mm * 1.5), dtype=np.int64
    )
    after_labels = classify_surfaces(
        after.centroids[after_roi], after.normals[after_roi], center, axes
    )

    features = {
        "reduction": reduction_summary(before_roi_distances, labels),
        "taper": taper_summary(after.centroids[after_roi], after_labels, center, axes),
        "finish_line": finish_line_summary(
            points=before_roi,
            normals=before_roi_normals,
            distances=before_roi_distances,
            center=center,
            axes=axes,
        ),
    }
    return {
        "inputs": {
            "before": str(args.before),
            "after": str(args.after),
        },
        "registration": registration,
        "roi": {
            "method": roi_method,
            "center_mm": center,
            "radius_mm": args.roi_radius_mm,
            "faces": len(roi_mask),
            "prepared_cluster_faces": cluster_size,
        },
        "axes": {
            "incisal": axes.incisal,
            "labial": axes.labial,
            "mesial": axes.mesial,
        },
        "features": features,
        "scoring": score_features(features),
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = analyze(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(to_jsonable(report), indent=2) + "\n")
    scoring = report["scoring"]
    print(f"report: {args.output}")
    print(f"score: {scoring['score']} / {scoring['total_weight']}")
    print(f"evaluated: {scoring['evaluated_weight']} / {scoring['total_weight']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
