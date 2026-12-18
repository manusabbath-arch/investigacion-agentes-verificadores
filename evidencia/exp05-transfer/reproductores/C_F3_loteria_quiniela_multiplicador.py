import sys
import types
from datetime import date

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/loteria-uy"
sys.path.insert(0, SNAP)

# The venv is bare (no scipy/sqlalchemy installed). `compute_timeseries` does not
# use them, so stub only the module-level imports it never calls.
_scipy = types.ModuleType("scipy")
_scipy_stats = types.ModuleType("scipy.stats")
_scipy_stats.chi2_contingency = lambda *a, **k: (0.0, 1.0, 2, [[0, 0], [0, 0]])
_scipy_stats.chisquare = lambda *a, **k: (0.0, 1.0)
_scipy.stats = _scipy_stats
sys.modules["scipy"] = _scipy
sys.modules["scipy.stats"] = _scipy_stats

_sa = types.ModuleType("sqlalchemy")
_sa.func = object()
_sa_orm = types.ModuleType("sqlalchemy.orm")
_sa_orm.Session = object
_sa.orm = _sa_orm
sys.modules["sqlalchemy"] = _sa
sys.modules["sqlalchemy.orm"] = _sa_orm

_numero_stats = types.ModuleType("app.analysis.numero_stats")
_numero_stats.compute_significancia = lambda *a, **k: {}
sys.modules["app.analysis.numero_stats"] = _numero_stats

_models_quiniela = types.ModuleType("app.models.quiniela")
_models_quiniela.QuinielaDraw = object
sys.modules["app.models.quiniela"] = _models_quiniela

from app.analysis import quiniela_stats as qs

print("module __file__:", qs.__file__)
assert qs.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), qs.__file__


class Row:
    def __init__(self, draw_date, turno, number):
        self.draw_date = draw_date
        self.turno = turno
        self.number = number


# One sorteo (single draw_date + turno) with the 20 numbers (listas 1-20).
d = date(2026, 1, 1)
rows = [Row(d, "vespertina", f"{i:04d}") for i in range(20)]

# Stub the DB loader so no database/network is touched.
qs._load_rows = lambda db, turno, since, until: rows

result = qs.compute_timeseries(
    db=None, turno="ambos", since=d, until=d, posicion="todas"
)

# For "todas": 20 numbers x 3 display digits = 60 observations per sorteo.
# Uniform expectation over 10 digits = 60 / 10 = 6.0 per digit.
expected_correct = 6.0

digit0 = result["series"][0]  # digit 0
point = digit0["points"][0]
expected_actual = point["expected"]
print("computed 'expected' per digit:", expected_actual)
print("correct uniform expected per digit:", expected_correct)

assert expected_actual == expected_correct, (
    f"compute_timeseries reports expected={expected_actual} for a single sorteo "
    f"with posicion='todas', but the uniform expectation is {expected_correct} "
    f"(20 numbers x 3 digits / 10 digits). multiplier is wrong."
)
print("OK")
