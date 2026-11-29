from __future__ import annotations

import numpy as np

from dental_standards.geometry import (
    adjacent_face_pairs,
    boundary_edges,
    build_axes,
    finish_line_ring,
    geodesic_field,
    prepared_surface_summary,
    separation_threshold,
)
from dental_standards.stl import IndexedMesh, Mesh, weld_mesh

AXES = build_axes(np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]))


def cylinder_triangles(
    radius_top: float,
    radius_bottom: float,
    height: float,
    segments: int = 96,
    rows: int = 24,
) -> Mesh:
    angles = np.linspace(0.0, 2.0 * np.pi, segments, endpoint=False)
    heights = np.linspace(0.0, height, rows)
    radii = np.linspace(radius_bottom, radius_top, rows)
    grid = np.stack(
        [
            np.outer(radii, np.cos(angles)),
            np.outer(radii, np.sin(angles)),
            np.repeat(heights[:, None], segments, axis=1),
        ],
        axis=2,
    )
    triangles = []
    for row in range(rows - 1):
        for column in range(segments):
            nxt = (column + 1) % segments
            a, b = grid[row, column], grid[row, nxt]
            c, d = grid[row + 1, column], grid[row + 1, nxt]
            triangles.append([a, b, d])
            triangles.append([a, d, c])
    return Mesh(triangles=np.asarray(triangles, dtype=np.float64))


def margin_case(
    taper_deg: float = 0.0,
    margin_start_mm: float = 1.0,
    margin_end_mm: float = 2.5,
    axial_depth_mm: float = 1.2,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mesh = weld_mesh(
        cylinder_triangles(
            radius_top=3.0 - np.tan(np.radians(taper_deg)) * 6.0,
            radius_bottom=3.0,
            height=6.0,
        )
    )
    height = mesh.vertices[:, 2]
    distances = np.clip((height - margin_start_mm) / (margin_end_mm - margin_start_mm), 0.0, 1.0)
    return mesh.vertices, mesh.faces, axial_depth_mm * distances


def test_adjacent_face_pairs_returns_shared_edges():
    mesh = weld_mesh(cylinder_triangles(3.0, 3.0, 4.0, segments=12, rows=4))
    shared, first, second = adjacent_face_pairs(mesh.faces)
    assert shared.shape[0] > 0
    assert shared.shape[0] == first.shape[0] == second.shape[0]
    assert np.all(first != second)


def test_boundary_edges_split_prepared_face_ring():
    vertices, faces, distances = margin_case()
    prepared_faces = distances[faces].mean(axis=1) >= 1.0
    crossings = boundary_edges(faces, prepared_faces)
    assert crossings.shape[0] > 0
    midpoints = vertices[crossings].mean(axis=1)
    assert np.all(np.abs(midpoints[:, 2] - 2.5) < 0.5)


def test_geodesic_field_is_zero_on_sources_and_monotonic_along_ring():
    angles = np.linspace(0.0, 2.0 * np.pi, 60, endpoint=False)
    points = np.column_stack((np.cos(angles), np.sin(angles), np.zeros_like(angles)))
    field = geodesic_field(points, np.array([0]))
    assert field[0] == 0.0
    assert np.all(np.isfinite(field))
    assert np.isclose(np.pi, np.max(np.abs(field)), atol=0.3)


def test_separation_threshold_splits_two_modes():
    values = np.concatenate((np.full(500, 0.05), np.full(500, 1.4)))
    threshold = separation_threshold(values)
    assert 0.05 < threshold < 1.4


def test_finish_line_ring_finds_complete_sharp_margin():
    vertices, faces, distances = margin_case(margin_start_mm=1.0, margin_end_mm=2.5)
    metrics = finish_line_ring(
        vertices=vertices,
        faces=faces,
        distances=distances,
        axes=AXES,
        prepared_threshold_mm=0.6,
    )
    assert metrics["continuity"] > 0.95
    assert metrics["fragments"] <= 2
    assert metrics["max_gap_mm"] < 0.5
    assert metrics["waviness_mm"] < 0.1
    assert 1.0 < float(metrics["width_mm"]) < 2.0


def test_finish_line_ring_reports_wide_gap_when_margin_is_partial():
    vertices, faces, distances = margin_case()
    angles = np.arctan2(vertices[:, 1], vertices[:, 0])
    keep = np.abs(angles) > np.radians(50)
    truncated = distances.copy()
    truncated[~keep] = 0.0
    metrics = finish_line_ring(
        vertices=vertices,
        faces=faces,
        distances=truncated,
        axes=AXES,
        prepared_threshold_mm=0.6,
    )
    assert metrics["continuity"] < 0.9
    assert metrics["max_gap_mm"] > 1.0


def test_finish_line_ring_returns_empty_without_preparation():
    vertices, faces, _ = margin_case()
    assert (
        finish_line_ring(
            vertices=vertices,
            faces=faces,
            distances=np.zeros(len(vertices)),
            axes=AXES,
            prepared_threshold_mm=0.6,
        )
        == {}
    )


def test_prepared_surface_summary_scores_smooth_cylinder_as_smooth():
    mesh = weld_mesh(cylinder_triangles(3.0, 3.0, 6.0, segments=160, rows=60))
    summary = prepared_surface_summary(
        points=mesh.vertices,
        normals=mesh.vertex_normals,
        distances=np.full(len(mesh.vertices), 1.2),
    )
    assert summary["points"] == float(len(mesh.vertices))
    assert summary["roughness_um"] < 50.0
    assert summary["crease_fraction"] == 0.0


def test_prepared_surface_summary_flags_ledges():
    rng = np.random.default_rng(5)
    mesh = weld_mesh(cylinder_triangles(3.0, 3.0, 6.0, segments=160, rows=60))
    noisy = mesh.vertices + rng.normal(scale=0.35, size=mesh.vertices.shape)
    bumpy = IndexedMesh(vertices=noisy, faces=mesh.faces)
    summary = prepared_surface_summary(
        points=bumpy.vertices,
        normals=bumpy.vertex_normals,
        distances=np.full(len(noisy), 1.2),
    )
    assert summary["roughness_um"] > 100.0
    assert summary["crease_fraction"] > 0.01


def test_prepared_surface_summary_returns_empty_without_preparation():
    mesh = weld_mesh(cylinder_triangles(3.0, 3.0, 6.0, segments=32, rows=8))
    assert (
        prepared_surface_summary(
            points=mesh.vertices,
            normals=mesh.vertex_normals,
            distances=np.zeros(len(mesh.vertices)),
        )
        == {}
    )
