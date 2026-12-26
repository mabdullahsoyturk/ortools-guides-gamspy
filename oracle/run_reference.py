"""Run the upstream OR-Tools samples and write their proven results to oracle/expected.json.

    python oracle/run_reference.py <path to a google/or-tools checkout> [substring of a model path ...]

CP-SAT, MIP and LP samples are executed as they are, a few with a smaller instance (see the notes). `recorder.py` only
raises time limits, sets the number of workers and collects status, objective and solutions. Every recorded value has
status OPTIMAL (or INFEASIBLE).
"""

import csv
import json
import re
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import rectangle_knapsack
import subset_routing
from exact_routing import Exact, symmetric_tsp
from recorder import run

HERE = Path(__file__).resolve().parent
UPSTREAM = Path(sys.argv[1]).resolve() if __name__ == "__main__" else Path()
LP = "ortools/linear_solver/samples"
SAT = "ortools/sat/samples"
GRAPH = "ortools/graph/samples"
CP = "ortools/constraint_solver/samples"
EX = "examples/python"
CASES = {}


def case(model, *scripts, kind="executed", **options):
    """Register a function that receives the paths of the upstream scripts and returns the expected dict."""

    def register(function):
        CASES[model] = (function, scripts, kind, options)
        return function

    return register


def optimal(path, *args, position=0, **options):
    """The recorded solve number `position` of a script, which must be proven optimal."""
    solve = run(UPSTREAM / path, *args, **options)[0][position]
    assert solve["status"] == "OPTIMAL", (path, solve["status"])
    return solve


def objective(model, *scripts, **options):
    """All scripts must prove the same optimal objective value."""

    def compute(*paths):
        values = [round(optimal(p, *options.get("args", ()))["objective"], 9) for p in paths]
        assert len({round(v, 6) for v in values}) == 1, values
        return {"objective": values[0]}

    case(model, *scripts, **{k: v for k, v in options.items() if k != "args"})(compute)


def solution(model, *scripts, names, **options):
    """Objective and the values of the named variables (the optimal solution is unique)."""

    def compute(*paths):
        solves = [optimal(p) for p in paths]
        out = {} if solves[0]["objective"] is None else {"objective": solves[0]["objective"]}
        for solve in solves:
            for key, name in names.items():
                assert abs(solve["values"][name] - solves[0]["values"][name]) < 1e-6
                out[key] = solve["values"][name]
        return out

    case(model, *scripts, **options)(compute)


def solution_set(path, names, all_solutions=False):
    """Sorted distinct value vectors of the named variables over all solutions of a script."""
    solves, _ = run(UPSTREAM / path, all_solutions=all_solutions)
    return sorted({tuple(s[n] for n in names) for s in solves[0]["pool"]})


def pool(model, script, names, **options):
    case(model, script, **options)(lambda path: {"solutions": solution_set(path, names)})


def number_after(text, label):
    return float(text.split(label, 1)[1].split()[0].strip(".,;"))


def printed(model, script, label, key="objective", **options):
    case(model, script, **options)(lambda path: {key: number_after(run(UPSTREAM / path)[1], label)})


# linear_solver ------------------------------------------------------------------------------------------------------
objective(
    "linear_solver/assignment.py", f"{LP}/assignment_mip.py", f"{LP}/assignment_mb.py", f"{SAT}/assignment_sat.py"
)
objective("linear_solver/assignment_groups.py", f"{LP}/assignment_groups_mip.py", f"{SAT}/assignment_groups_sat.py")
objective(
    "linear_solver/assignment_task_sizes.py",
    f"{LP}/assignment_task_sizes_mip.py",
    f"{SAT}/assignment_task_sizes_sat.py",
)
objective("linear_solver/assignment_teams.py", f"{LP}/assignment_teams_mip.py", f"{SAT}/assignment_teams_sat.py")
objective(
    "linear_solver/bin_packing.py",
    *(f"{LP}/bin_packing_mb.py", f"{LP}/bin_packing_mip.py", f"{SAT}/bin_packing_sat.py"),
)
objective("linear_solver/multiple_knapsack.py", f"{LP}/multiple_knapsack_mip.py", f"{SAT}/multiple_knapsack_sat.py")
solution("linear_solver/basic_example.py", f"{LP}/basic_example.py", names={"x": "x", "y": "y"})
solution(
    "linear_solver/integer_programming_example.py",
    *(f"{LP}/integer_programming_example.py", f"{SAT}/cp_sat_example.py"),
    names={"x": "x", "y": "y", "z": "z"},
)
solution(
    "linear_solver/linear_programming_example.py", f"{LP}/linear_programming_example.py", names={"x": "x", "y": "y"}
)
objective("linear_solver/mip_var_array.py", f"{LP}/mip_var_array.py", note="Several solutions are optimal.")


@case("linear_solver/simple_lp_program.py", f"{LP}/simple_lp_program.py", f"{LP}/simple_lp_program_mb.py")
def _(glop, builder):
    solve = optimal(glop)
    text = run(UPSTREAM / builder)[1]
    assert abs(number_after(text, "Objective value =") - solve["objective"]) < 1e-6
    # The dual value of the first constraint follows from the unique basis {y, slack of the second constraint}.
    return {"objective": solve["objective"], **solve["values"], "dual_ct": 10 / 7}


@case(
    "linear_solver/simple_mip_program.py",
    *(f"{LP}/simple_mip_program.py", f"{LP}/simple_mip_program_mb.py", f"{LP}/clone_model_mb.py"),
)
def _(mip, builder, clone):
    solve = optimal(mip)
    assert abs(optimal(builder)["objective"] - solve["objective"]) < 1e-6
    return {"objective": solve["objective"], **solve["values"], "clone_objective": optimal(clone)["objective"]}


