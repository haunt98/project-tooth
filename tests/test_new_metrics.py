from __future__ import annotations

import numpy as np

from dental_standards.geometry import (
    Surface,
    adjacent_tissue_summary,
    build_axes,
    plane_summary,
    radial_taper_summary,
    vertex_normals,
    wall_half_reduction_summary,
)
from dental_standards.stl import Mesh, weld_mesh

AXES = build_axes(np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]))


def cone_points(taper_deg: float, height: float = 6.0, angles_count: int = 24, rows: int = 20):
    angles = -np.pi + (np.arange(angles_count) + 0.5) * 2.0 * np.pi / angles_count
    heights = np.linspace(0.0, height, rows)
    radii = 3.0 - np.tan(np.radians(taper_deg)) * heights
    points = np.stack(
        [
            np.outer(np.cos(angles), radii),
            np.outer(np.sin(angles), radii),
            np.tile(heights, (angles_count, 1)),
        ],
        axis=2,
    ).reshape(-1, 3)
    return points


def test_vertex_normals_are_unit_length_and_point_outward():
    angles = np.linspace(0.0, 2.0 * np.pi, 8, endpoint=False)
    lower = np.column_stack((np.cos(angles), np.sin(angles), np.zeros_like(angles)))
    upper = np.column_stack((np.cos(angles), np.sin(angles), np.ones_like(angles)))
    triangles = []
    for index in range(8):
        nxt = (index + 1) % 8
        triangles.append([lower[index], lower[nxt], upper[index]])
        triangles.append([lower[index], upper[index], upper[nxt]])
    mesh = weld_mesh(Mesh(triangles=np.asarray(triangles)))
    normals = vertex_normals(mesh.vertices, mesh.faces)
    lengths = np.linalg.norm(normals, axis=1)
    assert np.allclose(lengths, 1.0, atol=1e-9)
    radial = np.abs(np.einsum("ij,ij->i", normals, mesh.vertices))
    assert np.all(radial > 0.9)


def test_radial_taper_summary_recovers_cone_angle():
    points = cone_points(10.0)
    labels = np.full(len(points), Surface.LABIAL.value, dtype=object)
    summary = radial_taper_summary(
        points,
        labels,
        origin=np.zeros(3),
        axes=AXES,
        sectors=24,
        min_points_per_sector=20,
        min_span_mm=1.5,
    )
    assert summary["labial_taper_sectors"] == 24
    assert abs(summary["labial_taper_deg"] - 10.0) < 0.2
    assert summary["labial_taper_residual_mm"] < 1e-6
    assert summary["labial_taper_spread_deg"] < 1e-6


def test_radial_taper_summary_reports_negative_for_diverging_wall():
    points = cone_points(-5.0)
    labels = np.full(len(points), Surface.LINGUAL.value, dtype=object)
    summary = radial_taper_summary(
        points,
        labels,
        origin=np.zeros(3),
        axes=AXES,
        sectors=24,
        min_points_per_sector=20,
        min_span_mm=1.5,
    )
    assert abs(summary["lingual_taper_deg"] + 5.0) < 0.2


def test_plane_summary_finds_tilted_halves_and_bevel():
    ys = np.linspace(-1.0, 1.0, 10)
    lower_z = np.linspace(-3.0, -0.5, 10)
    upper_z = np.linspace(0.5, 3.0, 10)
    lower = np.stack(
        [np.zeros(100), np.tile(ys, 10), np.repeat(lower_z, 10)],
        axis=1,
    )
    upper = np.stack(
        [0.5 * np.repeat(upper_z, 10), np.tile(ys, 10), np.repeat(upper_z, 10)],
        axis=1,
    )
    points = np.vstack((lower, upper))
    labels = np.array([Surface.LABIAL.value] * len(points), dtype=object)

    summary = plane_summary(points, labels, np.zeros(3), AXES, min_points=30)
    expected_angle = np.degrees(np.arctan(0.5))
    assert abs(summary["labial_plane_angle_deg"] - expected_angle) < 1.0
    assert "incisal_bevel_angle_deg" not in summary

    horizontal = np.column_stack(
        (
            np.tile(np.linspace(-1.0, 1.0, 10), 10),
            np.repeat(np.linspace(-1.0, 1.0, 10), 10),
            np.zeros(100),
        )
    )
    horizontal_labels = np.array([Surface.LINGUAL.value] * len(horizontal), dtype=object)
    flat = plane_summary(horizontal, horizontal_labels, np.zeros(3), AXES, min_points=30)
    assert flat["lingual_axis_angle_deg"] < 1.0


def test_plane_summary_measures_incisal_bevel_tilt():
    tilt = np.radians(30.0)
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, np.cos(tilt), -np.sin(tilt)])
    us = np.linspace(-1.5, 1.5, 10)
    vs = np.linspace(-1.5, 1.5, 10)
    points = np.array(
        [u * e1 + v * e2 for u in us for v in vs],
    )
    labels = np.array([Surface.INCISAL.value] * len(points), dtype=object)
    summary = plane_summary(points, labels, np.zeros(3), AXES, incisal_min_points=15)
    assert abs(summary["incisal_bevel_angle_deg"] - 30.0) < 1.0
    assert abs(summary["incisal_bevel_tilt_labial"] + np.sin(tilt)) < 0.05
    assert summary["incisal_bevel_residual_mm"] < 1e-6
    assert summary["incisal_bevel_points"] == float(len(points))


