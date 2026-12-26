"""Make the solution pool helper of models/sat available to the models in this folder."""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_sat_pool", Path(__file__).resolve().parents[1] / "sat" / "_pool.py")
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
enumerate_solutions = _module.enumerate_solutions