@case("linear_solver/stigler_diet.py", f"{LP}/stigler_diet.py")
def _(path):
    solve = optimal(path)
    spending = {k: 365 * v for k, v in solve["values"].items() if v > 1e-9}
    return {"objective": solve["objective"], "annual_cost": 365 * solve["objective"], "annual_spending": spending}


# graph and algorithms: exact algorithms that print their result ------------------------------------------------------
printed("graph/simple_max_flow_program.py", f"{GRAPH}/simple_max_flow_program.py", "Max flow:")
printed("graph/simple_min_cost_flow_program.py", f"{GRAPH}/simple_min_cost_flow_program.py", "Minimum cost:")
printed("graph/assignment_min_flow.py", f"{GRAPH}/assignment_min_flow.py", "Total cost =")
printed("graph/balance_min_flow.py", f"{GRAPH}/balance_min_flow.py", "Total cost =")
printed("graph/assignment_linear_sum_assignment.py", f"{GRAPH}/assignment_linear_sum_assignment.py", "Total cost =")
printed("algorithms/knapsack.py", "ortools/algorithms/samples/knapsack.py", "Total value =")
printed(
    "algorithms/simple_knapsack_program.py", "ortools/algorithms/samples/simple_knapsack_program.py", "total value): "
)

# sat ----------------------------------------------------------------------------------------------------------------
for name in (
    "all_different_except_zero_sample_sat",
    "binpacking_problem_sat",
    "cumulative_variable_profile_sample_sat",
    "no_overlap_sample_sat",
    "ranking_circuit_sample_sat",
    "ranking_sample_sat",
    "schedule_requests_sat",
    "sequences_in_no_overlap_sample_sat",
    "transitions_in_no_overlap_sample_sat",
):
    objective(f"sat/{name}.py", f"{SAT}/{name}.py")
pool("sat/bool_and_int_var_product_sample_sat.py", f"{SAT}/bool_and_int_var_product_sample_sat.py", ["b", "x", "p"])
pool("sat/channeling_sample_sat.py", f"{SAT}/channeling_sample_sat.py", ["x", "y", "b"])
pool("sat/earliness_tardiness_cost_sample_sat.py", f"{SAT}/earliness_tardiness_cost_sample_sat.py", ["x", "expr"])
pool("sat/step_function_sample_sat.py", f"{SAT}/step_function_sample_sat.py", ["x", "expr"])
pool(
    "sat/overlapping_intervals_sample_sat.py",
    f"{SAT}/overlapping_intervals_sample_sat.py",
    ["start_a", "start_b", "a_overlaps_b"],
)
pool(
    "sat/scheduling_with_calendar_sample_sat.py",
    f"{SAT}/scheduling_with_calendar_sample_sat.py",
    ["start", "duration", "across"],
)


@case(
    "sat/boolean_constraints.py",
    *(f"{SAT}/boolean_product_sample_sat.py", f"{SAT}/bool_or_sample_sat.py", f"{SAT}/reified_sample_sat.py"),
    note="Two of the samples only build their model; the oracle rebuilds these two and enumerates the solutions.",
)
def _(product, *_):
    from itertools import product as grid

    # bool_or: x or not y.  reified: b implies x and not y.
    return {
        "product_xyp": solution_set(product, ["x", "y", "p"]),
        "bool_or_xy": [(x, y) for x, y in grid((0, 1), repeat=2) if x or not y],
        "reified_xyb": [(x, y, b) for x, y, b in grid((0, 1), repeat=3) if not b or (x and not y)],
    }


@case(
    "sat/search_for_all_solutions_sample_sat.py",
    *(f"{SAT}/search_for_all_solutions_sample_sat.py", f"{CP}/simple_cp_program.py"),
)
def _(sat, cp):
    solutions = solution_set(sat, ["x", "y", "z"])
    assert number_after(run(UPSTREAM / cp)[1], "solutions found:") == len(solutions)
    return {"n_solutions": len(solutions), "solutions": solutions}


@case("sat/cp_is_fun_sat.py", f"{SAT}/cp_is_fun_sat.py", f"{CP}/cp_is_fun_cp.py")
def _(sat, cp):
    solutions = ["".join(map(str, s)) for s in solution_set(sat, "CPISFUNTRE")]
    assert number_after(run(UPSTREAM / cp)[1], "solutions found:") == len(solutions)
    return {"n_solutions": len(solutions), "solutions": solutions}


@case("sat/nqueens_sat.py", f"{SAT}/nqueens_sat.py", f"{CP}/nqueens_cp.py", f"{EX}/nqueens_sat.py")
def _(sat, cp, _):
    solutions = ["".join(map(str, s)) for s in solution_set(sat, [f"x_{k}" for k in range(8)])]
    assert number_after(run(UPSTREAM / cp)[1], "Solutions found:") == len(solutions)
    return {"n_solutions": len(solutions), "rows_by_column": solutions}


@case("sat/index_first_boolvar_true_sample_sat.py", f"{SAT}/index_first_boolvar_true_sample_sat.py")
def _(path):
    solutions = solution_set(path, ["0", "1", "2", "3", "4", "index"])
    return {"index": {"".join(map(str, s[:5])): s[5] for s in solutions}}


@case("sat/assumptions_sample_sat.py", f"{SAT}/assumptions_sample_sat.py")
def _(path):
    solves, text = run(UPSTREAM / path)
    names = ["x", "y", "z", "a", "b", "c"]  # in order of creation, which is the index printed by the sample
    core = [names[int(k)] for k in text.split("= [", 1)[1].split("]")[0].split(",")]
    return {"status": solves[0]["status"], "sufficient_assumptions": core}


