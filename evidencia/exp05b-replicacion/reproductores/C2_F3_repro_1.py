#!/usr/bin/env python3
# Repro: uydatos.ina.observaciones() rejects rows that are legitimately
# inside the requested window because its internal UTC validation window
# does not account for the -03:00 (Uruguay) offset baked into the request URL.
import sys
import csv
import io
from datetime import date, timedelta
from pathlib import Path

SNAP_SRC = "/home/mamba/.hermes/cache/scratch/exp05/snap/uy-datos-abiertos/src"
sys.path.insert(0, SNAP_SRC)

import uydatos.ina as ina

print("ina module file:", ina.__file__)
assert ina.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), \
    "snapshot not actually loaded -- path shadowed"

# Contract (uydatos/ina.py:117-129, url_observaciones docstring, and
# observaciones() docstring lines 207-216):
#   "`desde` y `hasta` son dias locales de Uruguay: van al API con el offset
#   -03:00 y la respuesta vuelve con instantes en Z."
# The URL requested is:
#   timestart = desde 00:00:00 -03:00  == (desde + 3h) UTC
#   timeend   = hasta 23:59:59 -03:00  == (hasta day+1, 02:59:59) UTC
# So a row with timestart/timeend at (hasta+1 day) 01:00:00Z is INSIDE the
# actually-requested window and is exactly the kind of row the real API
# would legitimately return for this request (per the docstring's own
# description of the -03:00 offset).
desde = date(2026, 1, 1)
hasta = date(2026, 1, 2)

# This instant is (hasta + 1 day) 01:00:00 UTC, i.e. hasta day 22:00 local
# Uruguay time (-03:00) -- squarely inside "hasta 23:59:59 -03:00" window.
ts = (hasta + timedelta(days=1)).isoformat() + "T01:00:00.000Z"

rows = [
    dict(
        id="1",
        tipo="puntual",
        series_id="79",
        timestart=ts,
        timeend=ts,
        nombre="upsertObservacionesPuntual",
        descripcion="",
        unit_id="",
        timeupdate=ts,
        valor="5.00",
    )
]

buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=ina.COLUMNAS)
w.writeheader()
for r in rows:
    w.writerow(r)

crudo_path = Path("/home/mamba/.hermes/cache/scratch/exp05/C2/F3/_ina_fixture.csv")
crudo_path.write_text(buf.getvalue(), encoding="utf-8")

try:
    filas = ina.observaciones(79, desde, hasta, crudo=crudo_path)
    print("UNEXPECTED SUCCESS:", filas)
    raised = False
except ina.InaInvalido as e:
    print("Got InaInvalido (the bug):", e)
    raised = True

# Contractual expectation: a row inside the actually-requested -03:00 window
# must NOT be rejected as "fuera del rango pedido". The current
# implementation's UTC-naive desde_dt/hasta_dt (ina.py:228-229) causes it
# to wrongly reject this legitimate row.
assert not raised, (
    "BUG: uydatos.ina.observaciones() rejected a row that falls inside the "
    "actually-requested -03:00 local window (desde/hasta are documented as "
    "Uruguay-local days with the request sent at that offset), because its "
    "internal validation window (ina.py:228-229) uses naive UTC day "
    "boundaries instead of the -03:00-shifted window it just built the URL "
    "with (ina.py:124-129)."
)
