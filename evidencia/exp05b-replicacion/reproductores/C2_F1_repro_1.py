"""
Defect: qartod.py flag() applies the river/embalse rate-of-change ("salto")
threshold to variable "P" (rain), even though the module's own docstring
enumerates the tests that apply to P: range, flatline-in-dry exception, and
daily sum -- it never mentions a rate-of-change test for P. Rain is naturally
spiky (0mm one day, 50mm next), so applying a 20-30% jump threshold meant for
river/reservoir levels to rainfall produces false "salto" flags for normal,
in-range, non-flatline, non-excessive-sum rain readings.

Contract (rastro-publico/herramientas/qartod.py:16-20, docstring):
  "H río ...: salta >30% de su nivel en un dia: flag.
   H embalse ...: >20% de su nivel en un dia.
   Q (caudal...): ...>80%.
   P (lluvia): rango 0-500 por lectura, sin flatline en seco (0 constante es
   normal) y suma diaria: ...>300 mm es `suma`."
This lists exactly 3 independent tests for P (rango, flatline exception, suma)
and rate-of-change thresholds only for H and Q. P is not supposed to get a
"salto" flag.
"""
import sys

SNAP_ROOT = "/home/mamba/.hermes/cache/scratch/exp05/snap/rastro-publico"
sys.path.insert(0, SNAP_ROOT)

import herramientas.qartod as qartod

print("module file:", qartod.__file__)
assert qartod.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), \
    "module not loaded from snapshot!"

# Normal rain event: yesterday 1.0mm, today 10.0mm (900% jump), both in range,
# not a flatline, daily sum well under SUMA_DIARIA_P (300). This is an
# everyday rain pattern, not a sensor fault.
result = qartod.flag(
    "P",
    media=10.0,
    anterior={"media": 1.0, "estacion": "Salto"},
    n=1,
    v_min=None,
    v_max=None,
)
print("flag() result for a normal rain jump (P, 1.0mm -> 10.0mm):", result)

assert result == "ok", (
    f"Expected 'ok' per the documented P tests (rango/flatline/suma only); "
    f"got {result!r} -- qartod.flag() wrongly applies a river/embalse "
    f"rate-of-change threshold to rainfall."
)
