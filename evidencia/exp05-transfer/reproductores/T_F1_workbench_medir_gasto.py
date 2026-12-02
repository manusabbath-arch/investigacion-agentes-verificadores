#!/usr/bin/env python3
"""Reproducer F1: medir.py sums a missing cost as 0 (AUSENTE-COMO-OK)."""
import importlib.util
import re
import sys
from pathlib import Path

SNAP = Path("/home/mamba/.hermes/cache/scratch/exp05/snap/hermes-skills")
HERE = SNAP / "benchmarks" / "work-bench"
sys.path.insert(0, str(HERE))


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"no se pudo cargar {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


medir = _load("medir", HERE / "medir.py")
correr = _load("correr", HERE / "correr.py")

print("medir.__file__ =", medir.__file__)
assert str(medir.__file__).startswith(str(SNAP)), "snapshot not shadowed"

# Two finished runs: one with a real cost, one whose cost was not reported
# (total_cost_usd absent -> correr_agente_claude returns costo=None).
filas = [
    {"tarea": "a", "brazo": "con", "modelo": "haiku", "semilla": 1,
     "estado": "ok", "costo": 0.05},
    {"tarea": "b", "brazo": "con", "modelo": "haiku", "semilla": 1,
     "estado": "ok", "costo": None},
]

out = medir.tabla(filas, correr)
print(out)

m = re.search(r", ([\d.]+) USD gastados", out)
gasto = float(m.group(1))
print("gasto reportado =", gasto)

# Contract: medir.py:69 "# El gasto es la plata que salió" + domain rule
# (a missing cost is not a cost of 0). A finished run whose cost is missing
# must not be silently read as free; the snapshot deflates the spend to 0.05.
assert gasto != 0.05, (
    f"F1 AUSENTE-COMO-OK: missing cost read as 0 (gasto={gasto!r}); "
    "a finished run with an unreported cost was counted as free"
)
