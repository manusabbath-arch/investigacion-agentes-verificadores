import sys, json
from pathlib import Path

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/cuantocuestauruguay"
sys.path.insert(0, SNAP + "/scripts")
import arch002_daily_report as m
print("module __file__:", m.__file__)
assert m.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), m.__file__

# Stub the shadow log file exactly where the code looks for it.
log_dir = Path(m.__file__).parent.parent / "backend" / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "shadow_logs.jsonl"
entry = {"timestamp": "2026-12-01T10:00:00.000Z", "etl_name": "combustibles",
         "v1_error": False, "v2_error": False, "mismatches": 0}
log_file.write_text(json.dumps(entry) + "\n", encoding="utf-8")

# Contract (docstring): parse_shadow_logs() "Parse shadow_logs.jsonl and extract metrics".
# A recent entry must be counted, not crash.
try:
    metrics = m.parse_shadow_logs()
except TypeError as e:
    raise AssertionError(f"parse_shadow_logs crashed with TypeError: {e}")
assert metrics is not None, "no metrics returned"
assert metrics["total_runs"] == 1, metrics
print("OK total_runs =", metrics["total_runs"])
