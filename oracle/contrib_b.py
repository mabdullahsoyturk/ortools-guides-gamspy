"""Run the grid puzzles of examples/contrib and write their results to oracle/expected_contrib_b.json.

    python oracle/contrib_b.py <path to a google/or-tools checkout at tag v9.15>

The scripts need the interface of the installed OR-Tools 9.15; at the commit used for the rest of this repository they
need a newer one. Each script runs unchanged and its printed solutions are parsed. All of them enumerate every solution,
except word_square (first solutions only) and rogo2 (improving solutions up to the proven optimum). For slitherlink the
printing function is replaced by one that records the edges.

The scripts whose model exists elsewhere in the repository are checked too: nqueens, nqueens2, nqueens3 and the default
puzzle of hidato must give the reference values of those models, and the other hidato puzzles must have the same data
(the old solver needs minutes for them).
"""

import ast
import contextlib
import importlib.util
import io
import json
import os
import re
import runpy
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = Path(sys.argv[1]).resolve()
FOLDER = "examples/contrib"


def output(script):
    """Standard output of an upstream script that is run without arguments."""
    text = io.StringIO()
    old = sys.argv
    sys.argv = [script]
    try:
        with contextlib.redirect_stdout(text):
            runpy.run_path(f"{FOLDER}/{script}.py", run_name="__main__")
    finally:
        sys.argv = old
    return text.getvalue()