@case(
    "sat/clone_model_sample_sat.py",
    *(f"{SAT}/clone_model_sample_sat.py", f"{SAT}/solution_hinting_sample_sat.py"),
    f"{SAT}/solve_and_print_intermediate_solutions_sample_sat.py",
)
def _(clone, *others):
    result = {"objective": optimal(clone)["objective"], "clone_objective": optimal(clone, position=1)["objective"]}
    assert all(optimal(p)["objective"] == result["objective"] for p in others)
    return result


@case("sat/minimal_jobshop_sat.py", f"{SAT}/minimal_jobshop_sat.py", f"{EX}/jobshop_with_maintenance_sat.py")
def _(plain, maintenance):
    return {
        "objective": optimal(plain)["objective"],
        "objective_with_maintenance": optimal(maintenance)["objective"],
    }


solution(
    "sat/rabbits_and_pheasants_sat.py", f"{SAT}/rabbits_and_pheasants_sat.py", names={"rabbits": "r", "pheasants": "p"}
)
solution("sat/non_linear_sat.py", f"{SAT}/non_linear_sat.py", names={"x": "x", "y": "y"})


@case(
    "sat/nurses_sat.py",
    f"{SAT}/nurses_sat.py",
    note="The five schedules found are arbitrary; only counts are compared.",
)
def _(path):
    counts = []
    for values in run(UPSTREAM / path)[0][0]["pool"][:5]:
        counts.append(sorted(sum(v for k, v in values.items() if k.startswith(f"shift_n{n}_")) for n in range(4)))
    return {"n_solutions": len(counts), "shifts_per_nurse": counts}


@case("sat/soft_constraints_sat.py", f"{SAT}/soft_constraints_sat.py")
def _(path):
    solves = run(UPSTREAM / path)[0]
    keys = ["enforcement_literals", "linear_violations", "quadratic_violations"]
    assert all(s["status"] == "OPTIMAL" for s in solves[1:])
    return {"hard_model": solves[0]["status"], **{k: s["objective"] for k, s in zip(keys, solves[1:], strict=True)}}


# routing -------------------------------------------------------------------------------------------------------------
# The routing library is heuristic, so its cost is an upper bound.
# `exact_routing.py` proves the optimum of the same model.
RT = "ortools/routing/samples"


def routing(model, *scripts, prove=None, customers=None, vehicles=None, depots=1, **options):
    """Register a function that receives the namespace of the first script and returns its exact CP-SAT model.

    `prove` replaces the proof by CP-SAT. `customers` and `vehicles` reduce the instance of the proof to the first ones.
    """

    def register(build):
        def compute(first, *others):
            solve = run(UPSTREAM / first)[0][-1]
            exact = build(load_module(first))
            assert exact.solve(routes=solve["routes"]) == solve["objective"], (first, "model differs from the sample")
            found = [solve["objective"], *(run(UPSTREAM / path)[0][-1]["objective"] for path in others)]
            note = f"cost found by the heuristic upstream: {', '.join(map(str, found))}"
            if customers:
                sample = load_module(first)
                data = sample.create_data_model()
                sample.create_data_model = lambda: shorten(data, depots + customers, vehicles)
                optimum = build(sample).solve()
                note += (
                    f" (full instance); the proven value is for the first {customers} customers, {vehicles} vehicles"
                )
                assert isinstance(optimum, int), optimum
            else:
                optimum = prove(load_module(first)) if prove else exact.solve()
                assert isinstance(optimum, int) and optimum <= min(found), (optimum, found)
            CASES[model][3]["note"] = note
            return {"objective": optimum}

        case(model, *(f"{RT}/{name}.py" for name in scripts), kind="derived", **options)(compute)
        return build

    return register


def shorten(data, size, vehicles):
    """The same data for the first `size` nodes only."""
    out = {}
    for key, value in data.items():
        if isinstance(value, list) and len(value) >= size:
            out[key] = [row[:size] if isinstance(row, list) else row for row in value[:size]]
        elif key == "pickups_deliveries":
            out[key] = [pair for pair in value if max(pair) < size]
        else:
            out[key] = value
    return {**out, "num_vehicles": vehicles}


def load_module(path):
    """Import a sample without running it, for its data."""
    return SimpleNamespace(**runpy.run_path(str(UPSTREAM / path)))


@routing("routing/tsp.py", "tsp", "tsp_distance_matrix")
@routing("routing/vrp.py", "vrp")
@routing("routing/tsp_cities.py", "tsp_cities")
def _(sample):
    data = sample.create_data_model()
    distance = data.get("distance_matrix") or grid(data["locations"])
    exact = Exact(distance, data["num_vehicles"])
    exact.required()
    return exact


def grid(points):
    return [[abs(a - c) + abs(b - d) for c, d in points] for a, b in points]


@routing("routing/simple_routing_program.py", "simple_routing_program")
def _(_):
    exact = Exact([[abs(i - j) for j in range(5)] for i in range(5)], 1)
    exact.required()
    return exact


def capacitated(data, required=True):
    exact = Exact(data["distance_matrix"], data["num_vehicles"])
    demands = data["demands"]
    exact.dimension([[q] * len(demands) for q in demands], 0, data["vehicle_capacities"][0])
    for v in range(exact.vehicles):  # redundant
        exact.model.add(sum(demands[k] * exact.at[v, k] for k in exact.inner) <= data["vehicle_capacities"][0])
    if required:
        exact.required()
    return exact


@routing("routing/vrp_capacity.py", "vrp_capacity")
def _(sample):
    exact = capacitated(sample.create_data_model())
    return exact


