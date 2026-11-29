from __future__ import annotations

import itertools
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from .stl import sample_indices


class Surface(StrEnum):
    INCISAL = "incisal"
    LABIAL = "labial"
    LINGUAL = "lingual"
    MESIAL = "mesial"
    DISTAL = "distal"
    UNKNOWN = "unknown"


AXIAL_SURFACES = (Surface.LABIAL, Surface.LINGUAL, Surface.MESIAL, Surface.DISTAL)


@dataclass(frozen=True)
class ToothAxes:
    incisal: np.ndarray
    labial: np.ndarray
    mesial: np.ndarray


def unit(vector: np.ndarray) -> np.ndarray:
    length = np.linalg.norm(vector)
    if length == 0:
        raise ValueError("axis vector must not be zero")
    return vector / length


def build_axes(incisal: np.ndarray, labial: np.ndarray) -> ToothAxes:
    incisal_axis = unit(np.asarray(incisal, dtype=np.float64))
    labial_raw = np.asarray(labial, dtype=np.float64)
    labial_axis = labial_raw - incisal_axis * np.dot(labial_raw, incisal_axis)
    if np.linalg.norm(labial_axis) < 1e-8:
        raise ValueError("labial axis must not be parallel to incisal axis")
    labial_axis = unit(labial_axis)
    mesial_axis = unit(np.cross(labial_axis, incisal_axis))
    return ToothAxes(incisal=incisal_axis, labial=labial_axis, mesial=mesial_axis)


def sample_points(points: np.ndarray, max_points: int) -> np.ndarray:
    return points[sample_indices(len(points), max_points)]


