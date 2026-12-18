import sys

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/rastro-publico"
sys.path.insert(0, SNAP + "/herramientas")

import qartod

print("__file__:", qartod.__file__)
assert qartod.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), qartod.__file__

# Contract (module docstring, lines 19-20): for P (lluvia) the only tests are
# "rango 0-500 por lectura", "sin flatline en seco" and "suma diaria". There is NO
# rate-of-change ("salto") test for rain, and no salto threshold is declared for P.
# Yet flag() applies the salto test to P using the H (río/embalse) thresholds.
# A normal light-rain day (0.2 mm -> 0.4 mm per interval, both well within range and
# below the 300 mm daily-sum threshold) is falsely flagged "salto".
res = qartod.flag(
    variable="P",
    media=0.4,
    v_min=0.0,
    v_max=0.8,
    n=96,
    anterior={"estacion": "Salto", "variable": "P", "media": 0.2},
)
print("flag(variable='P', media=0.4, previa=0.2) =>", res)
assert res == "ok", f"rain has no 'salto' test per the docstring, got {res!r}"