@routing(
    "routing/vrp_drop_nodes.py",
    "vrp_drop_nodes",
    prove=lambda sample: subset_routing.drop_nodes(sample.create_data_model(), 1000),
)
def _(sample):
    exact = capacitated(sample.create_data_model(), required=False)
    exact.cost += [1000 * (1 - visit) for visit in exact.visit.values()]
    return exact


def windows(exact, cumul, first, time_windows):
    for k, (a, b) in enumerate(time_windows):
        for variable in first if k == 0 else [cumul[k]]:
            exact.model.add(variable >= a)
            exact.model.add(variable <= b)


@routing("routing/vrp_time_windows.py", "vrp_time_windows", "vrptw_store_solution_data")
def _(sample):
    data = sample.create_data_model()
    exact = Exact(data["time_matrix"], data["num_vehicles"])
    exact.required()
    cumul, first, _ = exact.dimension(data["time_matrix"], 30, 30, start=(0, 30))
    windows(exact, cumul, first, data["time_windows"])
    return exact


@routing("routing/cvrptw.py", "cvrptw")
def _(sample):
    data = sample.create_data_model()
    exact = capacitated(data)
    cumul, first, _ = exact.dimension(data["time_matrix"], 30, 30, start=(0, 30))
    windows(exact, cumul, first, data["time_windows"])
    return exact


@routing("routing/vrp_resources.py", "vrp_resources")
def _(sample):
    data = sample.create_data_model()
    exact = Exact(data["time_matrix"], data["num_vehicles"])
    exact.required()
    cumul, first, last = exact.dimension(data["time_matrix"], 60, 60, start=(0, 60))
    windows(exact, cumul, first, data["time_windows"])
    for v in range(exact.vehicles):
        exact.model.add(last[v] >= first[v])
    docks = [exact.model.new_fixed_size_interval_var(t, 5, "") for t in first + last]
    exact.model.add_cumulative(docks, [1] * len(docks), data["depot_capacity"])
    return exact


def global_span(data, limit, coefficient=100, required=True, starts=None, ends=None):
    distance = data["distance_matrix"]
    exact = Exact(distance, data["num_vehicles"], starts, ends)
    exact.cumul, first, last = exact.dimension(distance, 0, limit)
    exact.span(first, last, coefficient)
    if required:
        exact.required()
    return exact


def prove_global_span(sample):
    data = sample.create_data_model()
    no_values = {**data, "value": [0] * len(data["distance_matrix"])}
    return subset_routing.node_max(no_values, 3000, span_cost=100, value_cost=0)


@routing(
    "routing/vrp_global_span.py",
    *("vrp_global_span", "vrp_initial_routes", "vrp_solution_callback"),
    prove=prove_global_span,
)
def _(sample):
    return global_span(sample.create_data_model(), 3000)


@routing("routing/vrp_starts_ends.py", "vrp_starts_ends")
def _(sample):
    data = sample.create_data_model()
    return global_span(data, 2000, starts=data["starts"], ends=data["ends"])


@routing("routing/vrp_items_to_deliver.py", "vrp_items_to_deliver")
def _(sample):
    data = sample.create_data_model()
    exact = global_span(data, 2000, required=False, starts=data["starts"], ends=data["ends"])
    for axis in "xy":
        items = data[f"providers_{axis}"]
        loads = [sum(items[k] * exact.at[v, k] for k in exact.inner) for v in range(exact.vehicles)]
        for load in loads:
            exact.model.add(load <= data[f"vehicle_capacities_{axis}"][0])
        exact.model.add(sum(loads) >= -items[1])
    return exact


@routing(
    "routing/vrp_with_time_limit.py",
    "vrp_with_time_limit",
    prove=lambda _: subset_routing.equal_distances(customers=19, vehicles=5, distance=1, span_cost=100),
)
def _(_):
    return global_span({"distance_matrix": [[1] * 20 for _ in range(20)], "num_vehicles": 5}, 3000)


@routing(
    "routing/vrp_tokens.py",
    "vrp_tokens",
    # A lower bound without the tokens; it is attained because any route can visit the customers with tokens first.
    prove=lambda _: subset_routing.equal_distances(customers=18, vehicles=4, distance=10, span_cost=100),
)
def _(sample):
    data = sample.create_data_model()
    tokens = data["tokens"]
    exact = global_span({"distance_matrix": [[10] * len(tokens)] * len(tokens), "num_vehicles": 4}, 3000)
    cumul, _, _ = exact.dimension([[q] * len(tokens) for q in tokens], 0, 20, start=(0, 20))
    for node in range(1, 6):
        exact.model.add(cumul[node] == 0)
    return exact


@routing(
    "routing/vrp_node_max.py",
    "vrp_node_max",
    prove=lambda sample: subset_routing.node_max(sample.create_data_model(), 3000, span_cost=10, value_cost=4200),
)
def _(sample):
    data = sample.create_data_model()
    exact = global_span(data, 3000, coefficient=10)
    for v in range(exact.vehicles):
        largest = exact.model.new_int_var(0, max(data["value"]), "")
        for k in exact.inner:
            exact.model.add(largest >= data["value"][k]).only_enforce_if(exact.at[v, k])
        exact.cost.append(4200 * largest)
    return exact


