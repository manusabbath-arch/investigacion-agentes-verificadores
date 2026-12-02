"""EXP-05 exploratory (seen before pre-registration): work-bench budget cap counts unknown cost as 0.

Contract (hermes-skills/benchmarks/work-bench/PRE-REGISTRO.md:101-102):
  "El acumulador lee `total_cost_usd` de `ejecuciones.jsonl` y corta antes del tope"
Repo-internal precedent (commit d073ed4, scripts/ronda.py): a missing/non-numeric cost is a
failed call, not a cost of 0.

This script fails (exit 1) while gastado() turns unknown costs into 0.0, which lets an
unbounded number of timed-out (but billed) runs pass the cap check.
"""
import os
import sys
import tempfile
from pathlib import Path

SNAP = Path(os.environ.get("TMPDIR", "/tmp")) / "exp05/snap/hermes-skills/benchmarks/work-bench"
sys.path.insert(0, str(SNAP))
import correr  # noqa: E402

print("imported:", correr.__file__)
assert correr.__file__.startswith(str(SNAP)), "snapshot shadowed by another install"

with tempfile.TemporaryDirectory() as d:
    log = Path(d) / "ejecuciones.jsonl"
    # One run with a known cost, then 20 runs that timed out after up to 1800 s each:
    # correr_agente_claude records them with "costo": None (correr.py:281).
    lines = ['{"costo": 0.40}'] + ['{"costo": null, "detalle": "timeout de 1800s"}'] * 20
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    usado = correr.gastado(log)
    print("gastado() =", usado, "with 20 runs of unknown cost")
    # With a cap of 0.50, the accumulator says 0.40 < 0.50 and keeps launching runs forever.
    assert usado is None or usado >= 0.50, (
        "unknown cost counted as 0: the cap check passes after 20 billed-but-unpriced runs")
