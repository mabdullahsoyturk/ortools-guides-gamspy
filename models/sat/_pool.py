"""Enumerate all solutions of a model with the CPLEX solution pool."""

import tempfile
from pathlib import Path

import gamspy as gp


def enumerate_solutions(model, *symbols, limit=1_000_000):
    """Return the distinct solutions as a list of tuples with one entry per symbol.

    The entry is the level of a scalar variable, or a dict of the nonzero levels of an indexed one.
    """
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "pool.gdx"
        model.solve(
            solver="cplex",
            options=gp.Options(threads=1),
            solver_options={
                "solnpoolmerge": str(file),
                "solnpoolpop": 2,
                "solnpoolintensity": 4,
                "solnpoolcapacity": limit,
                "populatelim": limit,
            },
        )
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        pool = gp.Container(load_from=str(file))
    names = [str(name) for name in pool["index"].records.iloc[:, 0]]
    columns = []
    for symbol in symbols:
        levels = {name: {} for name in names}
        records = pool[symbol.name].records
        for row in records.itertuples(index=False) if records is not None else ():
            if abs(row[-1]) > 1e-6:
                levels[str(row[0])][tuple(str(k) for k in row[1:-1])] = round(row[-1], 6)
        if symbol.dimension == 0:
            columns.append([levels[name].get((), 0.0) for name in names])
        else:
            columns.append([{k[0] if len(k) == 1 else k: v for k, v in levels[name].items()} for name in names])
    distinct = {repr(solution): solution for solution in zip(*columns)}
    return [distinct[key] for key in sorted(distinct)]
