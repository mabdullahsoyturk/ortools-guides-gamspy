"""Run the scheduling and assignment scripts of examples/contrib; write oracle/expected_contrib_c.json.

    python oracle/contrib_c.py <path to a google/or-tools checkout at tag v9.15> [substring of a model path ...]

Every script runs in its own process through `recorder.py`. Values of the old CP solver are read from the printed
output, values of CP-SAT and MIP from the recorded solve. `replace` lists the few source changes that are made.
"""

import json
import os
import re
import sys
from pathlib import Path

from recorder import run

HERE = Path(__file__).resolve().parent
UPSTREAM = Path(sys.argv[1]).resolve() if __name__ == "__main__" else Path()
CASES = {}
# recorder.py wraps the solution callback under its current name
CALLBACK = {"OnSolutionCallback": "on_solution_callback"}


def case(model, *scripts, **options):
    def register(function):
        CASES[model] = (function, scripts or (model,), options)
        return function

    return register


def output(script, *args, **options):
    return run(UPSTREAM / f"examples/contrib/{script}.py", *args, **options)[1]


def solved(script, *args, status="OPTIMAL", **options):
    solve = run(UPSTREAM / f"examples/contrib/{script}.py", *args, **options)[0][0]
    assert solve["status"] == status, (script, solve["status"])
    return solve


def numbers(text):
    return [int(v) for v in re.findall(r"-?\d+", text)]


def lines(text, label):
    """The integers behind the label, for every line that starts with it."""
    return [numbers(line[len(label) :]) for line in text.splitlines() if line.startswith(label)]


def all_solutions(text, label):
    found = sorted(lines(text, label))
    assert lines(text, "num_solutions:") == [[len(found)]]
    return found


@case("assignment", note="The optimal assignment is not checked.")
def _(script):
    return {"objective": lines(output(script), "total_cost:")[-1][0]}


@case("assignment6_mip")
def _(script):
    return {"objective": solved(script)["objective"]}


@case("lectures")
def _(script):
    colors = lines(output(script), "max_c:")[-1][0]
    return {"objective": colors - 1, "colors": colors}


@case("furniture_moving")
def _(script):
    return {"objective": lines(output(script), "num_resources:")[-1][0]}


@case("ski_assignment")
def _(script):
    return {"objective": lines(output(script), "total differences:")[-1][0]}


@case("wedding_optimal_chart")
def _(script):
    return {"objective": numbers(re.findall(r"^z: \w+<\d+>(\(\d+\))", output(script), re.M)[-1])[0]}


@case(
    "steel",
    *("steel", "steel_lns"),
    note="Both searches print a plan without loss, which is optimal because the loss cannot be negative.",
)
def _(*scripts):
    (value,) = {min(lines(output(script), "Objective:"))[0] for script in scripts}
    assert value == 0
    return {"objective": value}


@case("bacp", note="The script prints nothing but the search log; a print of the last objective value was added.")
def _(script):
    replace = {
        "  solver.Solve(db, [objective, search_log])": "  last = solver.LastSolutionCollector()\n"
        "  last.AddObjective(objective_var)\n"
        "  solver.Solve(db, [objective, search_log, last])\n"
        "  print('objective:', last.ObjectiveValue(0), 'total:', sum(credits))"
    }
    ((objective, total),) = lines(output(script, replace=replace), "objective:")
    return {"objective": objective, "total_credits": total}


@case("bus_schedule")
def _(script):
    first, every = output(script).split("All solutions:")
    rows = all_solutions(every, "x:")
    buses = numbers(first.split("... got")[1])[0]
    assert all(row[-1] == buses for row in rows)
    return {"objective": buses, "n_solutions": len(rows), "solutions": [row[:-1] for row in rows]}


@case(
    "car",
    note="The capacity windows of the script are one slot too short; its own model has 7671 solutions, some of which "
    "violate the capacities. `solutions` comes from the script with the windows corrected.",
)
def _(script):
    replace = {"range(s, s + capacity[o][1] - 1)": "range(s, s + capacity[o][1])"}
    solutions = all_solutions(output(script, 10**9, replace=replace), "slot:")
    upstream = all_solutions(output(script, 10**9), "slot:")
    return {"n_solutions": len(solutions), "solutions": solutions, "n_upstream_solutions": len(upstream)}


@case(
    "crew",
    note="No objective and very many solutions: solve() checks the rules in Python, only the crew sizes are compared.",
)
def _(script):
    crews = re.findall(r"^Flight \d+ persons: (.*)$", output(script), re.M)
    return {"crew_sizes": [len(crew.split()) for crew in crews]}


