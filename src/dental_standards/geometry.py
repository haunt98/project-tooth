from __future__ import annotations

import itertools
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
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
MARGIN_SHOULDER_COS = 0.85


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
    max_plane_residual_mm: float = 0.25,
) -> dict[str, float]:
    summary: dict[str, float] = {}
    for surface in AXIAL_SURFACES:
        selected = points[labels == surface]
        if len(selected) < min_points:
            continue
        centroid, normal = fit_plane(selected)
        residual = float(np.median(np.abs((selected - centroid) @ normal)))
        summary[f"{surface.value}_plane_residual_mm"] = residual
        summary[f"{surface.value}_points"] = len(selected)
        if residual > max_plane_residual_mm:
            continue
        radial = selected.mean(axis=0) - center
        radial = radial - axes.incisal * np.dot(radial, axes.incisal)
        if np.dot(normal, radial) < 0:
            normal = -normal
        taper = np.degrees(np.arcsin(np.clip(-np.dot(normal, axes.incisal), -1.0, 1.0)))
        summary[f"{surface.value}_taper_deg"] = float(taper)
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


def adjacent_face_pairs(faces: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    edges = np.stack((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]), axis=1).reshape(-1, 2)
    edges = np.sort(edges, axis=1)
    owners = np.repeat(np.arange(len(faces)), 3)
    keys = edges[:, 0].astype(np.int64) * (int(faces.max()) + 1) + edges[:, 1]
    order = np.argsort(keys, kind="stable")
    ordered = keys[order]
    starts = np.flatnonzero(np.r_[True, ordered[1:] != ordered[:-1]])
    counts = np.diff(np.r_[starts, len(ordered)])
    paired = starts[counts == 2]
    return edges[order][paired], owners[order][paired], owners[order][paired + 1]


def boundary_edges(faces: np.ndarray, prepared_face_mask: np.ndarray) -> np.ndarray:
    shared, first, second = adjacent_face_pairs(faces)
    return shared[prepared_face_mask[first] != prepared_face_mask[second]]


def geodesic_field(
    points: np.ndarray,
    sources: np.ndarray,
    neighbor_count: int = 10,
    max_edge_mm: float = 1.5,
) -> np.ndarray:
    count = len(points)
    neighbors = min(neighbor_count, count)
    distances, indices = KDTree(points).query(points, k=neighbors, workers=-1)
    rows = np.repeat(np.arange(count), neighbors)
    columns = np.asarray(indices).reshape(count, neighbors).ravel()
    lengths = np.asarray(distances).reshape(count, neighbors).ravel()
    valid = (lengths > 0) & (lengths <= max_edge_mm)
    graph = coo_matrix(
        (lengths[valid], (rows[valid], columns[valid])),
        shape=(count, count),
    ).tocsr()
    return dijkstra(graph, directed=False, indices=np.asarray(sources), min_only=True)


def _bin_median(values: np.ndarray, bins: np.ndarray, count: int) -> tuple[np.ndarray, np.ndarray]:
    medians = np.full(count, np.nan)
    sizes = np.bincount(bins, minlength=count)
    for index in range(count):
        selected = values[bins == index]
        if selected.size:
            medians[index] = float(np.median(selected))
    return medians, sizes


def _circular_gap_deg(covered: np.ndarray) -> float:
    if covered.all():
        return 0.0
    if not covered.any():
        return 360.0
    doubled = np.concatenate((covered, covered))
    longest = 0
    current = 0
    for flag in doubled:
        current = 0 if flag else current + 1
        longest = max(longest, current)
    return 360.0 * min(longest, len(covered)) / len(covered)


def _circular_smooth(values: np.ndarray, window: int) -> np.ndarray:
    total = len(values)
    padded = np.concatenate((values[-window:], values, values[:window]))
    kernel = np.ones(window) / window
    return np.convolve(padded, kernel, mode="same")[window : window + total]


def _fill_bins(values: np.ndarray, covered: np.ndarray) -> np.ndarray:
    if covered.all():
        return values.copy()
    indices = np.arange(len(values))
    filled = values.copy()
    filled[~covered] = np.interp(
        indices[~covered],
        np.concatenate(
            (
                indices[covered] - len(values),
                indices[covered],
                indices[covered] + len(values),
            )
        ),
        np.tile(values[covered], 3),
    )
    return filled


