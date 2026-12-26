"""Run the puzzles of examples/contrib and write their results to oracle/expected_contrib_a.json.

    python oracle/contrib_a.py <path to a google/or-tools checkout at tag v9.15> [substring of a model path ...]

The scripts run unchanged, each one in its own process, and the values are read from their output. The old CP solver
searches exhaustively, so the printed solutions are complete and the last solution of a minimization is optimal.
"""

import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = Path(sys.argv[1]).resolve() if __name__ == "__main__" else Path()
CONTRIB = "examples/contrib"
CASES = {}


def case(model, *scripts, **options):
    def register(function):
        CASES[f"models/contrib/{model}.py"] = (function, scripts or (model,), options)
        return function

    return register


def run(script, *args, replace=None):
    """Output of a script; `replace` maps source text to its replacement."""
    path = UPSTREAM / CONTRIB / f"{script}.py"
    with tempfile.TemporaryDirectory() as folder:
        if replace:
            source = path.read_text()
            for old, new in replace.items():
                assert source.count(old) == 1, (script, old)
                source = source.replace(old, new)
            path = Path(folder) / path.name
            path.write_text(source)
        command = [sys.executable, "-W", "ignore", str(path), *map(str, args)]
        return subprocess.run(command, cwd=UPSTREAM, capture_output=True, text=True, check=True, timeout=900).stdout


def numbers(text):
    return [int(n) for n in re.findall(r"-?\d+", text)]


def values(output, label):
    """The integers of every line that starts with the label."""
    return [numbers(rest) for rest in re.findall(rf"^{re.escape(label)}\s*[:=]?(.*)$", output, re.M)]


def printed_count(output, found):
    """Check the number of parsed solutions with the number that the script reports."""
    (count,) = values(output, "num_solutions")[-1]
    assert count == len(found), (count, len(found))
    return count


def all_solutions(output, label, convert=list):
    found = sorted(convert(solution) for solution in values(output, label))
    return {"n_solutions": printed_count(output, found), "solutions": found}


def text(row):
    return " ".join(map(str, row))


def letters(output):
    return {letter: int(value) for letter, value in re.findall(r"^([A-Z])\s*[:=]\s*(\d+)\s*$", output, re.M)}


def jug_path(output):
    arrows = re.findall(r"^(\S+) -> (\S+)$", output, re.M)
    return [arrows[0][0], *(target for _, target in arrows)]


@case("3_jugs_mip")
def jugs_mip():
    output = run("3_jugs_mip")
    return {"objective": values(output, "z")[0][0], "path": jug_path(output)}


@case("3_jugs_regular")
def jugs_regular():
    output = run("3_jugs_regular")
    length, *states = values(output, "Found a solution of length")[0]
    (n_solutions,) = values(output, "num_solutions")[-1]
    return {"length": length, "n_solutions": n_solutions, "states": states, "path": jug_path(output)}


@case("a_round_of_golf")
def golf():
    output = run("a_round_of_golf")
    men = ["Jack", "Bill", "Paul", "Frank"]
    ((names,), (jobs,), (scores,)) = (values(output, label) for label in ("last_name", "job", "score"))
    return {
        "n_solutions": printed_count(output, [names]),
        "last_name": {k: men[i] for k, i in zip(["Green", "Clubb", "Sands", "Carter"], names)},
        "job": {k: men[i] for k, i in zip(["cook", "maintenance_man", "clerk", "caddy"], jobs)},
        "score": dict(zip(men, scores)),
    }


@case("all_interval")
def all_interval():
    return all_solutions(run("all_interval"), "x", text)


@case("alldifferent_except_0", note="solve() checks the rules for every solution")
def alldifferent_except_0():
    return {"n_solutions": all_solutions(run("alldifferent_except_0"), "x")["n_solutions"]}


@case("alphametic", note="run with the argument TEST; the digits are in alphabetical order of the letters")
def alphametic():
    out = {}
    for block in run("alphametic", "TEST").split("problem: ")[1:]:
        found = [text(d for _, d in sorted(letters(part).items())) for part in block.split("solution #")[1:]]
        printed_count(block, found)
        out[block.split("\n")[0].strip()] = sorted(found)
    return out


