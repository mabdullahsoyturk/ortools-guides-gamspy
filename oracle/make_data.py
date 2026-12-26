"""Draw the random instance of spillover_sat.py with the upstream generator and seed and store it in data/.

python oracle/make_data.py <path to a google/or-tools checkout>
"""

import csv
import random
import runpy
import sys
from pathlib import Path

UPSTREAM = Path(sys.argv[1]).resolve()
DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with (DATA / name).open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerows([header, *rows])


def main():
    sample = runpy.run_path(str(UPSTREAM / "examples/python/spillover_sat.py"))
    random.seed(13)
    problem = sample["_random_spillover_problem"](60, 250, 5, 100, 100)
    write("spillover_machines.csv", ["machine", "cost"], [(k, c) for k, c in enumerate(problem.machine_cost)])
    rows = [
        (v, vm.vm_quantity, rank, use.machine_type, use.vms_per_machine)
        for v, vm in enumerate(problem.vm_demands)
        for rank, use in enumerate(vm.compatible_machines)
    ]
    write("spillover_vms.csv", ["vm", "demand", "rank", "machine", "copies"], rows)


if __name__ == "__main__":
    main()