def _robust_scale(values: np.ndarray) -> float:
    if values.size == 0:
        return 0.0
    return float(1.4826 * np.median(np.abs(values)))


def separation_threshold(values: np.ndarray, iterations: int = 30) -> float:
    low, high = np.quantile(values, [0.1, 0.9])
    for _ in range(iterations):
        boundary = (low + high) / 2
        lower = values[values <= boundary]
        upper = values[values > boundary]
        if lower.size == 0 or upper.size == 0:
            break
        new_low, new_high = float(lower.mean()), float(upper.mean())
        if abs(new_low - low) < 1e-4 and abs(new_high - high) < 1e-4:
            low, high = new_low, new_high
            break
        low, high = new_low, new_high
    return float((low + high) / 2)


def _prepared_face_mask(
    vertices: np.ndarray,
    faces: np.ndarray,
    distances: np.ndarray,
    threshold_mm: float,
    neighbor_count: int,
    smooth_iterations: int,
) -> np.ndarray:
    count = len(vertices)
    neighbors = min(neighbor_count, count)
    _, indices = KDTree(vertices).query(vertices, k=neighbors, workers=-1)
    indices = np.asarray(indices).reshape(count, neighbors)
    prepared = (distances >= threshold_mm).astype(np.float64)
    for _ in range(smooth_iterations):
        prepared = prepared[indices].mean(axis=1)
    return prepared[faces].mean(axis=1) >= 0.5


def _ring_axis(ring: np.ndarray, axes: ToothAxes) -> np.ndarray:
    relative = ring - ring.mean(axis=0)
    height = relative @ axes.incisal
    horizontal = relative - np.outer(height, axes.incisal)
    return ring.mean(axis=0) + np.median(horizontal, axis=0)


def _cylindrical(
    points: np.ndarray,
    origin: np.ndarray,
    axes: ToothAxes,
    angular_bins: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    relative = points - origin
    height = relative @ axes.incisal
    horizontal = relative - np.outer(height, axes.incisal)
    radius = np.linalg.norm(horizontal, axis=1)
    angle = np.arctan2(horizontal @ axes.mesial, horizontal @ axes.labial)
    bins = np.clip(
        np.floor((angle + np.pi) / (2 * np.pi) * angular_bins).astype(np.int64),
        0,
        angular_bins - 1,
    )
    return radius, height, bins


def _select_ring_fragment(
    points: np.ndarray,
    bins: np.ndarray,
    heights: np.ndarray,
    cluster_radius_mm: float,
    min_boundary_points: int,
) -> tuple[np.ndarray, int]:
    pairs = KDTree(points).query_pairs(cluster_radius_mm, output_type="ndarray")
    if pairs.size == 0:
        return np.arange(len(points)), 1
    graph = coo_matrix(
        (np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])),
        shape=(len(points), len(points)),
    )
    _, components = connected_components(graph, directed=False)
    sizes = np.bincount(components)
    candidates = np.flatnonzero(sizes >= min_boundary_points)
    if candidates.size == 0:
        candidates = np.array([int(np.argmax(sizes))])
    best_index = int(candidates[0])
    best_score = -1.0
    for index in candidates:
        members = components == index
        coverage = float(np.unique(bins[members]).size)
        spread = float(np.quantile(heights[members], 0.9) - np.quantile(heights[members], 0.1))
        score = coverage / (1.0 + spread)
        if score > best_score:
            best_score = score
            best_index = int(index)
    return np.flatnonzero(components == best_index), int(np.count_nonzero(candidates.size))


