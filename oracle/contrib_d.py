"""Run the LP, MIP, covering, knapsack and flow scripts of examples/contrib and write oracle/expected_contrib_d.json.

    python oracle/contrib_d.py <path to a google/or-tools checkout at tag v9.15>

Every script is executed as it is. The CP scripts print their solutions, so the values are read from the printed
output; those of the MIP and LP scripts come from the solver (see recorder.py). The script also writes
data/contrib/stigler_contrib.csv from the tables in stigler_contrib.py.
"""

import ast
import csv
import json
import re
import sys
from pathlib import Path

from recorder import run

HERE = Path(__file__).resolve().parent
CONTRIB = Path(sys.argv[1]).resolve() / "examples" / "contrib"
CASES = {}


def add(model, expected, *scripts, note=None):
    case = {
        "source": ", ".join(f"examples/contrib/{s}.py" for s in scripts or (model,)) + " (v9.15)",
        "kind": "executed",
    }
    if note:
        case["note"] = note
    CASES[f"models/contrib/{model}.py"] = case | {"expected": expected}


def output(script, **options):
    return run(CONTRIB / f"{script}.py", **options)[1]


def solves(script):
    result = run(CONTRIB / f"{script}.py")[0]
    assert result and all(s["status"] == "OPTIMAL" for s in result), (script, result)
    return result


def printed(text, label):
    """All values printed after `label`, in order; the last one is the optimum of a CP search."""
    return [ast.literal_eval(v) for v in re.findall(rf"^{re.escape(label)} *(\[.*\]|\S+)", text, re.MULTILINE)]


def levels(solve, name, count):
    return [solve["values"][f"{name}[{i}]"] for i in range(count)]


def reduced_costs(text):
    return [float(v) for v in re.findall(r"ReducedCost(?: =|:) +([-\d.e]+)", text)]


def linear_models():
    [solve] = solves("blending")
    use = levels(solve, "r", 2) + levels(solve, "s", 2) + levels(solve, "ii", 1)
    expected = {
        "objective": solve["objective"],
        "pure": dict(zip(["m0", "m1", "m2"], levels(solve, "p", 3))),
        "use": dict(zip(["raw0", "raw1", "scrap0", "scrap1", "ingot0"], use)),
        "metal": dict(zip(["m0", "m1", "m2"], levels(solve, "metal", 3))),
    }
    add("blending", expected)

    [solve] = solves("coloring_ip")
    add("coloring_ip", {"objective": solve["objective"]}, note="many optimal colorings; solve() checks its own")

    [solve] = solves("knapsack_mip")
    add("knapsack_mip", {"objective": solve["objective"], "take": levels(solve, "take", 12)})

    row, column = solves("game_theory_taha")
    expected = {
        "objective": row["objective"],
        "column_value": column["objective"],
        "row_strategy": levels(row, "x1", 3),
        "column_strategy": levels(column, "x2", 3),
    }
    add("game_theory_taha", expected)

    [solve] = solves("least_square")
    expected = {
        "objective": solve["objective"],
        "scaled_coefficients": [a * 700**j for j, a in enumerate(levels(solve, "a", 5))],
    }
    note = "the script minimizes the plain sum of the residuals, not the sum of squares"
    add("least_square", expected, note=note)

    products = ["kluski", "capellini", "fettucine"]
    [solve] = solves("production")
    costs = reduced_costs(output("production"))
    expected = {
        "objective": solve["objective"],
        "inside": dict(zip(products, levels(solve, "inside", 3))),
        "outside": dict(zip(products, levels(solve, "outside", 3))),
        "inside_reduced_cost": dict(zip(products, costs[0::2])),
        "outside_reduced_cost": dict(zip(products, costs[1::2])),
    }
    add("production", expected)

    results = []
    for script in ("volsay", "volsay2", "volsay3"):
        [solve] = solves(script)
        results.append(
            {
                "objective": solve["objective"],
                "production": dict(zip(["Gas", "Chloride"], solve["values"].values())),
                "reduced_cost": dict(zip(["Gas", "Chloride"], reduced_costs(output(script)))),
            }
        )
    assert results[0] == results[1]
    add("volsay", results[0], "volsay", "volsay2")
    del results[2]["production"]
    add(
        "volsay3",
        results[2],
        note="all plans between (20, 30) and (6.67, 40) are optimal; the reduced costs are unique",
    )

    [solve] = solves("diet1_mip")
    not_linked = [printed(output(script), "cost:")[0] for script in ("diet1", "diet1_b")]
    assert not_linked[0] == not_linked[1]
    expected = {
        "objective": solve["objective"],
        "servings": [solve["values"][f"x{i}"] for i in range(4)],
        "objective_cost_not_linked": not_linked[0],
    }
    note = "diet1.py and diet1_b.py do not link the cost to the servings and print cost 0; diet1_mip.py does"
    add("diet1", expected, "diet1", "diet1_b", "diet1_mip", note=note)


