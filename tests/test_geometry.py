from __future__ import annotations

import struct

import numpy as np

from dental_standards.geometry import (
    Surface,
    auto_roi,
    build_axes,
    classify_surfaces,
    finish_line_summary,
    icp,
    kabsch,
    taper_summary,
)
from dental_standards.stl import load_binary_stl


def make_binary_stl(path, triangles):
    path.write_bytes(
        b"CEREC/inLab generated STL file".ljust(80, b"\0")
        + struct.pack("<I", len(triangles))
        + b"".join(
            struct.pack(
                "<12fH",
                0.0,
                0.0,
                1.0,
                *triangle[0],
                *triangle[1],
                *triangle[2],
                0,
            )
            for triangle in triangles
        )
    )


def test_load_binary_stl(tmp_path):
    triangles = np.array(
        [
            [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
            [[0.0, 0.0, 1.0], [1.0, 0.0, 1.0], [0.0, 1.0, 1.0]],
        ]
    )
    path = tmp_path / "mesh.stl"
    make_binary_stl(path, triangles)
    mesh = load_binary_stl(path)
    np.testing.assert_allclose(mesh.triangles, triangles)
    np.testing.assert_allclose(mesh.normals[0], [0.0, 0.0, 1.0])


def test_kabsch_recovers_rotation_and_translation():
    source = np.array(
        [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 1.0, 1.0]]
    )
    angle = 0.3
    rotation = np.array(
        [
            [np.cos(angle), -np.sin(angle), 0.0],
            [np.sin(angle), np.cos(angle), 0.0],
            [0.0, 0.0, 1.0],
        ]
    )
    translation = np.array([2.0, -1.0, 0.5])
    target = source @ rotation + translation
    found_rotation, found_translation = kabsch(source, target)
    np.testing.assert_allclose(found_rotation, rotation, atol=1e-10)
    np.testing.assert_allclose(found_translation, translation, atol=1e-10)


def test_icp_aligns_translated_cloud():
    rng = np.random.default_rng(7)
    source = rng.normal(size=(300, 3))
    translation = np.array([1.5, -0.8, 0.4])
    target = source + translation
    rotation, found_translation, info = icp(
        source=source,
        target=target,
        sample_size=300,
        target_sample_size=300,
        max_iterations=20,
    )
    np.testing.assert_allclose(rotation, np.eye(3), atol=1e-6)
    np.testing.assert_allclose(found_translation, translation, atol=1e-6)
    assert info["iterations"] > 0


def test_surface_labels_and_taper():
    axes = build_axes(np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0]))
    center = np.zeros(3)
    points = np.array(
        [
            [0.0, 2.0, 0.0],
            [0.0, 2.0, 3.0],
            [0.0, -2.0, 0.0],
            [0.0, -2.0, 3.0],
            [2.0, 0.0, 0.0],
            [2.0, 0.0, 3.0],
            [-2.0, 0.0, 0.0],
            [-2.0, 0.0, 3.0],
        ],
        dtype=np.float64,
    )
    normals = np.zeros_like(points)
    normals[:, 1] = 1.0
    normals[2:4, 1] = -1.0
    normals[4:6, 0] = 1.0
    normals[6:8, 0] = -1.0
    labels = classify_surfaces(points, normals, center, axes)
    expected = [
        Surface.LABIAL,
        Surface.LABIAL,
        Surface.LINGUAL,
        Surface.LINGUAL,
        Surface.MESIAL,
        Surface.MESIAL,
        Surface.DISTAL,
        Surface.DISTAL,
    ]
    assert list(labels) == expected
    summary = taper_summary(points, labels, center, axes, min_points=1)
    assert abs(summary["labial_taper_deg"]) < 1e-6
    assert abs(summary["labial_lingual_convergence_deg"]) < 1e-6


def test_auto_roi_selects_prepared_region():
    rng = np.random.default_rng(11)
    intact = rng.normal(size=(500, 3))
    prepared = rng.normal(loc=np.array([4.0, 0.0, 0.0]), scale=0.3, size=(40, 3))
    points = np.vstack((intact, prepared))
    distances = np.zeros(len(points))
    distances[-40:] = 1.2
    center, mask, cluster_size = auto_roi(
        points=points,
        distances=distances,
        min_distance_mm=0.6,
        cluster_radius_mm=2.0,
    )
    assert cluster_size == 40
    assert np.linalg.norm(center - np.array([4.0, 0.0, 0.0])) < 0.5
    assert mask[-1] in mask


def test_finish_line_summary_returns_proxy_metrics():
    axes = build_axes(np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0]))
    angles = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    points = np.column_stack((2.0 * np.cos(angles), 2.0 * np.sin(angles), np.zeros(72)))
    normals = np.column_stack((np.cos(angles), np.sin(angles), np.zeros(72)))
    distances = np.zeros(72)
    distances[::2] = 1.0
    summary = finish_line_summary(
        points=points,
        normals=normals,
        distances=distances,
        center=np.zeros(3),
        axes=axes,
        threshold_mm=0.5,
    )
    assert summary["continuity"] == 1.0
    assert summary["boundary_points"] > 0