def finish_line_ring(
    vertices: np.ndarray,
    faces: np.ndarray,
    distances: np.ndarray,
    axes: ToothAxes,
    prepared_threshold_mm: float | None = 0.3,
    angular_bins: int = 72,
    min_bin_points: int = 1,
    neighbor_count: int = 8,
    smooth_iterations: int = 3,
    ramp_fraction: float = 0.9,
    ramp_start_mm: float = 0.2,
    merge_radius_mm: float = 2.5,
    peak_min_mm: float = 0.5,
    smooth_window: int = 5,
    min_boundary_points: int = 30,
    cluster_radius_mm: float = 1.0,
    max_edge_mm: float = 1.5,
) -> dict[str, Any]:
    if len(faces) == 0:
        return {}
    threshold = (
        separation_threshold(distances)
        if prepared_threshold_mm is None
        else float(prepared_threshold_mm)
    )
    prepared_faces = _prepared_face_mask(
        vertices, faces, distances, threshold, neighbor_count, smooth_iterations
    )
    crossing = boundary_edges(faces, prepared_faces)
    if crossing.size == 0:
        return {}
    boundary = np.unique(crossing)
    if boundary.size < min_boundary_points:
        return {}

    ring = vertices[boundary]
    origin = _ring_axis(ring, axes)
    _, heights, bins = _cylindrical(ring, origin, axes, angular_bins)
    selected, fragments = _select_ring_fragment(
        ring, bins, heights, cluster_radius_mm, min_boundary_points
    )
    if selected.size < min_boundary_points:
        return {}

    boundary = boundary[selected]
    ring = vertices[boundary]
    origin = _ring_axis(ring, axes)
    ring_radius, ring_height, ring_bins = _cylindrical(ring, origin, axes, angular_bins)
    bin_heights, bin_sizes = _bin_median(ring_height, ring_bins, angular_bins)
    bin_radii, _ = _bin_median(ring_radius, ring_bins, angular_bins)
    covered = bin_sizes >= min_bin_points
    if not covered.any():
        return {}

    continuity = float(covered.sum() / angular_bins)
    filled_heights = _fill_bins(bin_heights, covered)
    filled_radii = _fill_bins(bin_radii, covered)
    window = min(smooth_window, angular_bins)
    height_waviness = _robust_scale(
        filled_heights[covered] - _circular_smooth(filled_heights, window)[covered]
    )
    radius_waviness = _robust_scale(
        filled_radii[covered] - _circular_smooth(filled_radii, window)[covered]
    )
    height_range = float(
        np.quantile(filled_heights[covered], 0.9) - np.quantile(filled_heights[covered], 0.1)
    )
    ring_radius = float(np.median(filled_radii[covered]))

    outer_faces = _prepared_face_mask(
        vertices, faces, distances, ramp_start_mm, neighbor_count, smooth_iterations
    )
    outer_crossing = boundary_edges(faces, outer_faces)
    sources = np.array([], dtype=np.int64)
    if outer_crossing.size:
        outer_vertices = np.unique(outer_crossing)
        distance_to_ring = KDTree(ring).query(vertices[outer_vertices])[0]
        sources = outer_vertices[distance_to_ring <= merge_radius_mm]
    if sources.size < min_boundary_points:
        sources = boundary

    geo = geodesic_field(vertices, sources, max_edge_mm=max_edge_mm)
    _, _, vertex_bins = _cylindrical(vertices, origin, axes, angular_bins)
    widths: list[float] = []
    for index in np.flatnonzero(covered):
        reachable = (vertex_bins == index) & np.isfinite(geo)
        if int(reachable.sum()) < 5:
            continue
        depth = distances[reachable]
        peak = float(np.quantile(depth, 0.85))
        if peak < peak_min_mm:
            continue
        order = np.argsort(geo[reachable], kind="stable")
        ordered_depth = depth[order]
        ordered_geo = geo[reachable][order]
        hits = np.flatnonzero(ordered_depth >= ramp_fraction * peak)
        if hits.size:
            widths.append(float(ordered_geo[hits[0]]))

    kept_edges = crossing[np.isin(crossing[:, 0], boundary) & np.isin(crossing[:, 1], boundary)]
    metrics: dict[str, Any] = {
        "continuity": continuity,
        "covered_bins": int(covered.sum()),
        "total_bins": int(angular_bins),
        "fragments": fragments,
        "max_gap_mm": float(np.radians(_circular_gap_deg(covered)) * ring_radius),
        "waviness_mm": max(height_waviness, radius_waviness),
        "height_waviness_mm": height_waviness,
        "radius_waviness_mm": radius_waviness,
        "height_range_mm": height_range,
        "ring_radius_mm": ring_radius,
        "ring_center_mm": origin,
        "ring_length_mm": float(
            np.linalg.norm(vertices[kept_edges[:, 0]] - vertices[kept_edges[:, 1]], axis=1).sum()
        ),
        "prepared_threshold_mm": threshold,
        "boundary_points": int(boundary.size),
        "width_bins": len(widths),
        "finish_line_type": "unknown",
    }
    if widths:
        width_values = np.asarray(widths)
        metrics["width_mm"] = float(np.median(width_values))
        metrics["width_p25_mm"] = float(np.quantile(width_values, 0.25))
        metrics["width_p75_mm"] = float(np.quantile(width_values, 0.75))
        band = np.isfinite(geo) & (geo <= float(np.median(width_values)))
        if int(band.sum()) >= 10:
            normals = vertex_normals(vertices, faces)
            band_cos = float(np.median(np.abs(normals[band] @ axes.incisal)))
            metrics["margin_band_axis_cos"] = band_cos
            metrics["finish_line_type"] = (
                "shoulder" if band_cos >= MARGIN_SHOULDER_COS else "chamfer"
            )
    return metrics