@case("marathon2")
def _(script):
    return {"solutions": all_solutions(output(script), "runners:")}


@case(
    "nurse_rostering",
    note="No objective and very many solutions: solve() replays the automaton in Python, only the number of nurses per "
    "shift and the total number of workdays are compared.",
)
def _(script):
    text = output(script).split("Statistics per day:")
    days = lines(text[1], "Day")[:14]
    return {"nurses_per_shift": [row[1:] for row in days], "workdays": sum(map(sum, lines_after(text[0], "total:")))}


def lines_after(text, label):
    return [numbers(line.split(label)[1]) for line in text.splitlines() if label in line]


@case("nurses_cp")
def _(script):
    return {"n_solutions": lines(output(script), "Solutions found:")[0][0]}


@case("organize_day")
def _(script):
    return {"solutions": all_solutions(output(script), "begins:")}


@case("scheduling_speakers")
def _(script):
    return {"solutions": all_solutions(output(script), "x:")}


@case("photo_problem")
def _(script):
    best = lines(output(script), "z:")[-1][0]
    text = output(script, 1)
    rows = re.findall(rf"^z: {best}\n(.*)$", text, re.M)
    assert lines(text, "num_solutions:") == [[len(rows)]]
    return {"objective": best, "solutions": sorted(row.strip() for row in rows)}


@case("project_scheduling_sat")
def _(script):
    solve = solved(script)
    return {"objective": solve["objective"], "starts": [solve["values"][f"start_{k}"] for k in range(4)]}


@case("scheduling_with_transitions_sat")
def _(script):
    return {"objective": solved(script, replace=CALLBACK)["objective"]}


@case("rostering_with_travel")
@case(
    "permutation_flow_shop",
    note="The time limit of 60 s was raised so that CP-SAT can prove optimality; upstream finds the same value.",
)
def _(script):
    return {"objective": solved(script)["objective"]}


@case(
    "school_scheduling_sat",
    note="No objective and many solutions: solve() checks the rules in Python, only the hours are compared.",
)
def _(script):
    classes = output(script, replace=CALLBACK).split("# Classes")[1].split("# School")[0].split("Class: ")[1:]
    hours = {
        text.split()[0]: {s: float(v) for s, v in re.findall(r"^Total working hours for (\w+): (.*)h$", text, re.M)}
        for text in classes
    }
    return {"class_hours": hours, "teacher_hours": sum(sum(row.values()) for row in hours.values())}


@case("secret_santa", note="The loop that prints every solution was silenced to count all of them.")
def _(script):
    replace = {"    print('x:', [x[i].Value() for i in range(n)])\n    print()\n": ""}
    return {"n_solutions": lines(output(script, replace=replace), "num_solutions:")[0][0]}


@case("secret_santa2")
def _(script):
    parts = output(script).split("Secret Santas with single:")
    return dict(zip(("objective", "objective_with_single"), (lines(part, "total distances:")[-1][0] for part in parts)))


@case(
    "sports_schedule_sat",
    note="The default arguments (10 teams, 9 matches per day) are infeasible. The objective is that of 6 teams, "
    "10 days and 3 matches per day.",
)
def _(script):
    solved(script, status="INFEASIBLE")
    small = ["-t,--teams", "6", "-d,--days", "10", "--matches_per_day", "3", "--csv", ""]
    return {"default_infeasible": True, "objective": solved(script, *small)["objective"]}


@case("stable_marriage", "stable_marriage", "stable_marriage_sat")
def _(cp, sat):
    problems = output(cp).split("Problem name: ")[1:]
    found = {text.splitlines()[0].strip(): all_solutions(text, "wife   :") for text in problems}
    assert sorted(lines(output(sat, replace=CALLBACK), "wife   :")) == found["Problem4"]
    return found


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, float) and value == round(value):
        return round(value)
    return value


def main():
    target = HERE / "expected_contrib_c.json"
    known = json.loads(target.read_text()) if target.exists() else {}
    os.chdir(UPSTREAM)  # the scripts read examples/contrib/*.txt
    for model, (function, scripts, options) in CASES.items():
        path = f"models/contrib/{model}.py"
        if sys.argv[2:] and not any(part in path for part in sys.argv[2:]):
            continue
        source = ", ".join(f"examples/contrib/{script}.py (v9.15)" for script in scripts)
        known[path] = {"source": source, "kind": "executed", **options, "expected": clean(function(*scripts))}
        print(model, str(known[path]["expected"])[:150], flush=True)
        target.write_text(json.dumps(dict(sorted(known.items())), indent=1) + "\n")


if __name__ == "__main__":
    main()
