import sys
import types
import datetime as _dt

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/loteria-uy"
sys.path.insert(0, SNAP + "/scripts")
sys.path.insert(0, SNAP)

# Stub dotenv (external dep, network-free here)
_dotenv = types.ModuleType("dotenv")
_dotenv.load_dotenv = lambda *a, **k: None
sys.modules["dotenv"] = _dotenv

# Stub the network scraper app.scrapers.dnlo_calendar (faithful to the real interface)
_app = types.ModuleType("app")
_app.__path__ = []
_scrapers = types.ModuleType("app.scrapers")
_scrapers.__path__ = []
_dnlo = types.ModuleType("app.scrapers.dnlo_calendar")
_dnlo.get_no_draw_dates_with_source = lambda year, month: {
    "provider": "official_pdf",
    "dates": [],
    "error": None,
    "cache_available": True,
}
_app.scrapers = _scrapers
_scrapers.dnlo_calendar = _dnlo
sys.modules["app"] = _app
sys.modules["app.scrapers"] = _scrapers
sys.modules["app.scrapers.dnlo_calendar"] = _dnlo

import validate_calendar_operational as mod

print("__file__:", mod.__file__)
assert mod.__file__.startswith("/home/mamba/.hermes/cache/scratch/exp05/snap/"), mod.__file__

# Freeze "now" to 2026-01-31. Contract: check_current_month() checks "current and next
# month" (docstring line 85 / CLI help). The correct next month after January is February,
# but the code advances by +30 days, which lands on 2026-03-02 and skips February.
class FakeNow(_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 1, 31, 12, 0, 0, tzinfo=tz)


mod.datetime = FakeNow
mod.log_check = lambda *a, **k: None  # avoid writing report files

results = mod.check_current_month()
months = sorted(results.keys())
print("months checked:", months)
assert "2026-02" in results, (
    f"current-and-next month from 2026-01-31 should include February, got {months}"
)