def stigler():
    tables = {}
    for node in ast.walk(ast.parse((CONTRIB / "stigler_contrib.py").read_text())):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("nutrients", "commodities", "data"):
            tables[node.targets[0].id] = ast.literal_eval(node.value)
    with (HERE.parent / "data" / "contrib" / "stigler_contrib.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["commodity", "unit", "price", "weight", *tables["nutrients"]])
        writer.writerows([*food, *row] for food, row in zip(tables["commodities"], tables["data"]))

    [solve] = solves("stigler_contrib")
    names = [name for name, _ in tables["commodities"]]
    chosen = {i: name for i, name in enumerate(names) if solve["values"][f"x[{i}]"] > 1e-9}
    expected = {
        "objective": solve["objective"],
        "total_cost": solve["values"]["total_cost"],
        "annual_cost": {name: solve["values"][f"x_cost[{i}]"] for i, name in chosen.items()},
        "quantity": {name: solve["values"][f"quant[{i}]"] for i, name in chosen.items()},
    }
    add("stigler_contrib", expected)


def cp_models():
    text = output("combinatorial_auction2")
    add("combinatorial_auction2", {"objective": printed(text, "obj:")[-1], "x": printed(text, "X:")[-1]})

    text = output("covering_opl")
    crew = re.findall(r"hire these workers: +([\d ]+)", text)[-1]
    expected = {"objective": printed(text, "Total cost")[-1], "crew": [int(w) + 1 for w in crew.split()]}
    add("covering_opl", expected)

    text = output("grocery")
    items = printed(text, "item:")
    assert len(items) == printed(text, "num_solutions:")[0]
    add("grocery", {"n_solutions": len(items), "solutions": sorted(items)})

    text = output("knapsack_cp")
    add("knapsack_cp", {"objective": printed(text, "z:")[-1], "x": printed(text, "x:")[-1]})

    text = output("map")
    colors = printed(text, "color:")
    assert len(colors) == printed(text, "num_solutions:")[-1]
    add("map", {"n_solutions": len(colors), "solutions": sorted(colors)})

    note = "several optimal flows"
    add("max_flow_winston1", {"objective": printed(output("max_flow_winston1"), "z:")[-1]}, note=note)

    text = output("p_median")
    add("p_median", {"objective": printed(text, "z:")[-1], "open": printed(text, "open:")[-1]})

    corrected = output("post_office_problem2", replace={"(i + 5) % n": "(i + 1) % n", "(i + 6) % n": "(i + 2) % n"})
    expected = {
        "objective": printed(output("post_office_problem2"), "total_cost:")[-1],
        "objective_start_day": printed(corrected, "total_cost:")[-1],
    }
    note = (
        "the staffing constraints of the script do not match its start days; objective_start_day is from the script "
        "with the two excluded days changed from i+5, i+6 to i+1, i+2"
    )
    add("post_office_problem2", expected, note=note)

    text = output("set_covering")
    stations = [i + 1 for i, chosen in enumerate(printed(text, "x:")[-1]) if chosen]
    add("set_covering", {"objective": printed(text, "z:")[-1], "stations": stations})

    note = "several optimal covers; solve() checks its own"
    for script in ("set_covering2", "set_covering3", "set_covering_skiena"):
        add(script, {"objective": printed(output(script), "z:")[-1]}, note=note)
    add(
        "set_covering_deployment",
        {"objective": printed(output("set_covering_deployment"), "num_armies:")[-1]},
        note=note,
    )

    text = output("set_covering4")
    costs, chosen = printed(text, "z:"), printed(text, "selected alternatives:")
    expected = {
        "partition_cost": costs[0],
        "partition": chosen[0],
        "covering_cost": costs[1],
        "covering": chosen[1],
    }
    add("set_covering4", expected)

    text = output("set_partition")
    first = [[int(k) for k in row.split()] for row in re.findall(r"^1 : ([\d ]+)$", text, re.MULTILINE)]
    assert len(first) == printed(text, "num_solutions:")[0]
    expected = {
        "n_solutions": len(first),
        "first_sets": sorted(first),
        "sums": sorted(set(printed(text, "sums:"))),
        "sums_squared": sorted(set(printed(text, "sums squared:"))),
    }
    add("set_partition", expected)

    text = output("subset_sum")
    solutions = printed(text, "x:")
    assert len(solutions) == printed(text, "num_solutions:")[0]
    add("subset_sum", {"n_solutions": len(solutions), "solutions": sorted(solutions), "n_bags": printed(text, "ss:")})


if __name__ == "__main__":
    linear_models()
    stigler()
    cp_models()
    (HERE / "expected_contrib_d.json").write_text(json.dumps(dict(sorted(CASES.items())), indent=1) + "\n")
    print(len(CASES), "models")