def vertex_normals(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    v1 = vertices[faces[:, 0]]
    v2 = vertices[faces[:, 1]]
    v3 = vertices[faces[:, 2]]
    crossed = np.cross(v2 - v1, v3 - v1)
    corners = faces.ravel()
    accumulated = np.column_stack(
        [
            np.bincount(
                corners,
                weights=np.repeat(crossed[:, axis], 3),
                minlength=len(vertices),
            )
            for axis in range(3)
        ]
    )
    lengths = np.linalg.norm(accumulated, axis=1, keepdims=True)
    return np.divide(accumulated, lengths, out=np.zeros_like(accumulated), where=lengths > 0)


def radial_taper_summary(
    points: np.ndarray,
    labels: np.ndarray,
    origin: np.ndarray,
    axes: ToothAxes,
    sectors: int = 24,
    min_points_per_sector: int = 20,
    min_span_mm: float = 1.5,
) -> dict[str, float | int]:
    relative = points - origin
    heights = relative @ axes.incisal
    horizontal = relative - np.outer(heights, axes.incisal)
    radius = np.linalg.norm(horizontal, axis=1)
    angle = np.arctan2(horizontal @ axes.mesial, horizontal @ axes.labial)
    bins = np.clip(
        np.floor((angle + np.pi) / (2 * np.pi) * sectors).astype(np.int64), 0, sectors - 1
    )
    per_surface: dict[str, list[tuple[float, float]]] = {}
    for sector in range(sectors):
        selected = bins == sector
        if int(selected.sum()) < min_points_per_sector:
            continue
        z = heights[selected]
        if float(np.ptp(z)) < min_span_mm:
            continue
        r = radius[selected]
        slope, intercept = np.polyfit(z, r, 1)
        residual = float(np.median(np.abs(r - (slope * z + intercept))))
        sector_labels = labels[selected]
        counts = {
            surface.value: int((sector_labels == surface.value).sum()) for surface in AXIAL_SURFACES
        }
        dominant = max(counts, key=lambda key: counts[key])
        if counts[dominant] == 0:
            continue
        taper = float(np.degrees(np.arctan(-slope)))
        per_surface.setdefault(dominant, []).append((taper, residual))
    summary: dict[str, float | int] = {}
    for surface in AXIAL_SURFACES:
        entries = per_surface.get(surface.value, [])
        if not entries:
            continue
        tapers = np.array([entry[0] for entry in entries])
        residuals = np.array([entry[1] for entry in entries])
        summary[f"{surface.value}_taper_deg"] = float(np.median(tapers))
        summary[f"{surface.value}_taper_sectors"] = len(entries)
        summary[f"{surface.value}_taper_residual_mm"] = float(np.median(residuals))
        summary[f"{surface.value}_taper_spread_deg"] = float(
            np.quantile(tapers, 0.75) - np.quantile(tapers, 0.25)
        )
    return summary


def plane_summary(
    points: np.ndarray,
    labels: np.ndarray,
    origin: np.ndarray,
    axes: ToothAxes,
    min_points: int = 30,
    incisal_min_points: int = 15,
) -> dict[str, float]:
    heights = (points - origin) @ axes.incisal
    summary: dict[str, float] = {}
    for surface in AXIAL_SURFACES:
        selected = labels == surface.value
        if int(selected.sum()) < min_points:
            continue
        surface_points = points[selected]
        _, whole_normal = fit_plane(surface_points)
        if np.dot(whole_normal, axes.incisal) < 0:
            whole_normal = -whole_normal
        summary[f"{surface.value}_axis_angle_deg"] = float(
            np.degrees(np.arccos(np.clip(np.dot(whole_normal, axes.incisal), -1.0, 1.0)))
        )
        if int(selected.sum()) < 2 * min_points:
            continue
        surface_heights = heights[selected]
        median_height = float(np.median(surface_heights))
        lower = surface_points[surface_heights <= median_height]
        upper = surface_points[surface_heights > median_height]
        if len(lower) < min_points or len(upper) < min_points:
            continue
        _, lower_normal = fit_plane(lower)
        _, upper_normal = fit_plane(upper)
        if np.dot(lower_normal, upper_normal) < 0:
            upper_normal = -upper_normal
        angle = float(np.degrees(np.arccos(np.clip(np.dot(lower_normal, upper_normal), -1.0, 1.0))))
        summary[f"{surface.value}_plane_angle_deg"] = angle
    incisal = labels == Surface.INCISAL.value
    if int(incisal.sum()) >= incisal_min_points:
        centroid, normal = fit_plane(points[incisal])
        if np.dot(normal, axes.incisal) < 0:
            normal = -normal
        summary["incisal_bevel_angle_deg"] = float(
            np.degrees(np.arccos(np.clip(np.dot(normal, axes.incisal), -1.0, 1.0)))
        )
        summary["incisal_bevel_tilt_labial"] = float(np.dot(normal, axes.labial))
        summary["incisal_bevel_residual_mm"] = float(
            np.median(np.abs((points[incisal] - centroid) @ normal))
        )
        summary["incisal_bevel_points"] = float(int(incisal.sum()))
    return summary


def wall_half_reduction_summary(
    points: np.ndarray,
    labels: np.ndarray,
    distances: np.ndarray,
    origin: np.ndarray,
    axes: ToothAxes,
    min_points: int = 20,
) -> dict[str, float]:
    heights = (points - origin) @ axes.incisal
    summary: dict[str, float] = {}
    for surface in Surface:
        selected = labels == surface.value
        if int(selected.sum()) < 2 * min_points:
            continue
        surface_heights = heights[selected]
        median_height = float(np.median(surface_heights))
        values = distances[selected]
        lower = values[surface_heights <= median_height]
        upper = values[surface_heights > median_height]
        if lower.size < min_points or upper.size < min_points:
            continue
        summary[f"{surface.value}_lower_mm"] = float(np.median(lower))
        summary[f"{surface.value}_upper_mm"] = float(np.median(upper))
    return summary


def prepared_surface_summary(
    points: np.ndarray,
    normals: np.ndarray,
    distances: np.ndarray,
    prepared_threshold_mm: float = 0.3,
    neighbor_count: int = 16,
    crease_deg: float = 40.0,
    min_points: int = 100,
) -> dict[str, float]:
    prepared = distances >= prepared_threshold_mm
    if int(prepared.sum()) < min_points:
        return {}
    selected = points[prepared]
    selected_normals = normals[prepared]
    count = len(selected)
    neighbors = min(neighbor_count, count)
    _, indices = KDTree(selected).query(selected, k=neighbors, workers=-1)
    indices = np.asarray(indices).reshape(count, neighbors)
    patches = selected[indices]
    centered = patches - patches.mean(axis=1, keepdims=True)
    covariance = np.einsum("nki,nkj->nij", centered, centered)
    _, eigenvectors = np.linalg.eigh(covariance)
    patch_normals = eigenvectors[:, :, 0]
    offsets = np.einsum("nki,ni->nk", centered, patch_normals)
    residuals = np.sqrt(np.mean(offsets**2, axis=1))
    cosines = np.abs(np.einsum("ni,nki->nk", selected_normals, selected_normals[indices]))
    cosines[:, 0] = 0.0
    angles = np.degrees(np.arccos(np.clip(cosines.max(axis=1), 0.0, 1.0)))
    return {
        "points": float(count),
        "roughness_um": float(1000.0 * np.median(residuals)),
        "residual_p95_um": float(1000.0 * np.quantile(residuals, 0.95)),
        "crease_fraction": float(np.mean(angles > crease_deg)),
        "sharpness_deg": float(np.quantile(angles, 0.95)),
        "sharpness_p99_deg": float(np.quantile(angles, 0.99)),
    }


def adjacent_tissue_summary(
    vertices: np.ndarray,
    faces: np.ndarray,
    distances: np.ndarray,
    center: np.ndarray,
    axes: ToothAxes,
    prepared_threshold_mm: float = 0.3,
    neighbor_reach_mm: float = 6.0,
    incisal_margin_mm: float = 2.0,
    side_cos_min: float = 0.7,
    min_area_mm2: float = 1.0,
    min_component_points: int = 20,
    min_neighbor_points: int = 200,
    scratch_max_area_mm2: float = 2.0,
    scratch_max_excess_mm: float = 0.35,
    groove_max_area_mm2: float = 8.0,
    groove_max_excess_mm: float = 0.8,
    max_lesions: int = 6,
) -> dict[str, Any]:
    if len(vertices) == 0 or len(faces) == 0:
        return {}
    prepared = distances >= prepared_threshold_mm
    prepared_idx = np.flatnonzero(prepared)
    if prepared_idx.size < min_component_points:
        return {}
    edges = np.concatenate((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]))
    remap = np.full(len(vertices), -1, dtype=np.int64)
    remap[prepared_idx] = np.arange(prepared_idx.size)
    edge_a = remap[edges[:, 0]]
    edge_b = remap[edges[:, 1]]
    keep = (edge_a >= 0) & (edge_b >= 0)
    graph = coo_matrix(
        (np.ones(int(keep.sum())), (edge_a[keep], edge_b[keep])),
        shape=(prepared_idx.size, prepared_idx.size),
    ).tocsr()
    _, labels = connected_components(graph, directed=False)
    nearest_index = int(np.argmin(np.linalg.norm(vertices[prepared_idx] - center, axis=1)))
    main_label = int(labels[remap[prepared_idx[nearest_index]]])
    main_mask = np.zeros(len(vertices), dtype=bool)
    main_mask[prepared_idx[labels == main_label]] = True
    main_points = vertices[main_mask]
    tooth_center = main_points.mean(axis=0)
    relative = vertices - tooth_center
    mesial_coord = relative @ axes.mesial
    incisal_coord = relative @ axes.incisal
    main_mesial = mesial_coord[main_mask]
    main_incisal = incisal_coord[main_mask]
    mesial_low = float(main_mesial.min())
    mesial_high = float(main_mesial.max())
    incisal_low = float(main_incisal.min()) - incisal_margin_mm
    incisal_high = float(main_incisal.max()) + incisal_margin_mm
    incisal_window = (incisal_coord >= incisal_low) & (incisal_coord <= incisal_high)
    mesial_side = (mesial_coord > mesial_high) & (mesial_coord <= mesial_high + neighbor_reach_mm)
    distal_side = (mesial_coord < mesial_low) & (mesial_coord >= mesial_low - neighbor_reach_mm)
    neighbor_mask = (mesial_side | distal_side) & incisal_window & ~main_mask
    neighbor_points = int(neighbor_mask.sum())
    if neighbor_points < min_neighbor_points:
        return {}

    unprepared_neighbor = distances[neighbor_mask & ~prepared]
    if unprepared_neighbor.size >= min_component_points:
        baseline = float(np.median(unprepared_neighbor))
    else:
        baseline = float(np.median(distances[~prepared])) if (~prepared).any() else 0.0

    candidate_mask = neighbor_mask & prepared
    candidate_idx = np.flatnonzero(candidate_mask)
    lesions: list[dict[str, Any]] = []
    if candidate_idx.size >= min_component_points:
        candidate_remap = np.full(len(vertices), -1, dtype=np.int64)
        candidate_remap[candidate_idx] = np.arange(candidate_idx.size)
        cand_a = candidate_remap[edges[:, 0]]
        cand_b = candidate_remap[edges[:, 1]]
        cand_keep = (cand_a >= 0) & (cand_b >= 0)
        cand_graph = coo_matrix(
            (np.ones(int(cand_keep.sum())), (cand_a[cand_keep], cand_b[cand_keep])),
            shape=(candidate_idx.size, candidate_idx.size),
        ).tocsr()
        _, candidate_labels = connected_components(cand_graph, directed=False)
        face_candidate = candidate_mask[faces].all(axis=1)
        candidate_faces = faces[face_candidate]
        if len(candidate_faces):
            v1 = vertices[candidate_faces[:, 0]]
            v2 = vertices[candidate_faces[:, 1]]
            v3 = vertices[candidate_faces[:, 2]]
            face_areas = 0.5 * np.linalg.norm(np.cross(v2 - v1, v3 - v1), axis=1)
            face_labels = candidate_labels[candidate_remap[candidate_faces[:, 0]]]
            component_count = int(candidate_labels.max()) + 1
            areas = np.bincount(face_labels, weights=face_areas, minlength=component_count)
        else:
            component_count = int(candidate_labels.max()) + 1
            areas = np.zeros(component_count, dtype=np.float64)
        for component in range(component_count):
            points = candidate_idx[candidate_labels == component]
            if points.size < min_component_points:
                continue
            area = float(areas[component])
            if area < min_area_mm2:
                continue
            centroid = vertices[points].mean(axis=0)
            offset = centroid - tooth_center
            distance_to_tooth = float(np.linalg.norm(offset))
            if distance_to_tooth <= 0:
                continue
            along_mesial = float(offset @ axes.mesial)
            if abs(along_mesial) / distance_to_tooth < side_cos_min:
                continue
            depth = distances[points]
            depth_median = float(np.median(depth))
            depth_p90 = float(np.quantile(depth, 0.9))
            depth_max = float(depth.max())
            excess_p90 = depth_p90 - baseline
            excess_max = depth_max - baseline
            if area < scratch_max_area_mm2 and excess_p90 < scratch_max_excess_mm:
                severity, lesion_type = 1, "scratch"
            elif area < groove_max_area_mm2 and excess_p90 < groove_max_excess_mm:
                severity, lesion_type = 2, "groove"
            else:
                severity, lesion_type = 3, "defect"
            side = "mesial" if along_mesial > 0 else "distal"
            side_label = "Răng kế cận phía gần" if side == "mesial" else "Răng kế cận phía xa"
            lesions.append(
                {
                    "type": lesion_type,
                    "severity": severity,
                    "side": side,
                    "area_mm2": round(area, 2),
                    "depth_median_mm": round(depth_median, 2),
                    "depth_p90_mm": round(depth_p90, 2),
                    "depth_max_mm": round(depth_max, 2),
                    "excess_p90_mm": round(excess_p90, 2),
                    "excess_max_mm": round(excess_max, 2),
                    "details": (
                        f"{side_label}: diện tích {area:.1f} mm², sâu p90 {excess_p90:.2f} mm "
                        f"(tối đa {excess_max:.2f} mm) so với nền {baseline:.2f} mm"
                    ),
                }
            )
    lesions.sort(key=lambda item: (-item["severity"], -item["area_mm2"]))
    lesions = lesions[:max_lesions]
    return {
        "status": "lesion" if lesions else "clear",
        "lesions": lesions,
        "baseline_mm": round(baseline, 3),
        "neighbor_points": neighbor_points,
        "lesion_total_area_mm2": round(sum(item["area_mm2"] for item in lesions), 2),
        "measured_sides": {
            "mesial": int((mesial_side & incisal_window).sum()),
            "distal": int((distal_side & incisal_window).sum()),
        },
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