@case("broken_weights")
def broken_weights():
    weights = values(run("broken_weights"), "weights")[-1]
    return {"objective": weights[-1], "weights": weights}


@case("coins3", note="several purses with eight coins exist")
def coins3():
    return {"objective": values(run("coins3"), "num_coins")[-1][0]}


@case("coins_grid", "coins_grid", "coins_grid_mip", note="the second value is computed from the grid that is printed")
def coins_grid():
    grid = [[int(v) for v in line.split()] for line in run("coins_grid_mip").splitlines() if re.match(r"[01] ", line)]
    assert len(grid) == 31 and all(sum(line) == 14 for line in [*grid, *zip(*grid)])
    return {
        "objective_5_2": values(run("coins_grid"), "objective")[0][0],
        "objective_31_14": sum((i - j) ** 2 * v for i, row in enumerate(grid) for j, v in enumerate(row)),
    }


@case("crypta")
def crypta():
    output = run("crypta")
    return {"n_solutions": printed_count(output, [1]), "digits": letters(output)}


@case("crypto")
def crypto():
    output = run("crypto")
    return {"n_solutions": printed_count(output, [1]), "values": letters(output)}


@case("curious_set_of_integers")
def curious():
    return all_solutions(run("curious_set_of_integers"), "x")


@case(
    "debruijn_binary",
    note="The upstream loops range(1, m - 1) and range(1, n - 1) leave out some overlaps, so its 288 solutions include "
    "sequences that are not de Bruijn sequences; n_complete is the script with range(1, m) and range(1, n)",
)
def debruijn():
    original = all_solutions(run("debruijn_binary"), "x", text)
    fixed = {"range(1, m - 1)": "range(1, m)", "range(1, n - 1)": "range(1, n)"}
    complete = all_solutions(run("debruijn_binary", replace=fixed), "x", text)
    return original | {"n_complete": complete["n_solutions"], "complete": complete["solutions"]}


@case("divisible_by_9_through_1")
def divisible():
    output = run("divisible_by_9_through_1")
    found = [int(n) for n in re.findall(r"^number base 10: (\d+)", output, re.M)]
    return {"n_solutions": printed_count(output, found), "numbers": found}


@case("dudeney")
def dudeney():
    return {"numbers": [int(n) for n in re.findall(r"^(\d+)$", run("dudeney"), re.M)]}


@case("einav_puzzle", "einav_puzzle", "einav_puzzle2")
def einav():
    first = values(run("einav_puzzle"), "total_sum")[-1]
    assert first == values(run("einav_puzzle2"), "Sum")[-1]
    return {"objective": first[0]}


@case("eq10")
def eq10():
    return all_solutions(run("eq10"), "X")


@case("eq20")
def eq20():
    return all_solutions(run("eq20"), "X")


@case("just_forgotten")
def just_forgotten():
    output = run("just_forgotten")
    found = ["".join(line.split()) for line in re.findall(r"^Account number:\s*\n(.*)$", output, re.M)]
    return {"n_solutions": printed_count(output, found), "numbers": found}


@case("labeled_dice")
def labeled_dice():
    output = run("labeled_dice")
    dice = ["".join(line.split()) for line in re.findall(r"^die \d: (.*)$", output, re.M)]
    found = sorted(dice[k : k + 4] for k in range(0, len(dice), 4))
    return {"n_solutions": printed_count(output, found), "solutions": found}


@case("langford")
def langford():
    return all_solutions(run("langford"), "solution", text)


@case("least_diff")
def least_diff():
    output = run("least_diff")
    diff, x, y = (values(output, label)[-1][0] for label in ("diff", "x", "y"))
    return {"objective": diff, "x": x, "y": y}


@case(
    "magic_square",
    "magic_square",
    "magic_square_mip",
    note="magic_square.py stops after 101 squares of order 4, only their common sum is compared; the squares of order "
    "3 are those of magic_square.py with the arguments 3 100, and the one of magic_square_mip.py is among them",
)
def magic_square():
    ((sum_4,),) = {tuple(s) for s in values(run("magic_square"), "s")}
    output = run("magic_square", 3, 100)
    rows = [numbers(line) for line in re.findall(r"^[ \d]+$", output, re.M) if line.strip()]
    squares = sorted(rows[k : k + 3] for k in range(0, len(rows), 3))
    mip = run("magic_square_mip").split("x:")[0]
    assert [numbers(line) for line in mip.splitlines() if re.match(r"\d", line)][-3:] in squares
    return {"sum_4": sum_4, "n_solutions_3": printed_count(output, squares), "squares_3": squares}