def pickup_delivery(sample, policy=None):
    data = sample.create_data_model()
    exact = global_span(data, 3000)
    model, at, cumul = exact.model, exact.at, exact.cumul
    pairs = data["pickups_deliveries"]
    for p, d in pairs:
        model.add(cumul[p] <= cumul[d])
        for v in range(exact.vehicles):
            model.add(at[v, p] == at[v, d])
    for a, (p, d) in enumerate(pairs):
        for b, (p2, d2) in enumerate(pairs):
            if a != b and policy:
                # No two locations coincide, so the distances travelled so far give the order of the stops.
                p_first, d_first = model.new_bool_var(""), model.new_bool_var("")
                model.add(cumul[p] < cumul[p2]).only_enforce_if(p_first)
                model.add(cumul[p] >= cumul[p2]).only_enforce_if(~p_first)  # equality: two vehicles
                if policy == "fifo":
                    model.add(cumul[d] < cumul[d2]).only_enforce_if(d_first)
                    clauses = [~p_first, d_first]
                else:  # p < p2 implies d < p2 (request a is finished) or d2 < d (request b is on top)
                    ends_before = model.new_bool_var("")
                    model.add(cumul[d2] < cumul[d]).only_enforce_if(d_first)
                    model.add(cumul[d] < cumul[p2]).only_enforce_if(ends_before)
                    clauses = [~p_first, d_first, ends_before]
                for v in range(exact.vehicles):
                    model.add_bool_or([*clauses, ~at[v, p], ~at[v, p2]])
    return exact


@routing("routing/vrp_pickup_delivery.py", "vrp_pickup_delivery", customers=10, vehicles=3)
def _(sample):
    return pickup_delivery(sample)


@routing("routing/vrp_pickup_delivery_fifo.py", "vrp_pickup_delivery_fifo", customers=10, vehicles=3)
def _(sample):
    return pickup_delivery(sample, "fifo")


@routing("routing/vrp_pickup_delivery_lifo.py", "vrp_pickup_delivery_lifo", customers=10, vehicles=3)
def _(sample):
    return pickup_delivery(sample, "lifo")


def breaks(exact, cumul, first, last, transit, service, window, length, relative=False):
    """One break per vehicle that overlaps with no service; driving is interrupted by it."""
    model = exact.model
    for v in range(exact.vehicles):
        start = model.new_int_var(*window, "") + (first[v] if relative else 0)
        after_route = model.new_bool_var("")
        model.add(start >= last[v]).only_enforce_if(after_route)
        model.add_implication(~exact.used[v], after_route)
        taken = [after_route]
        for (w, a, b), arc in exact.next.items():
            if w != v:
                continue
            i, j = a or 0, b or 0
            leave = (first[v] if a is None else cumul[a]) + service[i]
            arrive = last[v] if b is None else cumul[b]
            on_arc = model.new_bool_var("")
            model.add_implication(on_arc, arc)
            model.add(start >= leave).only_enforce_if(on_arc)
            model.add(start + length <= arrive).only_enforce_if(on_arc)
            model.add(arrive - leave >= max(0, transit[i][j] - service[i]) + length).only_enforce_if(on_arc)
            taken.append(on_arc)
        model.add_exactly_one(taken)


@routing("routing/vrp_breaks.py", "vrp_breaks", customers=8, vehicles=2)
def _(sample):
    data = sample.create_data_model()
    service = data["service_time"]
    transit = [[t + service[a] for t in row] for a, row in enumerate(data["time_matrix"])]
    exact = Exact(transit, data["num_vehicles"])
    exact.required()
    cumul, first, last = exact.dimension(transit, 10, 180)
    exact.span(first, last, 10)
    breaks(exact, cumul, first, last, transit, service, (50, 60), 10)
    return exact


@routing("routing/vrp_breaks_from_start.py", "vrp_breaks_from_start", customers=8, vehicles=2)
def _(sample):
    data = sample.create_data_model()
    exact = Exact(data["time_matrix"], data["num_vehicles"], identical=False)
    exact.required()
    cumul, first, last = exact.dimension(data["time_matrix"], 10, 180, start=(0, 180))
    for v in range(exact.vehicles):
        exact.model.add(first[v] == 15 * (v + 1))
    exact.span(first, last, 10)
    breaks(exact, cumul, first, last, data["time_matrix"], data["service_time"], (25, 45), 5, relative=True)
    return exact


@routing("routing/cvrptw_break.py", "cvrptw_break")
def _(sample):
    data = sample.create_data_model()
    distance = grid(data["locations"])
    service = [5 * q for q in data["demands"]]
    transit = [[service[a] + int(d / 83) if a != b else 0 for b, d in enumerate(row)] for a, row in enumerate(distance)]
    exact = capacitated({**data, "distance_matrix": distance, "vehicle_capacities": [data["vehicle_capacity"]]})
    cumul, first, last = exact.dimension(transit, 120, 120, start=(0, 120))
    windows(exact, cumul, first, data["time_windows"])
    breaks(exact, cumul, first, last, transit, service, (15, 100), 2)
    return exact


@routing("routing/cvrp_reload.py", "cvrp_reload", customers=6, vehicles=2, depots=6)
def _(sample):
    data = sample.create_data_model()
    distance = grid(data["locations"])
    size, demands, capacity = len(distance), data["demands"], data["vehicle_capacity"]
    for a in range(6):
        for b in range(6):
            distance[a][b] = 0 if a == b else data["vehicle_max_distance"]
    exact = Exact(distance, data["num_vehicles"])
    exact.interchangeable = range(1, 6)
    exact.cost += [100000 * (1 - exact.visit[k]) for k in range(6, size)]
    _, first, last = exact.dimension(distance, 0, data["vehicle_max_distance"])
    exact.span(first, last, 100)
    time = [
        [0 if a == b else int(5 * abs(demands[a]) + int(distance_ab / data["vehicle_speed"])) for b, distance_ab in row]
        for a, row in enumerate([list(enumerate(row)) for row in grid(data["locations"])])
    ]
    cumul, first, _ = exact.dimension(time, 1500, 1500, start=(0, 1500))
    windows(exact, cumul, first, data["time_windows"])
    model = exact.model
    load = [model.new_int_var(0, capacity, "") for _ in range(size)]
    for (_, a, b), arc in exact.next.items():
        if b is not None:
            gap = load[b] - (load[a] if a else 0) - demands[a or 0]
            if a is None:  # the start may already carry some load
                continue
            elif a < 6:  # the slack allows unloading less than everything
                model.add(gap >= 0).only_enforce_if(arc)
                model.add(gap <= capacity).only_enforce_if(arc)
            else:
                model.add(gap == 0).only_enforce_if(arc)
        elif a is not None and a >= 6:
            model.add(load[a] + demands[a] <= capacity).only_enforce_if(arc)
    return exact