def test_wall_half_reduction_summary_splits_at_median_height():
    heights = np.linspace(-2.0, 2.0, 20)
    angles = np.linspace(0.0, 2.0 * np.pi, 10, endpoint=False)
    points = np.stack(
        [
            np.outer(np.cos(angles), np.ones_like(heights)).ravel(),
            np.outer(np.sin(angles), np.ones_like(heights)).ravel(),
            np.tile(heights, len(angles)),
        ],
        axis=1,
    )
    z = np.tile(heights, len(angles))
    distances = 1.0 + 0.4 * z
    labels = np.array([Surface.LABIAL.value] * len(points), dtype=object)
    summary = wall_half_reduction_summary(points, labels, distances, np.zeros(3), AXES)
    median_height = float(np.median(z))
    expected_lower = float(np.median(distances[z <= median_height]))
    expected_upper = float(np.median(distances[z > median_height]))
    assert abs(summary["labial_lower_mm"] - expected_lower) < 1e-9
    assert abs(summary["labial_upper_mm"] - expected_upper) < 1e-9
    assert summary["labial_lower_mm"] < 1.0 < summary["labial_upper_mm"]


def arch_grid(spacing: float = 0.25, x_limits: tuple[float, float] = (-12.0, 12.0)):
    xs = np.arange(x_limits[0], x_limits[1] + 1e-9, spacing)
    zs = np.arange(0.0, 8.0 + 1e-9, spacing)
    nx, nz = len(xs), len(zs)
    xx, zz = np.meshgrid(xs, zs, indexing="ij")
    points = np.column_stack((xx.ravel(), np.zeros(nx * nz), zz.ravel()))
    faces = []
    for i in range(nx - 1):
        for j in range(nz - 1):
            a = i * nz + j
            b = (i + 1) * nz + j
            c = i * nz + (j + 1)
            d = (i + 1) * nz + (j + 1)
            faces.append((a, b, c))
            faces.append((b, d, c))
    return points, np.asarray(faces, dtype=np.int64)


def adjacent_case():
    points, faces = arch_grid()
    center = np.array([0.0, 0.0, 4.0])
    distances = np.full(len(points), 0.08)
    main = np.abs(points[:, 0]) <= 5.0
    distances[main] = 1.5
    return points, faces, distances, center


def test_adjacent_tissue_summary_clean_neighbours_score_clear():
    points, faces, distances, center = adjacent_case()
    summary = adjacent_tissue_summary(points, faces, distances, center, AXES)
    assert summary["status"] == "clear"
    assert summary["lesions"] == []
    assert summary["neighbor_points"] > 200
    assert summary["lesion_total_area_mm2"] == 0.0
    assert summary["baseline_mm"] == 0.08


def test_adjacent_tissue_summary_detects_mesial_groove():
    points, faces, distances, center = adjacent_case()
    lesion = (
        (points[:, 0] >= -9.0)
        & (points[:, 0] <= -7.0)
        & (points[:, 2] >= 2.0)
        & (points[:, 2] <= 4.0)
    )
    distances[lesion] = 0.63
    summary = adjacent_tissue_summary(points, faces, distances, center, AXES)
    assert summary["status"] == "lesion"
    assert len(summary["lesions"]) == 1
    item = summary["lesions"][0]
    assert item["side"] == "mesial"
    assert item["type"] == "groove"
    assert item["severity"] == 2
    assert abs(item["area_mm2"] - 4.0) < 0.5
    assert abs(item["excess_p90_mm"] - 0.55) < 0.05


def test_adjacent_tissue_summary_classifies_scratch_and_defect():
    points, faces, distances, center = adjacent_case()
    scratch = (
        (points[:, 0] >= -8.0)
        & (points[:, 0] <= -7.0)
        & (points[:, 2] >= 2.0)
        & (points[:, 2] <= 3.0)
    )
    distances[scratch] = 0.38
    summary = adjacent_tissue_summary(points, faces, distances, center, AXES)
    assert summary["lesions"][0]["type"] == "scratch"
    assert summary["lesions"][0]["severity"] == 1

    points, faces, distances, center = adjacent_case()
    deep = (
        (points[:, 0] >= -9.0)
        & (points[:, 0] <= -7.0)
        & (points[:, 2] >= 2.0)
        & (points[:, 2] <= 4.0)
    )
    distances[deep] = 1.03
    summary = adjacent_tissue_summary(points, faces, distances, center, AXES)
    assert summary["lesions"][0]["type"] == "defect"
    assert summary["lesions"][0]["severity"] == 3


def test_adjacent_tissue_summary_returns_empty_without_neighbour_surface():
    points, faces = arch_grid(x_limits=(-5.0, 5.0))
    distances = np.full(len(points), 1.5)
    summary = adjacent_tissue_summary(points, faces, distances, np.array([0.0, 0.0, 4.0]), AXES)
    assert summary == {}