def kabsch(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    source_center = source.mean(axis=0)
    target_center = target.mean(axis=0)
    covariance = (source - source_center).T @ (target - target_center)
    left, _, right_t = np.linalg.svd(covariance)
    rotation = left @ right_t
    if np.linalg.det(rotation) < 0:
        right_t[-1] *= -1
        rotation = left @ right_t
    translation = target_center - source_center @ rotation
    return rotation, translation


def pca_initial_alignment(
    source: np.ndarray,
    target: np.ndarray,
    sample_size: int = 12000,
    target_sample_size: int = 60000,
) -> tuple[np.ndarray, np.ndarray]:
    source_sample = sample_points(source, sample_size)
    target_sample = sample_points(target, sample_size)
    source_center = source_sample.mean(axis=0)
    target_center = target_sample.mean(axis=0)
    source_cov = (source_sample - source_center).T @ (source_sample - source_center)
    target_cov = (target_sample - target_center).T @ (target_sample - target_center)
    _, source_basis = np.linalg.eigh(source_cov)
    _, target_basis = np.linalg.eigh(target_cov)
    source_basis = source_basis[:, ::-1]
    target_basis = target_basis[:, ::-1]
    tree = KDTree(sample_points(target, target_sample_size))
    query_points = source_sample[: min(2000, len(source_sample))]
    best_score = np.inf
    best_rotation = np.eye(3)
    best_translation = np.zeros(3)
    for permutation in itertools.permutations(range(3)):
        for signs in itertools.product((1.0, -1.0), repeat=3):
            candidate_basis = target_basis[:, permutation] * signs
            if np.linalg.det(source_basis @ candidate_basis.T) < 0:
                candidate_basis[:, 0] *= -1
            rotation = source_basis @ candidate_basis.T
            translation = target_center - source_center @ rotation
            distances, _ = tree.query(query_points @ rotation + translation)
            score = float(np.mean(np.minimum(distances, 10.0)))
            if score < best_score:
                best_score = score
                best_rotation = rotation
                best_translation = translation
    return best_rotation, best_translation


def icp(
    source: np.ndarray,
    target: np.ndarray,
    initial_rotation: np.ndarray | None = None,
    initial_translation: np.ndarray | None = None,
    sample_size: int = 20000,
    target_sample_size: int = 60000,
    max_iterations: int = 25,
    max_correspondence_mm: float = 2.0,
    keep_fraction: float = 0.9,
    tolerance_mm: float = 1e-4,
) -> tuple[np.ndarray, np.ndarray, dict[str, float | int]]:
    source_sample = sample_points(source, sample_size)
    target_sample = sample_points(target, target_sample_size)
    tree = KDTree(target_sample)
    rotation = np.eye(3) if initial_rotation is None else initial_rotation.copy()
    if initial_translation is None:
        translation = target_sample.mean(axis=0) - source_sample.mean(axis=0) @ rotation
    else:
        translation = initial_translation.copy()
    current = source_sample @ rotation + translation
    previous_rmse = np.inf
    rmse = np.inf
    used_iterations = 0
    for iteration in range(1, max_iterations + 1):
        distances, indices = tree.query(current)
        threshold = min(max_correspondence_mm, float(np.quantile(distances, keep_fraction)))
        mask = distances <= threshold
        if int(mask.sum()) < 10:
            break
        step_rotation, step_translation = kabsch(current[mask], target_sample[indices[mask]])
        current = current @ step_rotation + step_translation
        rotation = rotation @ step_rotation
        translation = translation @ step_rotation + step_translation
        rmse = float(np.sqrt(np.mean(distances[mask] ** 2)))
        used_iterations = iteration
        if abs(previous_rmse - rmse) < tolerance_mm:
            break
        previous_rmse = rmse
    info: dict[str, float | int] = {
        "iterations": used_iterations,
        "rmse_mm": rmse,
        "source_points": len(source_sample),
        "target_points": len(target_sample),
    }
    return rotation, translation, info


def nearest_distances(
    source: np.ndarray,
    target: np.ndarray,
    target_sample_size: int = 200000,
) -> np.ndarray:
    tree = KDTree(sample_points(target, target_sample_size))
    return tree.query(source)[0]


def classify_surfaces(
    points: np.ndarray,
    normals: np.ndarray,
    center: np.ndarray,
    axes: ToothAxes,
    incisal_normal_threshold: float = 0.6,
) -> np.ndarray:
    relative = points - center
    horizontal = relative - np.outer(relative @ axes.incisal, axes.incisal)
    horizontal_length = np.linalg.norm(horizontal, axis=1)
    radial = np.divide(
        horizontal,
        horizontal_length[:, None],
        out=np.zeros_like(horizontal),
        where=horizontal_length[:, None] > 1e-8,
    )
    labial_component = radial @ axes.labial
    mesial_component = radial @ axes.mesial
    incisal_component = normals @ axes.incisal
    result = np.full(len(points), Surface.UNKNOWN, dtype=object)
    incisal_mask = incisal_component > incisal_normal_threshold
    result[incisal_mask] = Surface.INCISAL
    horizontal_mask = ~incisal_mask
    labial_dominant = np.abs(labial_component) >= np.abs(mesial_component)
    labial_mask = horizontal_mask & labial_dominant
    result[labial_mask] = np.where(
        labial_component[labial_mask] >= 0, Surface.LABIAL, Surface.LINGUAL
    )
    mesial_mask = horizontal_mask & ~labial_dominant
    result[mesial_mask] = np.where(
        mesial_component[mesial_mask] >= 0, Surface.MESIAL, Surface.DISTAL
    )
    return result


def reduction_summary(distances: np.ndarray, labels: np.ndarray) -> dict[str, dict[str, float]]:
    summary: dict[str, dict[str, float]] = {}
    for surface in Surface:
        values = distances[labels == surface]
        if values.size == 0:
            continue
        summary[surface.value] = {
            "count": int(values.size),
            "median_mm": float(np.median(values)),
            "p75_mm": float(np.quantile(values, 0.75)),
            "p95_mm": float(np.quantile(values, 0.95)),
        }
    return summary


def fit_plane(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    centroid = points.mean(axis=0)
    _, _, right_t = np.linalg.svd(points - centroid, full_matrices=False)
    return centroid, right_t[-1]


def taper_summary(
    points: np.ndarray,
    labels: np.ndarray,
    center: np.ndarray,
    axes: ToothAxes,
    min_points: int = 20,
) -> dict[str, float]:
    summary: dict[str, float] = {}
    for surface in AXIAL_SURFACES:
        selected = points[labels == surface]
        if len(selected) < min_points:
            continue
        _, normal = fit_plane(selected)
        radial = selected.mean(axis=0) - center
        radial = radial - axes.incisal * np.dot(radial, axes.incisal)
        if np.dot(normal, radial) < 0:
            normal = -normal
        taper = np.degrees(np.arcsin(np.clip(-np.dot(normal, axes.incisal), -1.0, 1.0)))
        summary[f"{surface.value}_taper_deg"] = float(taper)
        summary[f"{surface.value}_points"] = len(selected)
    pairs = {
        "labial_lingual": (Surface.LABIAL, Surface.LINGUAL),
        "mesial_distal": (Surface.MESIAL, Surface.DISTAL),
    }
    for name, (first, second) in pairs.items():
        first_key = f"{first.value}_taper_deg"
        second_key = f"{second.value}_taper_deg"
        if first_key in summary and second_key in summary:
            summary[f"{name}_convergence_deg"] = summary[first_key] + summary[second_key]
    return summary


def finish_line_summary(
    points: np.ndarray,
    normals: np.ndarray,
    distances: np.ndarray,
    center: np.ndarray,
    axes: ToothAxes,
    threshold_mm: float = 0.35,
    band_mm: float = 0.6,
    angular_bins: int = 36,
) -> dict[str, float]:
    prepared = np.flatnonzero(distances >= threshold_mm)
    unprepared = np.flatnonzero(distances < threshold_mm / 2)
    if prepared.size == 0 or unprepared.size == 0:
        return {}
    unprepared_tree = KDTree(points[unprepared])
    near_unprepared = unprepared_tree.query(points[prepared], distance_upper_bound=band_mm)[0]
    boundary = prepared[near_unprepared <= band_mm]
    if boundary.size == 0:
        return {}
    relative = points - center
    horizontal = relative - np.outer(relative @ axes.incisal, axes.incisal)
    angles = np.arctan2(horizontal @ axes.mesial, horizontal @ axes.labial)
    bins = (
        np.floor(((angles + np.pi) / (2 * np.pi)) * angular_bins + 0.5).astype(int) % angular_bins
    )
    valid_bins = np.unique(bins[np.linalg.norm(horizontal, axis=1) > 1.0])
    boundary_bins = np.unique(bins[boundary])
    continuity = len(boundary_bins) / len(valid_bins) if valid_bins.size else 0.0
    incisal_coordinates = points[boundary] @ axes.incisal
    width = float(np.quantile(incisal_coordinates, 0.9) - np.quantile(incisal_coordinates, 0.1))
    boundary_tree = KDTree(points[boundary])
    neighbor_count = min(3, len(boundary))
    _, neighbors = boundary_tree.query(points[boundary], k=neighbor_count)
    if neighbor_count > 1:
        neighbor_index = neighbors[:, 1]
        cosine = np.sum(normals[boundary] * normals[boundary][neighbor_index], axis=1)
        sharpness = float(np.degrees(np.arccos(np.clip(np.median(cosine), -1.0, 1.0))))
    else:
        sharpness = 0.0
    return {
        "continuity": float(continuity),
        "width_mm": width,
        "sharpness_deg": sharpness,
        "boundary_points": len(boundary),
    }


def auto_roi(
    points: np.ndarray,
    distances: np.ndarray,
    min_distance_mm: float = 0.6,
    max_distance_mm: float = 3.0,
    cluster_radius_mm: float = 2.0,
    roi_radius_mm: float = 3.5,
    labial_axis: np.ndarray | None = None,
    strategy: str = "largest",
    max_cluster_points: int = 20000,
) -> tuple[np.ndarray, np.ndarray, int]:
    prepared = np.flatnonzero((distances >= min_distance_mm) & (distances <= max_distance_mm))
    if prepared.size == 0:
        prepared = np.flatnonzero(distances >= min_distance_mm)
    if prepared.size == 0:
        prepared = np.argsort(distances)[-max(20, len(distances) // 100) :]
    cluster_candidates = prepared[sample_indices(len(prepared), max_cluster_points)]
    tree = KDTree(points[cluster_candidates])
    pairs = tree.query_pairs(cluster_radius_mm, output_type="ndarray")
    if pairs.size == 0:
        cluster = cluster_candidates
    else:
        graph = coo_matrix(
            (np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])),
            shape=(len(cluster_candidates), len(cluster_candidates)),
        )
        _, components = connected_components(graph, directed=False)
        if strategy == "anterior" and labial_axis is not None:
            scores = np.array(
                [
                    np.mean(points[cluster_candidates][components == index] @ labial_axis)
                    for index in range(components.max() + 1)
                ]
            )
            selected = int(np.argmax(scores))
        else:
            sizes = np.bincount(components)
            selected = int(np.argmax(sizes))
        cluster = cluster_candidates[components == selected]
    center = np.median(points[cluster], axis=0)
    all_tree = KDTree(points)
    mask = np.array(
        all_tree.query_ball_point(center, roi_radius_mm),
        dtype=np.int64,
    )
    if mask.size == 0:
        mask = np.array(sample_indices(len(points), 200), dtype=np.int64)
    return center, mask, len(cluster)