def load(script):
    spec = importlib.util.spec_from_file_location(script, f"{FOLDER}/{script}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reported(text):
    """The number of solutions that the script prints."""
    return int(re.findall(r"num_solutions: *(\d+)", text)[-1])


def lists(text, label):
    return sorted(json.loads(found) for found in re.findall(rf"^{label}: *(\[.*\])$", text, re.M))


def number_grids(text, rows, columns):
    """All runs of `rows` lines with `columns` integers each."""
    lines = [line.split() for line in text.splitlines()]
    good = [len(line) == columns and all(x.isdigit() for x in line) for line in lines]
    found, k = [], 0
    while k < len(lines):
        if all(good[k : k + rows]) and k + rows <= len(lines):
            found.append([[int(x) for x in line] for line in lines[k : k + rows]])
            k += rows
        else:
            k += 1
    return sorted(found)


def counted(text, key, solutions):
    assert reported(text) == len(solutions), (key, reported(text), len(solutions))
    return {"n_solutions": len(solutions), key: solutions}


def same(function, *scripts):
    """The scripts must print the same solutions."""
    results = [function(output(script)) for script in scripts]
    assert all(result == results[0] for result in results)
    return results[0]


def grids(script, rows, columns, key="grids"):
    text = output(script)
    return counted(text, key, number_grids(text, rows, columns))


def crossword2():
    text = output("crossword2")
    found = [
        [int(x) for x in re.findall(r"E\d\((\d+)\)", line)] for line in text.splitlines() if line.startswith("[E0")
    ]
    return counted(text, "word_numbers", sorted(found))


def discrete_tomography():
    text = output("discrete_tomography")
    rows = [[int(x == "#") for x in line.split()[1:]] for line in text.splitlines() if re.match(r"\d+ [.#]", line)]
    return counted(text, "pictures", sorted(rows[k : k + 11] for k in range(0, len(rows), 11)))


def fill_a_pix():
    text = output("fill_a_pix")
    lines = text.split("Solution:\n")[1].split("num_solutions")[0].splitlines()
    rows = [[int(x == "#") for x in line] for line in lines if len(line) == 10]
    return counted(text, "pictures", sorted(rows[k : k + 10] for k in range(0, len(rows), 10)))


def futoshiki():
    parts = output("futoshiki").split("Problem 2")
    return {f"puzzle_{k}": counted(part, "grids", number_grids(part, 5, 5)) for k, part in enumerate(parts, 1)}


def kakuro():
    text = output("kakuro")
    lines = [line for line in text.splitlines() if re.fullmatch(r"([1-9 ] ){7}", line)]
    rows = [[int(line[2 * k].replace(" ", "0")) for k in range(7)] for line in lines]
    return counted(text, "grids", sorted(rows[k : k + 7] for k in range(0, len(rows), 7)))


def minesweeper():
    text = output("minesweeper")
    return counted(text, "pictures", number_grids(text.split("num_solutions:", 1)[1], 8, 8))


def nonogram(text):
    lines = [line[3:13] for line in text.splitlines() if re.fullmatch(r"   [ #]{10}", line)]
    assert reported(text) == 1 and len(lines) == 12, lines
    return {"n_solutions": 1, "pictures": lines}


def seseman(text):
    found = number_grids(text, 3, 3)
    totals = [int(x) for x in re.findall(r"total_sum: (\d+)", text)]
    count = {str(k): n for k, n in sorted(Counter(totals).items())}
    result = counted(text, "grids", sorted([x for row in grid for x in row] for grid in found))
    return {"n_solutions": result["n_solutions"], "n_solutions_by_total": count, "grids": result["grids"]}


def slitherlink():
    module = load("slitherlink")
    loops = []

    def record(data, h_arcs, v_arcs):
        edges = [[i, j, i, j + 1] for i, row in enumerate(h_arcs) for j, x in enumerate(row) if x.Value()]
        edges += [[i, j, i + 1, j] for j, column in enumerate(v_arcs) for i, x in enumerate(column) if x.Value()]
        loops.append(sorted(edges))

    module.PrintSolution = record
    out = {}
    for name in ("small", "medium", "big"):
        loops.clear()
        module.SlitherLink(getattr(module, name))
        out[name] = {"n_solutions": len(loops), "loops": sorted(loops)}
    return out


def rogo2():
    values = [int(x) for x in re.findall(r"sum_points: (\d+)", output("rogo2"))]
    return {"objective": max(values), "n_steps": 12}


def traffic_lights():
    text = output("traffic_lights")
    states = [line.split() for line in text.splitlines() if re.fullmatch(r"( *(r|ry|g|y) *){8}", line)]
    return counted(text, "states", sorted(states))


def word_square():
    text = output("word_square")
    first = [line for line in text.splitlines() if re.fullmatch(r"\S{4}", line)][:4]
    return {"square": first}


def young_tableaux():
    text = output("young_tableaux")
    found = []
    for block in text.split("x:\n")[1:]:
        rows = []
        for line in block.splitlines():
            if not re.fullmatch(r"(\d )+", line):
                break
            rows.append([int(x) for x in line.split()])
        found.append(rows)
    return counted(text, "tableaux", sorted(found))


def check_existing():
    """The contrib scripts for the 8-queens and hidato puzzles against the references of the models that cover them."""
    known = json.loads((HERE / "expected.json").read_text())
    boards = known["models/sat/nqueens_sat.py"]["expected"]["rows_by_column"]
    for script in ("nqueens", "nqueens2", "nqueens3"):
        assert ["".join(map(str, q)) for q in lists(output(script), "q")] == boards, script
    text = output("hidato")
    first = known["models/examples/hidato.py"]["expected"]["puzzle_1"]
    assert reported(text) == 1 and number_grids(text.split("Solution:")[1], 3, 3) == [first]
    source = (HERE.parent / "models/examples/hidato.py").read_text()
    puzzles = ast.literal_eval(source.split("PUZZLES = ")[1].split("\n]\n")[0] + "]")
    module = load("hidato")
    seen = []

    def stop(game, rows, columns):
        seen.append(game)
        raise StopIteration

    module.print_game = stop
    for size in (3, 5, 6, 7, 8):
        with contextlib.suppress(StopIteration):
            module.main(size, size)
    assert len(seen) == 5 and all(game in puzzles for game in seen)
    print("hidato, nqueens, nqueens2, nqueens3: covered by the existing models")


CASES = {
    "circuit": (["circuit"], lambda: counted(t := output("circuit"), "successors", lists(t, "x"))),
    "contiguity_regular": (
        ["contiguity_regular"],
        lambda: counted(t := output("contiguity_regular"), "words", lists(t, "reg_input")),
    ),
    "costas_array": (["costas_array"], lambda: counted(t := output("costas_array"), "arrays", lists(t, "costas"))),
    "crossword2": (["crossword2"], crossword2),
    "discrete_tomography": (["discrete_tomography"], discrete_tomography),
    "fill_a_pix": (["fill_a_pix"], fill_a_pix),
    "futoshiki": (["futoshiki"], futoshiki),
    "kakuro": (["kakuro"], kakuro),
    "kenken2": (["kenken2"], lambda: grids("kenken2", 6, 6)),
    "killer_sudoku": (["killer_sudoku"], lambda: grids("killer_sudoku", 9, 9)),
    "minesweeper": (["minesweeper"], minesweeper),
    "nonogram_regular": (
        scripts := ["nonogram_regular", "nonogram_table", "nonogram_table2", "nonogram_default_search"],
        lambda names=tuple(scripts): same(nonogram, *names),
    ),
    "quasigroup_completion": (
        ["quasigroup_completion"],
        lambda: counted(t := output("quasigroup_completion"), "grids", number_grids(t.split("Solution", 1)[1], 5, 5)),
    ),
    "regular": (
        scripts := ["regular", "regular_table", "regular_table2"],
        lambda names=tuple(scripts): same(lambda t: counted(t, "words", lists(t, "reg_input")), *names),
    ),
    "rogo2": (["rogo2"], rogo2),
    "seseman": (["seseman", "seseman_b"], lambda: same(seseman, "seseman", "seseman_b")),
    "slitherlink": (["slitherlink"], slitherlink),
    "strimko2": (["strimko2"], lambda: grids("strimko2", 7, 7)),
    "survo_puzzle": (["survo_puzzle"], lambda: grids("survo_puzzle", 3, 4)),
    "traffic_lights": (["traffic_lights"], traffic_lights),
    "word_square": (["word_square"], word_square),
    "young_tableaux": (["young_tableaux"], young_tableaux),
}
NOTES = {
    "crossword2": "upstream prints word k instead of the word chosen for slot k; the solution itself is compared",
    "rogo2": "the optimal loop is not compared because upstream stops at the first one; n_steps is part of the data",
    "word_square": "upstream prints the first solutions of a search in lexicographic order; the first one is compared",
    "killer_sudoku": "upstream constrains only four of the nine 3x3 blocks (range(2)); the solution is unique anyway",
}


def main():
    os.chdir(UPSTREAM)
    check_existing()
    entries = {}
    for name, (scripts, function) in CASES.items():
        entry = {"source": ", ".join(f"{FOLDER}/{s}.py (v9.15)" for s in scripts), "kind": "executed"}
        if name in NOTES:
            entry["note"] = NOTES[name]
        entries[f"models/contrib/{name}.py"] = entry | {"expected": function()}
        print(name, str(entries[f"models/contrib/{name}.py"]["expected"])[:100], flush=True)
    text = json.dumps(entries, indent=1)
    text = re.sub(
        r"\[[\s\d,-]+\]", lambda found: re.sub(r"\s+", " ", found[0]).replace("[ ", "[").replace(" ]", "]"), text
    )
    (HERE / "expected_contrib_b.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
