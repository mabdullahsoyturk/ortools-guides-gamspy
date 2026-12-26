"""Run one upstream script and record every solve it makes."""

import contextlib
import io
import logging
import multiprocessing
import sys
import types
from pathlib import Path

import routing_shim
from ortools.linear_solver import pywraplp
from ortools.linear_solver.python import model_builder
from ortools.sat.python import cp_model

routing_shim.install()

managers = []
solves = []  # one dict per solve of the running script
TIME_LIMIT = 600.0
WORKERS = 4
original_solve = cp_model.CpSolver.solve
original_mip_solve = pywraplp.Solver.Solve
original_builder_solve = model_builder.Solver.solve
original_routing_init = routing_shim.pywrapcp.RoutingModel.__init__
original_routing_solve = routing_shim.pywrapcp.RoutingModel.SolveWithParameters


def values_by_name(model, value):
    out = {}
    for index, variable in enumerate(model.proto.variables):
        if variable.name:
            out[variable.name] = value(model.get_int_var_from_proto_index(index))
    return out


def cp_sat_solve(self, model, solution_callback=None):
    """Solve as upstream does, but always to proven optimality and with a solution collector."""
    self.parameters.max_time_in_seconds = TIME_LIMIT
    self.parameters.num_search_workers = 0
    # With several workers, solutions are enumerated more than once.
    self.parameters.num_workers = 1 if self.parameters.enumerate_all_solutions else WORKERS
    self.parameters.log_search_progress = False
    pool = []
    if solution_callback is not None:
        cls = type(solution_callback)
        original = cls.on_solution_callback

        def collect(callback):
            pool.append(values_by_name(model, callback.value))
            original(callback)

        cls.on_solution_callback = collect
    try:
        status = original_solve(self, model, solution_callback)
    finally:
        if solution_callback is not None:
            cls.on_solution_callback = original
    found = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    solves.append(
        {
            "status": self.status_name(status),
            "objective": self.objective_value if found and model.has_objective() else None,
            "bound": self.best_objective_bound if found and model.has_objective() else None,
            "values": values_by_name(model, self.value) if found else None,
            "pool": pool,
            "model": model,
            "solver": self,
        }
    )
    return status


def mip_solve(self, *args):
    status = original_mip_solve(self, *args)
    solves.append(
        {
            "status": "OPTIMAL" if status == pywraplp.Solver.OPTIMAL else str(status),
            "objective": self.Objective().Value(),
            "values": {v.name(): v.solution_value() for v in self.variables()},
        }
    )
    return status


def builder_solve(self, model):
    status = original_builder_solve(self, model)
    solves.append({"status": status.name, "objective": self.objective_value, "solver": self})
    return status


def routing_init(self, manager, *args):
    original_routing_init(self, manager, *args)
    managers.append(manager)


def routing_solve(self, *args):
    solution = original_routing_solve(self, *args)
    manager = managers[-1]
    routes = []
    for vehicle in range(self.vehicles()) if solution else ():
        index, nodes = solution.Value(self.NextVar(self.Start(vehicle))), []
        while not self.IsEnd(index):
            nodes.append(manager.IndexToNode(index))
            index = solution.Value(self.NextVar(index))
        routes.append(nodes)
    solves.append(
        {"status": "HEURISTIC", "objective": solution.ObjectiveValue() if solution else None, "routes": routes}
    )
    return solution


cp_model.CpSolver.solve = cp_model.CpSolver.Solve = cp_sat_solve
pywraplp.Solver.Solve = mip_solve
model_builder.Solver.solve = builder_solve
routing_shim.pywrapcp.RoutingModel.__init__ = routing_init
routing_shim.pywrapcp.RoutingModel.SolveWithParameters = routing_solve


def execute(path, args, all_solutions, replace, connection):
    """Execute the script as `python path args...` and send back its solves and printed output."""
    sys.argv = [str(path), *args]
    source = Path(path).read_text()
    for old, new in (replace or {}).items():
        assert old in source, (path, old)
        source = source.replace(old, new)
    module = types.ModuleType("__main__")
    module.__file__ = str(path)
    sys.modules["__main__"] = module
    output = io.StringIO()
    logging.disable(logging.CRITICAL)
    with contextlib.redirect_stdout(output), contextlib.suppress(SystemExit):
        exec(compile(source, str(path), "exec"), module.__dict__)
    if all_solutions:
        for solve in solves:
            solve["pool"] = enumerate_all(solve["model"])
    connection.send(([{k: v for k, v in s.items() if k not in ("model", "solver")} for s in solves], output.getvalue()))


def enumerate_all(model):
    """All solutions of a captured CP-SAT model, as dicts of the named variables."""

    class Collector(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            pool.append(values_by_name(model, self.value))

    pool = []
    solver = cp_model.CpSolver()
    solver.parameters.enumerate_all_solutions = True
    assert original_solve(solver, model, Collector()) == cp_model.OPTIMAL
    return pool


def run(path, *args, all_solutions=False, replace=None):
    """Run a script in its own process (absl can be initialized only once); return its solves and printed output.

    `replace` maps source text to its replacement, for example to run a smaller instance.
    """
    context = multiprocessing.get_context("fork")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(target=execute, args=(path, args, all_solutions, replace, sender))
    process.start()
    sender.close()
    try:
        return receiver.recv()
    finally:
        process.join()