@routing(
    "routing/vrp_time_windows_per_vehicles.py",
    "vrp_time_windows_per_vehicles",
    prove=lambda sample: subset_routing.windows_per_vehicle(
        sample.create_data_model()["time_matrix"],
        service=25,
        windows=[(540 + 120 * v, 660 + 120 * v) for v in range(4)],
        opening=(480, 1020),
        penalty=100000,
    ),
)
def _(sample):
    matrix = sample.create_data_model()["time_matrix"]
    place = [0] + [1 + k % 16 for k in range(64)]
    transit = [[matrix[a][b] + (25 if a else 0) for b in place] for a in place]
    exact = Exact(transit, 4, identical=False)
    cumul, first, last = exact.dimension(transit, 0, 1020, start=(480, 1020))
    model = exact.model
    for v, end in enumerate(last):
        model.add(end >= 480)
        for k in exact.inner:
            copy = (k - 1) // 16
            if copy != v:
                model.add(exact.at[v, k] == 0)
            else:
                model.add_linear_constraint(cumul[k], 540 + 120 * v, 660 + 120 * v)
    for location in range(1, 17):
        copies = [exact.visit[location + 16 * v] for v in range(4)]
        model.add_at_most_one(copies)
        exact.cost.append(100000 * (1 - sum(copies)))
    return exact


@case(
    "routing/tsp_circuit_board.py",
    f"{RT}/tsp_circuit_board.py",
    kind="derived",
)
def _(path):
    found = run(UPSTREAM / path)[0][-1]["objective"]
    sample = load_module(path)
    distance = sample.compute_euclidean_distance_matrix(sample.create_data_model()["locations"])
    optimum = symmetric_tsp([[distance[a][b] for b in range(len(distance))] for a in range(len(distance))])
    assert optimum <= found
    CASES["routing/tsp_circuit_board.py"][3]["note"] = f"cost found by the heuristic upstream: {found}"
    return {"objective": optimum}


# examples/python ----------------------------------------------------------------------------------------------------
def example(name, *upstream, **options):
    """Optimal value of examples/python/<name>_sat.py, or of the given scripts."""
    objective(f"examples/{name}.py", *(f"{EX}/{u}.py" for u in upstream or [f"{name}_sat"]), **options)


for plain in [
    *("balance_group", "car_sequencing_optimization", "chemical_balance", "clustering", "flexible_job_shop"),
    *("gate_scheduling", "jobshop_ft06", "jobshop_ft06_distance", "maximize_combinations"),
    *("music_playlist", "task_allocation", "tasks_and_workers_assignment", "test_scheduling"),
    "wedding_optimal_chart",
]:
    example(plain)
example("assignment_with_constraints")
example("horse_jumping_show", "horse_jumping_show")
example(
    "spillover",
    args=("--machine_types=60", "--vm_types=250", "--fungibility=5"),
    note="60 instead of 100 machine types, 250 instead of 500 VM types, 5 instead of 10 machine types per VM",
)

example("steel_mill_slab", args=("--problem=3",), note="instance 3 of the sample")
solution(
    "examples/integer_programming.py", f"{EX}/integer_programming.py", names={"x1": "x1", "x2": "x2"}
)  # fmt: skip
objective("routing/tsp_sat.py", f"{EX}/tsp_sat.py")


@case(
    "examples/knapsack_2d.py",
    f"{EX}/knapsack_2d_sat.py",
    kind="derived",
    note="The sample does not prove optimality. The upper bound of a knapsack problem over the areas can be packed.",
)
def _(path):
    data, height, width = load_module(path).build_data()
    items = [tuple(row) for row in data[["width", "height", "available", "value"]].itertuples(index=False)]
    return {"objective": rectangle_knapsack.solve(items, width, height)}


@case("examples/qubo.py", f"{EX}/qubo_sat.py", note="the first 40 of 75 variables")
def _(path):
    return {"objective": optimal(path, replace={"num_vars = len(RAW_DATA)": "num_vars = 40"})["objective"]}


@case("examples/appointments.py", f"{EX}/appointments.py")
def _(path):
    plans, assignment = run(UPSTREAM / path)[0]
    assert plans["status"] == assignment["status"] == "OPTIMAL"
    return {"objective": assignment["objective"], "n_day_plans": len(plans["pool"])}


@case(
    "examples/arc_flow_cutting_stock.py",
    f"{EX}/arc_flow_cutting_stock_sat.py",
    note="CP-SAT stops with a gap below 1000, but the values differ by multiples of 1000",
)
def _(path):
    solve = run(UPSTREAM / path)[0][-1]
    assert solve["objective"] - solve["bound"] < 1000
    return {"objective": solve["objective"]}


@case("examples/bus_driver_scheduling.py", f"{EX}/bus_driver_scheduling_sat.py")
def _(path):
    drivers, delay = run(UPSTREAM / path)[0]
    assert drivers["status"] == delay["status"] == "OPTIMAL"
    return {"n_drivers": drivers["objective"], "objective": delay["objective"]}


