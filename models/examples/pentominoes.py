"""Cover a 5 x 12 rectangle with the twelve pentominoes (pentominoes_sat.py).

Exact cover model: one binary per piece, orientation and position. The rectangle has many coverings; the result says
whether the one found here uses every piece once and covers every cell.
"""

import gamspy as gp

HEIGHT, WIDTH = 5, 12
PIECES = {
    "F": [".##", "##.", ".#."],
    "I": ["#####"],
    "L": ["####", "#..."],
    "N": ["###.", "..##"],
    "P": ["###", "##."],
    "T": ["###", ".#.", ".#."],
    "U": ["#.#", "###"],
    "V": ["#..", "#..", "###"],
    "W": ["#..", "##.", ".##"],
    "X": [".#.", "###", ".#."],
    "Y": ["####", ".#.."],
    "Z": ["##.", ".#.", ".##"],
}


def orientations(rows):
    """All distinct rotations and reflections, as sets of (row, column)."""
    cells = [(r, c) for r, row in enumerate(rows) for c, mark in enumerate(row) if mark == "#"]
    shapes = set()
    for flip in (1, -1):
        for turn in range(4):
            turned = [(r, flip * c) for r, c in cells]
            for _ in range(turn):
                turned = [(c, -r) for r, c in turned]
            top, left = min(r for r, _ in turned), min(c for _, c in turned)
            shapes.add(frozenset((r - top, c - left) for r, c in turned))
    return shapes


def solve():
    placements = [
        (name, [(r + dr, c + dc) for r, c in sorted(shape)])
        for name, rows in PIECES.items()
        for shape in sorted(orientations(rows), key=sorted)
        for dr in range(HEIGHT - max(r for r, _ in shape))
        for dc in range(WIDTH - max(c for _, c in shape))
    ]
    m = gp.Container()
    p = gp.Set(m, "p", records=range(len(placements)), description="placements")
    n = gp.Set(m, "n", records=list(PIECES), description="pieces")
    r = gp.Set(m, "r", records=range(HEIGHT), description="rows")
    c = gp.Set(m, "c", records=range(WIDTH), description="columns")
    piece = gp.Set(m, "piece", domain=[p, n], records=[(k, name) for k, (name, _) in enumerate(placements)])
    covers = gp.Set(
        m, "covers", domain=[p, r, c], records=[(k, *cell) for k, (_, cells) in enumerate(placements) for cell in cells]
    )
    x = gp.Variable(m, "x", type="binary", domain=p)
    each_piece = gp.Equation(m, "each_piece", domain=n)
    each_piece[n] = gp.Sum(piece[p, n], x[p]) == 1
    each_cell = gp.Equation(m, "each_cell", domain=[r, c])
    each_cell[r, c] = gp.Sum(covers[p, r, c], x[p]) == 1
    model = gp.Model(m, "cover", equations=[each_piece, each_cell], problem="MIP", sense="feasibility")
    model.solve(solver="cplex", options=gp.Options(threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    chosen = [placements[k] for k, level in enumerate(x.toDense()) if level > 0.5]
    return {
        "n_pieces": len({name for name, _ in chosen}),
        "n_cells": len({cell for _, cells in chosen for cell in cells}),
    }


if __name__ == "__main__":
    print(solve())
