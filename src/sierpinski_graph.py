"""Finite Sierpiński-gasket graph and unweighted Laplacian diagnostics.

The recursive three-copy convention follows the canonical construction used
in the RFT-SIRM/RFT-QPU-Sierpinski physical-prototype graph module. The output
here is a graph-theoretic diagnostic, not a battery-material model.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

import numpy as np

Point: TypeAlias = tuple[float, float]
Edge: TypeAlias = tuple[int, int]
Face: TypeAlias = tuple[int, int, int]


@dataclass(frozen=True)
class SGGraph:
    level: int
    vertices: tuple[Point, ...]
    edges: tuple[Edge, ...]
    faces: tuple[Face, ...]

    @property
    def n_vertices(self) -> int:
        return len(self.vertices)

    @property
    def n_edges(self) -> int:
        return len(self.edges)

    @property
    def n_faces(self) -> int:
        return len(self.faces)

    @property
    def degrees(self) -> tuple[int, ...]:
        degree = [0] * self.n_vertices
        for a, b in self.edges:
            degree[a] += 1
            degree[b] += 1
        return tuple(degree)

    @property
    def flux_edges(self) -> tuple[Edge, ...]:
        """First-to-second face-edge convention, sorted for stable export."""
        return tuple(tuple(sorted((face[0], face[1]))) for face in self.faces)


def expected_counts(level: int) -> tuple[int, int, int]:
    if level < 0:
        raise ValueError("level must be nonnegative")
    return (
        (3 ** (level + 1) + 3) // 2,
        3 ** (level + 1),
        0 if level == 0 else 3**level,
    )


def build_sg_graph(level: int) -> SGGraph:
    """Build the finite SG(level) graph with deterministic vertex ordering."""
    if level < 0:
        raise ValueError("level must be nonnegative")

    vertices: list[Point] = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
    edges: list[Edge] = [(0, 1), (1, 2), (0, 2)]
    faces: list[Face] | None = None

    for _ in range(level):
        offsets = ((0.0, 0.0), (0.5, 0.0), (0.0, 0.5))
        next_vertices: list[Point] = []
        index: dict[Point, int] = {}
        next_edges: set[Edge] = set()
        maps: list[dict[int, int]] = []

        for ox, oy in offsets:
            local: dict[int, int] = {}
            for old_index, (x, y) in enumerate(vertices):
                point = (round(0.5 * x + ox, 10), round(0.5 * y + oy, 10))
                if point not in index:
                    index[point] = len(next_vertices)
                    next_vertices.append(point)
                local[old_index] = index[point]
            maps.append(local)

        next_faces: list[Face] = []
        for local in maps:
            for a, b in edges:
                next_edges.add(tuple(sorted((local[a], local[b]))))
            if faces is None:
                next_faces.append((local[0], local[1], local[2]))
            else:
                next_faces.extend(tuple(local[v] for v in face) for face in faces)

        vertices = next_vertices
        edges = sorted(next_edges)
        faces = next_faces

    graph = SGGraph(
        level=level,
        vertices=tuple(vertices),
        edges=tuple(tuple(sorted(edge)) for edge in edges),
        faces=tuple(faces or ()),
    )
    expected = expected_counts(level)
    actual = (graph.n_vertices, graph.n_edges, graph.n_faces)
    if actual != expected:
        raise ArithmeticError(f"SG count mismatch: level={level}, got={actual}, expected={expected}")
    if len(set(graph.flux_edges)) != graph.n_faces:
        raise ArithmeticError("face-to-designated-edge map is not injective")
    if not set(graph.flux_edges).issubset(set(graph.edges)):
        raise ArithmeticError("designated face edge is absent from graph")
    return graph


def combinatorial_laplacian(graph: SGGraph) -> np.ndarray:
    """Return L = D - A for an unweighted, undirected finite graph."""
    n = graph.n_vertices
    adjacency = np.zeros((n, n), dtype=np.float64)
    for a, b in graph.edges:
        adjacency[a, b] = 1.0
        adjacency[b, a] = 1.0
    return np.diag(adjacency.sum(axis=1)) - adjacency


def spectral_diagnostics(level: int) -> dict[str, float | int]:
    """Return graph counts and first nonzero unweighted-Laplacian eigenvalue."""
    graph = build_sg_graph(level)
    eigenvalues = np.linalg.eigvalsh(combinatorial_laplacian(graph))
    # Connected finite graphs have one zero eigenvalue; tolerate round-off.
    zero_count = int(np.count_nonzero(np.abs(eigenvalues) < 1e-9))
    if zero_count != 1:
        raise ArithmeticError(f"expected connected graph, found {zero_count} zero modes")
    degrees = np.asarray(graph.degrees, dtype=np.int64)
    return {
        "level": level,
        "vertices": graph.n_vertices,
        "edges": graph.n_edges,
        "faces": graph.n_faces,
        "degree_min": int(degrees.min()),
        "degree_max": int(degrees.max()),
        "degree_mean": float(degrees.mean()),
        # LAPACK backends may differ in the last few ULPs. Canonicalize the
        # reported spectrum to 12 significant digits so checked-in CSV output
        # remains stable across supported CI platforms.
        "lambda_2": float(f"{eigenvalues[1]:.12g}"),
        "lambda_max": float(f"{eigenvalues[-1]:.12g}"),
    }
