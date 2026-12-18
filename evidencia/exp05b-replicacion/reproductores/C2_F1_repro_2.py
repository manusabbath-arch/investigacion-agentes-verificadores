"""
Defect: monitor_canary.py latest_updates() crashes with TypeError when a
category's latest price date is NULL (e.g. a category with products but no
Precio rows joined, or a NULL fecha), because it compares the string "N/A"
to an int.

Contract (cuantocuestauruguay/scripts/monitor_canary.py:118-119):
    days_ago = (datetime.now().date() - fecha).days if fecha else 'N/A'
    status = "🟢" if days_ago < 7 else "🟡" if days_ago < 30 else "🔴"
The code's own ternary on line 118 explicitly anticipates `fecha` being None
(falsy) and produces the string 'N/A' for that admitted case. Line 119 then
unconditionally does `days_ago < 7`, which raises
`TypeError: '<' not supported between instances of 'str' and 'int'`
whenever days_ago is 'N/A'. This is a crash on an input the function itself
declares as valid/expected.
"""
import sys
import types

SNAP_ROOT = "/home/mamba/.hermes/cache/scratch/exp05/snap/cuantocuestauruguay"
SCRIPT_PATH = SNAP_ROOT + "/scripts/monitor_canary.py"

# Stub out the heavy app/sqlalchemy dependencies that monitor_canary.py
# imports at module level, so we can exercise the real latest_updates()
# logic without a live DB. sqlalchemy itself is real (func/desc/distinct
# are not used by the code path under test beyond being importable).
app_pkg = types.ModuleType("app")
app_core_pkg = types.ModuleType("app.core")
app_core_database = types.ModuleType("app.core.database")
app_core_database.SessionLocal = lambda: None
app_models_pkg = types.ModuleType("app.models")
app_models_models = types.ModuleType("app.models.models")


class _Col:
    def __eq__(self, other):
        return ("eq", self, other)


class Producto:
    id = _Col()
    categoria = _Col()


class Precio:
    id = _Col()
    fecha = _Col()
    producto_id = _Col()
    fuente = _Col()


app_models_models.Producto = Producto
app_models_models.Precio = Precio

sys.modules["app"] = app_pkg
sys.modules["app.core"] = app_core_pkg
sys.modules["app.core.database"] = app_core_database
sys.modules["app.models"] = app_models_pkg
sys.modules["app.models.models"] = app_models_models

import importlib.util

spec = importlib.util.spec_from_file_location("monitor_canary", SCRIPT_PATH)
monitor_canary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor_canary)

print("module file:", monitor_canary.__file__)
assert monitor_canary.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), \
    "module not loaded from snapshot!"


class FakeQuery:
    def __init__(self, rows):
        self._rows = rows

    def join(self, *a, **k):
        return self

    def group_by(self, *a, **k):
        return self

    def order_by(self, *a, **k):
        return self

    def all(self):
        return self._rows


class FakeDB:
    def query(self, *args, **kwargs):
        # One category whose latest price date is NULL (admitted real-world
        # case: a category/product row exists but has no dated price yet).
        return FakeQuery([("bebidas", None, 3)])


mon = object.__new__(monitor_canary.CANARYMonitor)
mon.db = FakeDB()

crashed_with_type_error = False
err = None
try:
    mon.latest_updates()
except TypeError as e:
    crashed_with_type_error = True
    err = e

print("crashed_with_type_error:", crashed_with_type_error, err)

assert not crashed_with_type_error, (
    f"latest_updates() crashed comparing days_ago='N/A' (str) < 7 (int) "
    f"when fecha is None, a case the code itself handles on line 118: {err}"
)
