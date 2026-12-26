"""Enumerate all solutions of a feasibility model with the CPLEX solution pool."""

import tempfile
from pathlib import Path

import gamspy as gp

INFEASIBLE = (
    gp.ModelStatus.InfeasibleGlobal,
    gp.ModelStatus.IntegerInfeasible,
    gp.ModelStatus.InfeasibleNoSolution,
)


def enumerate_solutions(model, *symbols, threads=1, presolve=True, limit=1_000_000):
    """Return the distinct solutions, one tuple per solution with one dict {labels: level} of the nonzeros per symbol.

    The integrality tolerance is zero, because rows with large place values would hide a small violation.
    """
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "pool.gdx"
        model.solve(
            solver="cplex",
            options=gp.Options(threads=threads, time_limit=600),
            solver_options={
                "epint": 0,
                "preind": int(presolve),
                "eprhs": 1e-9,
                "solnpoolmerge": str(file),
                "solnpoolpop": 2,
                "solnpoolintensity": 4,
                "solnpoolcapacity": limit,
                "populatelim": limit,
            },
        )
        if model.status in INFEASIBLE:
            return []
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        assert model.solve_status == gp.SolveStatus.NormalCompletion, model.solve_status
        pool = gp.Container(load_from=str(file))
    names = [str(name) for name in pool["index"].records.iloc[:, 0]]
    columns = []
    for symbol in symbols:
        levels = {name: {} for name in names}
        records = pool[symbol.name].records
        for name, *labels, level in records.itertuples(index=False) if records is not None else ():
            if abs(level) > 1e-6:
                levels[str(name)][tuple(str(k) for k in labels)] = round(level, 6)
        columns.append([levels[name] for name in names])
    distinct = {repr(solution): solution for solution in zip(*columns)}
    return [distinct[key] for key in sorted(distinct)]


def chosen(levels):
    """Turn the nonzero binaries {(i, v): 1} of an assignment into {i: v} with v as a number."""
    return {i: int(v) for i, v in levels}