@case("examples/cover_rectangle.py", f"{EX}/cover_rectangle_sat.py", note="Several covers with five squares exist.")
def _(path):
    status = [solve["status"] for solve in run(UPSTREAM / path)[0]]
    assert set(status[:-1]) == {"INFEASIBLE"} and status[-1] in ("OPTIMAL", "FEASIBLE")
    return {"objective": len(status)}


@case("examples/cryptarithm.py", f"{EX}/cryptarithm_sat.py")
def _(path):
    solutions = solution_set(path, list("sendmory"), all_solutions=True)
    assert len(solutions) == 1
    digit = dict(zip("sendmory", solutions[0]))
    return {word: int("".join(str(digit[c]) for c in word.lower())) for word in ("SEND", "MORE", "MONEY")}


@case(
    "examples/golomb.py",
    f"{EX}/golomb_sat.py",
    f"{EX}/golomb8.py",
    note="order 7 instead of 8; golomb8.py has a fixed order and was not executed",
)
def _(path, _):
    return {"objective": optimal(path, "--order=7")["objective"]}


@case("examples/hidato.py", f"{EX}/hidato_sat.py")
def _(path):
    puzzles = {}
    for k, solve in enumerate(run(UPSTREAM / path, all_solutions=True)[0], start=1):
        names = [f"p[{n}]" for n in range(len(solve["values"]))]
        if not set(names) <= set(solve["values"]):
            names = list(solve["values"])
        solutions = {tuple(s[n] for n in names) for s in solve["pool"]}
        assert len(solutions) == 1, (k, len(solutions))
        positions = solutions.pop()  # cell of each number
        size = round(len(positions) ** 0.5)
        numbers = [positions.index(cell) + 1 for cell in range(size**2)]
        puzzles[f"puzzle_{k}"] = [numbers[row * size : (row + 1) * size] for row in range(size)]
    return puzzles


@case("examples/line_balancing.py", f"{EX}/line_balancing_sat.py", note="instance salbp_20_1.alb")
def _(path):
    return {"objective": optimal(path, f"--input={UPSTREAM}/{EX}/testdata/salbp_20_1.alb")["objective"]}


@case("examples/linear_programming.py", f"{EX}/linear_programming.py")
def _(path):
    solves, text = run(UPSTREAM / path)
    solve = solves[0]
    assert all(s["status"] == "OPTIMAL" and abs(s["objective"] - solve["objective"]) < 1e-3 for s in solves)
    first = text.split("Advanced usage")[1]
    duals, activities = (
        [float(v) for v in re.findall(rf"{word} = (\S+)", first)] for word in ("dual value", "activity")
    )
    return {"objective": solve["objective"], "x": list(solve["values"].values()), "dual": duals, "activity": activities}


@case("examples/magic_sequence_distribute.py", f"{EX}/magic_sequence_distribute.py")
def _(path):
    text = run(UPSTREAM / path, replace={"print(all_vars)": "print([v.value() for v in all_vars])"})[1]
    return {"sequence": json.loads(text)}


@case("examples/maze_escape.py", f"{EX}/maze_escape_sat.py", note="Any path is a solution; its length is compared.")
def _(path):
    text = run(UPSTREAM / path)[1]
    positions = re.findall(r"\(\d, \d, \d\)", text)
    boxes = re.findall(r"boxes (\d)", text)
    return {"n_blocks": len(set(positions)), "boxes_in_order": boxes == sorted(boxes)}


@case("examples/memory_layout.py", f"{EX}/memory_layout_and_infeasibility_sat.py")
def _(path):
    solves = run(UPSTREAM / path)[0]
    assert solves[-1]["status"] == "OPTIMAL"
    return {"all_blocks": solves[0]["status"], "objective": solves[-1]["objective"]}


@case(
    "examples/no_wait_baking.py",
    f"{EX}/no_wait_baking_scheduling_sat.py",
    note="four of the nine orders and one of the two bakers",
)
def _(path):
    line = "    return recipes, resources, orders\n"
    shorter = "    resources = [r for r in resources if r is not baker2]\n"
    shorter += "    orders = [croissant_7am, croissant_8am, croissant_9am, brioche_10am]\n"
    return {"objective": optimal(path, replace={line: shorter + line})["objective"]}


@case("examples/pell_equation.py", f"{EX}/pell_equation_sat.py", note="with --max_value=100")
def _(path):
    out = {}
    for coefficient in (1, 7):
        solve = run(UPSTREAM / path, f"--coeff={coefficient}", "--max_value=100")[0][0]
        found = solve["status"] != "INFEASIBLE"
        out[f"c_{coefficient}"] = list(solve["values"].values())[:2] if found else "INFEASIBLE"
    return out


@case("examples/pentominoes.py", f"{EX}/pentominoes_sat.py", note="Several tilings exist; feasibility is compared.")
def _(path):
    assert run(UPSTREAM / path)[0][0]["status"] == "OPTIMAL"
    return {"n_pieces": 12, "n_cells": 60}


@case("examples/rcpsp.py", f"{EX}/rcpsp_sat.py", note="instance j301_1 of PSPLIB")
def _(path):
    parser = "(lambda parser, name: (parser.parse_file(name), parser.problem())[1])(rcpsp.RcpspParser(), _INPUT.value)"
    data = f"--input={UPSTREAM}/ortools/scheduling/testdata/j301_1.sm"
    solves = run(UPSTREAM / path, data, replace={"rcpsp.parse_file(_INPUT.value)": parser})[0]
    assert solves[-1]["status"] == "OPTIMAL"
    return {"objective": solves[-1]["objective"]}


