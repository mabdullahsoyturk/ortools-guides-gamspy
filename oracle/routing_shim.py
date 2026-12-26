"""Let the upstream samples run on a released ortools package.

The samples at the translated commit import `ortools.routing.python.routing`,
`ortools.constraint_solver.python.constraint_solver` and
`ortools.linear_solver.python.pywraplp`, which ortools 9.15 does not contain yet. This module
registers stand-ins that forward every call to the CamelCase functions of `pywrapcp`. Nothing is
modelled here; only names are mapped.
"""

import sys
import types

from ortools.constraint_solver import pywrapcp, routing_enums_pb2, routing_parameters_pb2
from ortools.linear_solver import python as linear_solver_python
from ortools.linear_solver import pywraplp

SPECIAL = {"num_vehicles": "GetNumberOfVehicles", "num_nodes": "GetNumberOfNodes", "num_indices": "GetNumberOfIndices"}
PROPERTIES = {
    "solver": "solver",
    "name": "Name",
    "num_failures": "Failures",
    "num_branches": "Branches",
    "wall_time_ms": "WallTime",
    "num_constraints": "Constraints",
    "solution_count": "SolutionCount",
}


def camel(name):
    return "".join(part.capitalize() for part in name.split("_"))


def unwrap(value):
    if isinstance(value, Proxy):
        return value._target
    if isinstance(value, (list, tuple)):
        return [unwrap(v) for v in value]
    return value


def wrap(value):
    module = type(value).__module__ or ""
    if isinstance(value, (list, tuple)):
        return [wrap(v) for v in value]
    return Proxy(value) if module.startswith("ortools.constraint_solver.pywrapcp") else value


def operator(name):
    def method(self, *args):
        return wrap(getattr(self._target, name)(*[unwrap(a) for a in args]))

    return method


class Proxy:
    """Wrap a pywrapcp object and translate snake_case attribute names."""

    def __init__(self, target):
        object.__setattr__(self, "_target", target)

    def __call__(self):  # some samples call `manager()` on a weak reference
        return self

    def __getattr__(self, name):
        target = self._target
        if name in PROPERTIES:
            function = getattr(target, PROPERTIES[name])
            # The solution collectors use the same names as functions of the solution index.
            return (
                function
                if isinstance(target, pywrapcp.SolutionCollector) and name != "solution_count"
                else wrap(function())
            )
        if isinstance(target, pywrapcp.Solver) and hasattr(SolverCalls, name):
            return lambda *args: wrap(getattr(SolverCalls, name)(target, *[unwrap(a) for a in args]))
        for candidate in (SPECIAL.get(name), camel(name), name):
            if candidate and hasattr(target, candidate):
                function = getattr(target, candidate)
                return lambda *args: wrap(function(*[unwrap(a) for a in args]))
        raise AttributeError(f"{type(target).__name__} has no counterpart of {name}")


for _name in "add radd sub rsub mul rmul neg eq ne le lt ge gt abs".split():
    setattr(Proxy, f"__{_name}__", operator(f"__{_name}__"))
Proxy.__hash__ = object.__hash__


class SolverCalls:
    """Functions of the CP solver whose new name or signature differs from pywrapcp."""

    def new_int_var(s, *args):
        return s.IntVar(*args)

    def new_fixed_duration_interval_var(s, *args):
        if len(args) == 3:  # start variable, duration, name
            start, duration, name = args
            if not isinstance(start, pywrapcp.IntVar):
                start = start.Var()
            return s.FixedDurationIntervalVar(start, duration, name)
        return s.FixedDurationIntervalVar(*args)

    def add(s, constraint):
        return s.Add(constraint)

    def add_all_different(s, variables):
        return s.Add(s.AllDifferent([v.Var() if not isinstance(v, pywrapcp.IntVar) else v for v in variables]))

    def add_distribute(s, *args):
        return s.Distribute(*args)

    def add_cumulative(s, *args):
        return s.Add(s.Cumulative(*args))

    def add_sum_equality(s, terms, total):
        return s.Add(s.Sum(terms) == total)

    def sum(s, terms):
        return s.Sum(terms)

    def max(s, a, b):
        return s.Max(a, b)

    def phase(s, *args):
        return s.Phase(*args)

    def solve(s, *args):
        return s.Solve(*args)


def install():
    routing = types.ModuleType("ortools.routing.python.routing")
    routing.IndexManager = lambda *args: Proxy(pywrapcp.RoutingIndexManager(*args))
    routing.Model = ModelFactory()
    routing.default_routing_search_parameters = pywrapcp.DefaultRoutingSearchParameters
    solver = types.ModuleType("ortools.constraint_solver.python.constraint_solver")
    solver.Solver = lambda name: Proxy(pywrapcp.Solver(name))
    solver.Assignment = object
    solver.IntVarStrategy = pywrapcp.Solver
    solver.IntValueStrategy = pywrapcp.Solver
    packages = {
        "ortools.routing": types.ModuleType("ortools.routing"),
        "ortools.routing.python": types.ModuleType("ortools.routing.python"),
        "ortools.constraint_solver.python": types.ModuleType("ortools.constraint_solver.python"),
        "ortools.routing.python.routing": routing,
        "ortools.constraint_solver.python.constraint_solver": solver,
        "ortools.linear_solver.python.pywraplp": pywraplp,
        "ortools.routing.enums_pb2": routing_enums_pb2,
        "ortools.routing.parameters_pb2": routing_parameters_pb2,
    }
    packages["ortools.routing"].enums_pb2 = routing_enums_pb2
    packages["ortools.routing"].parameters_pb2 = routing_parameters_pb2
    packages["ortools.routing.python"].routing = routing
    packages["ortools.constraint_solver.python"].constraint_solver = solver
    routing.Dimension = object
    linear_solver_python.pywraplp = pywraplp
    sys.modules.update(packages)


class ModelFactory:
    PICKUP_AND_DELIVERY_FIFO = pywrapcp.RoutingModel.PICKUP_AND_DELIVERY_FIFO
    PICKUP_AND_DELIVERY_LIFO = pywrapcp.RoutingModel.PICKUP_AND_DELIVERY_LIFO

    def __call__(self, manager):
        return Proxy(pywrapcp.RoutingModel(unwrap(manager)))
