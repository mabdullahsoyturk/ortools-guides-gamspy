"""Collect all solutions of a puzzle as plain Python lists (uses the solution pool helper of models/sat)."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "sat"))

from _pool import enumerate_solutions  # noqa: E402


def index(label):
    """Zero-based position of a label such as r1 or c12."""
    return int(label.lstrip("abcdefghijklmnopqrstuvwxyz")) - 1


def vectors(model, chosen, length):
    """Sorted solutions of a binary variable chosen[position, value]; unchosen positions are 0."""
    out = []
    for (levels,) in enumerate_solutions(model, chosen):
        vector = [0] * length
        for position, value in levels:
            vector[index(position)] = int(value)
        out.append(vector)
    return sorted(out)


def grids(model, chosen, rows, columns):
    """Sorted solutions of a binary variable chosen[row, column, value]; cells without a value are 0."""
    out = []
    for (levels,) in enumerate_solutions(model, chosen):
        grid = [[0] * columns for _ in range(rows)]
        for r, c, value in levels:
            grid[index(r)][index(c)] = int(value)
        out.append(grid)
    return sorted(out)


def pictures(model, filled, rows, columns):
    """Sorted solutions of a binary variable filled[row, column]."""
    out = []
    for (levels,) in enumerate_solutions(model, filled):
        cells = {(index(r), index(c)) for r, c in levels}
        out.append([[int((i, j) in cells) for j in range(columns)] for i in range(rows)])
    return sorted(out)