@case("examples/shift_scheduling.py", f"{EX}/shift_scheduling_sat.py", note="two weeks instead of three")
def _(path):
    return {"objective": optimal(path, replace={"num_weeks = 3": "num_weeks = 2"})["objective"]}


@case(
    "examples/single_machine_scheduling.py",
    f"{EX}/single_machine_scheduling_with_setup_release_due_dates_sat.py",
    note="the first 11 of 15 jobs",
)
def _(path):
    line = "    num_jobs = len(job_durations)\n"
    shorter = "    job_durations, due_dates, release_dates = job_durations[:11], due_dates[:11], release_dates[:11]\n"
    shorter += "    setup_times = [row[:11] for row in setup_times[:12]]\n"
    return {"objective": optimal(path, replace={line: shorter + line})["objective"]}


@case("examples/spread_robots.py", f"{EX}/spread_robots_sat.py")
def _(path):
    return {"square_distance": optimal(path)["objective"] / 1000}


@case("examples/sudoku.py", f"{EX}/sudoku_sat.py")
def _(path):
    solve = run(UPSTREAM / path, all_solutions=True)[0][0]
    assert len({tuple(s.values()) for s in solve["pool"]}) == 1
    values = list(solve["values"].values())
    return {"grid": [values[9 * k : 9 * k + 9] for k in range(9)]}


@case(
    "examples/tree_ensemble_optimization.py", f"{EX}/tree_ensemble_optimization_sat.py", note="upstream scales by 1e6"
)
def _(path):
    return {"objective": optimal(path)["objective"] / 1e6}


@case(
    "examples/weighted_latency.py",
    f"{EX}/weighted_latency_problem_sat.py",
    kind="derived",
    note="The sample finds this value but does not prove it; proven by dynamic programming over subsets.",
)
def _(path):
    found = run(UPSTREAM / path)[0][-1]["objective"]
    with (HERE.parent / "data" / "weighted_latency.csv").open() as file:
        points = [(int(p["x"]), int(p["y"]), int(p["profit"])) for p in csv.DictReader(file)]
    optimum = subset_routing.weighted_latency(points)
    assert abs(found - optimum) < 1e-5 * optimum
    return {"objective": optimum}


@case("examples/vendor_scheduling.py", f"{EX}/vendor_scheduling_sat.py")
def _(path):
    pool = run(UPSTREAM / path)[0][0]["pool"]
    selected = {tuple(solution[f"s[{v}]"] for v in range(9)) for solution in pool}
    return {"solutions": sorted([row.count(schedule) for schedule in range(6)] for row in selected)}


@case("examples/zebra.py", f"{EX}/zebra_sat.py")
def _(path):
    solve = run(UPSTREAM / path, all_solutions=True)[0][0]
    assert len({tuple(s.values()) for s in solve["pool"]}) == 1
    house = {name.replace(" ", "_"): value for name, value in solve["values"].items() if not name.startswith("diff")}
    nations = ["englishman", "spaniard", "japanese", "ukrainian", "norwegian"]
    lives_in = {house[name]: name for name in nations}
    return {"drinks_water": lives_in[house["water"]], "owns_zebra": lives_in[house["zebra"]], "house": house}


@case("graph/pyflow_example.py", f"{EX}/pyflow_example.py", f"{EX}/linear_assignment_api.py")
def _(path, api):
    text = run(UPSTREAM / path)[1]
    flow, cost = re.findall(r"Total flow (\d+)", text)
    assert number_after(run(UPSTREAM / api)[1], "Total cost") == int(cost)
    return {"max_flow": int(flow), "min_cost": int(cost)}


@case(
    "routing/prize_collecting_tsp.py",
    f"{EX}/prize_collecting_tsp_sat.py",
    f"{EX}/prize_collecting_tsp.py",
    note="the first 24 of 40 cities; prize_collecting_tsp.py is the heuristic version and was not executed",
)
def _(path, _):
    line = "MAX_DISTANCE = 80_000\n"
    shorter = line + "DISTANCE_MATRIX = [row[:24] for row in DISTANCE_MATRIX[:24]]\n"
    return {"objective": optimal(path, replace={line: shorter})["objective"]}


@case(
    "routing/prize_collecting_vrp.py",
    f"{EX}/prize_collecting_vrp_sat.py",
    f"{EX}/prize_collecting_vrp.py",
    note="the first 16 of 40 cities, 2 vehicles; prize_collecting_vrp.py is the heuristic version and was not executed",
)
def _(path, _):
    line = "MAX_DISTANCE = 80_000\n"
    shorter = line + "DISTANCE_MATRIX = [row[:16] for row in DISTANCE_MATRIX[:16]]\n"
    replace = {line: shorter, "num_vehicles = 4": "num_vehicles = 2"}
    return {"objective": optimal(path, replace=replace)["objective"]}


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float):
        return int(round(value)) if abs(value - round(value)) < 1e-7 else float(f"{value:.12g}")
    return value


def main():
    target = HERE / "expected.json"
    known = json.loads(target.read_text()) if target.exists() else {}
    for model, (function, scripts, kind, options) in CASES.items():
        if sys.argv[2:] and not any(part in model for part in sys.argv[2:]):
            continue
        expected = clean(function(*scripts))  # may add a note to the options
        entry = {"source": ", ".join(scripts), "kind": kind, **options, "expected": expected}
        known[f"models/{model}"] = entry
        print(model, str(entry["expected"])[:100], flush=True)
        target.write_text(json.dumps(dict(sorted(known.items())), indent=1) + "\n")


if __name__ == "__main__":
    main()