@case("magic_square_and_cards")
def cards():
    return {"objective": values(run("magic_square_and_cards"), "s")[-1][0]}


@case("mr_smith")
def mr_smith():
    output = run("mr_smith")
    family = ["Mr_Smith", "Mrs_Smith", "Matt", "John", "Tim"]
    found = [[name for name, comes in zip(family, x) if comes] for x in values(output, "x")]
    return {"n_solutions": printed_count(output, found), "visitors": found}


@case(
    "nontransitive_dice",
    note="run with the arguments 3 6 1 (minimize the largest number); the default run lists too many solutions",
)
def nontransitive_dice():
    return {"objective": values(run("nontransitive_dice", 3, 6, 1), "max_val")[-1][0]}


@case("olympic")
def olympic():
    return all_solutions(run("olympic"), "Vars")


@case("pandigital_numbers")
def pandigital():
    found = re.findall(r"^(\d+) \* (\d+) = (\d+)$", run("pandigital_numbers"), re.M)
    return {"n_solutions": len(found), "solutions": sorted([int(n) for n in row] for row in found)}


@case("place_number_puzzle")
def place_number():
    return all_solutions(run("place_number_puzzle"), "x")


@case("safe_cracking")
def safe_cracking():
    return all_solutions(run("safe_cracking"), "LD")


@case("send_more_money_any_base", note="run with the bases 8 to 16 as argument; the default is 10")
def any_base():
    outputs = {f"base_{base}": run("send_more_money_any_base", base) for base in range(8, 17)}
    return {base: all_solutions(output, "x", text)["solutions"] for base, output in outputs.items()}


@case("send_most_money")
def send_most_money():
    first, second = run("send_most_money").split("Check all solutions")
    return {"objective": values(first, "money")[-1][0]} | all_solutions(second, "x")


@case("sicherman_dice")
def sicherman_dice():
    output = run("sicherman_dice")
    found = sorted([list(pair) for pair in zip(values(output, "x1"), values(output, "x2"))])
    assert f"num_solutions: {len(found)} " in output
    return {"n_solutions": len(found), "solutions": found}


@case("to_num", "toNum")
def to_num():
    output = run("toNum")
    found = {text(x): y[0] for x, y in zip(values(output, "x"), values(output, "y"))}
    return {"n_solutions": len(found), "solutions": found}


@case("who_killed_agatha", note="Agatha is the killer in all eight solutions")
def agatha():
    output = run("who_killed_agatha")
    people = ["agatha", "butler", "charles"]
    pattern = r"the_killer: (\d)\nthe_victim: 0\nhates:\n((?:[01 ]+\n)+)\s*richer:\n((?:[01 ]+\n)+)"
    found = []
    for killer, *matrices in re.findall(pattern, output):
        rows = (" ".join(line.replace(" ", "") for line in matrix.splitlines()) for matrix in matrices)
        found.append("; ".join([people[int(killer)], *rows]))
    return {"n_solutions": printed_count(output, found), "solutions": sorted(found)}


@case("xkcd")
def xkcd():
    return all_solutions(run("xkcd"), "x")


def main():
    target = HERE / "expected_contrib_a.json"
    expected = json.loads(target.read_text()) if target.exists() else {}
    selected = {m: c for m, c in CASES.items() if not sys.argv[2:] or any(s in m for s in sys.argv[2:])}
    with ThreadPoolExecutor(4) as pool:
        results = dict(zip(selected, pool.map(lambda c: c[0](), selected.values())))
    for model, result in results.items():
        _, scripts, options = selected[model]
        source = ", ".join(f"{CONTRIB}/{script}.py" for script in scripts) + " (v9.15)"
        expected[model] = {"source": source, "kind": "executed", **options, "expected": result}
    target.write_text(json.dumps({m: expected[m] for m in sorted(CASES) if m in expected}, indent=1) + "\n")


if __name__ == "__main__":
    main()
