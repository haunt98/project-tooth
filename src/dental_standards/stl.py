from __future__ import annotations

import struct
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

_STL_DTYPE = np.dtype(
    [
        ("normal", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("v3", "<f4", (3,)),
        ("attribute", "<u2"),
    ]
)


@dataclass
class Mesh:
    triangles: np.ndarray

    @cached_property
    def vertices(self) -> np.ndarray:
        return self.triangles.reshape(-1, 3)

    @cached_property
    def centroids(self) -> np.ndarray:
        return self.triangles.mean(axis=1)

    @cached_property
    def normals(self) -> np.ndarray:
        v1 = self.triangles[:, 0]
        v2 = self.triangles[:, 1]
        v3 = self.triangles[:, 2]
        crossed = np.cross(v2 - v1, v3 - v1)
        lengths = np.linalg.norm(crossed, axis=1, keepdims=True)
        return np.divide(crossed, lengths, out=np.zeros_like(crossed), where=lengths > 0)


@dataclass
class IndexedMesh:
    vertices: np.ndarray
    faces: np.ndarray

    @cached_property
    def face_normals(self) -> np.ndarray:
        v1 = self.vertices[self.faces[:, 0]]
        v2 = self.vertices[self.faces[:, 1]]
        v3 = self.vertices[self.faces[:, 2]]
        crossed = np.cross(v2 - v1, v3 - v1)
        lengths = np.linalg.norm(crossed, axis=1, keepdims=True)
        return np.divide(crossed, lengths, out=np.zeros_like(crossed), where=lengths > 0)

    @cached_property
    def vertex_normals(self) -> np.ndarray:
        normals = self.face_normals
        corners = self.faces.ravel()
        accumulated = np.column_stack(
            [
                np.bincount(
                    corners,
                    weights=np.repeat(normals[:, axis], 3),
                    minlength=len(self.vertices),
                )
                for axis in range(3)
            ]
        )
        lengths = np.linalg.norm(accumulated, axis=1, keepdims=True)
        return np.divide(accumulated, lengths, out=np.zeros_like(accumulated), where=lengths > 0)

    def submesh(self, face_mask: np.ndarray) -> IndexedMesh:
        faces = self.faces[face_mask]
        vertices = np.unique(faces)
        remap = np.full(len(self.vertices), -1, dtype=np.int64)
        remap[vertices] = np.arange(len(vertices), dtype=np.int64)
        return IndexedMesh(vertices=self.vertices[vertices], faces=remap[faces])


def load_binary_stl(path: str | Path) -> Mesh:
    data = Path(path).read_bytes()
    if len(data) < 84:
        raise ValueError(f"{path}: file is too small to be a binary STL")
    count = struct.unpack_from("<I", data, 80)[0]
    expected = 84 + 50 * count
    if len(data) != expected:
        raise ValueError(
            f"{path}: expected {expected} bytes for {count} triangles, got {len(data)}"
        )
    raw = np.frombuffer(data, dtype=_STL_DTYPE, count=count, offset=84)
    triangles = np.stack((raw["v1"], raw["v2"], raw["v3"]), axis=1).astype(np.float64)
    return Mesh(triangles=triangles)


def transform_mesh(mesh: Mesh, rotation: np.ndarray, translation: np.ndarray) -> Mesh:
    return Mesh(triangles=mesh.triangles @ rotation + translation)


def weld_mesh(mesh: Mesh) -> IndexedMesh:
    vertices, inverse = np.unique(mesh.vertices, axis=0, return_inverse=True)
    return IndexedMesh(
        vertices=vertices,
        faces=np.asarray(inverse).reshape(len(mesh.triangles), 3),
    )


def sample_indices(length: int, max_points: int) -> np.ndarray:
    if length <= max_points:
        return np.arange(length)
    return np.linspace(0, length - 1, max_points, dtype=np.int64)
