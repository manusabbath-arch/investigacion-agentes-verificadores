"""
Defect: loteria-uy/scripts/session_guard.py line 5 docstring states the script
"Detecta procesos de agente (claude/opencode/hermes) cuyo cwd == este repo."
but AGENTS (line 43) is ("claude", "opencode", "codex") -- "hermes" is never
matched. A parallel "hermes" session running in this repo's working directory
is therefore silently invisible to _running_agents()/cmd_check(), defeating
the documented purpose of the guard (catching a parallel agent session and
avoiding the data-loss scenario described in the docstring).
"""
import sys
import os
import importlib.util
from pathlib import Path

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/loteria-uy"
sys.path.insert(0, SNAP)

SCRIPT = Path(SNAP) / "scripts" / "session_guard.py"
spec = importlib.util.spec_from_file_location("session_guard", SCRIPT)
sg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sg)

print("module __file__:", sg.__file__)
assert sg.__file__.startswith(SNAP), "module shadowed by something outside the snapshot"

repo_abs = str(sg.REPO_ROOT.resolve())
FAKE_PID = "54321"

# Faithful stub of `ps -eo pid=,args=`: one "hermes" worker process whose cwd
# is this very repo -- the exact scenario the docstring says is detected.
fake_ps_output = f"{FAKE_PID} python3 -m hermes_agent_worker --task foo\n"


def fake_run(cmd, capture_output=True, text=True, timeout=None):
    class R:
        pass
    r = R()
    r.stdout = fake_ps_output
    return r


orig_readlink = os.readlink


def fake_readlink(path):
    if path == f"/proc/{FAKE_PID}/cwd":
        return repo_abs
    return orig_readlink(path)


sg.subprocess.run = fake_run
sg.os.readlink = fake_readlink

found = sg._running_agents()
print("found agents:", found)

assert found, (
    "session_guard.py:5 promises to detect 'procesos de agente "
    "(claude/opencode/hermes)' but a hermes-named process with cwd == repo "
    "was not reported by _running_agents() because AGENTS (line 43) omits "
    "'hermes' -- the guard cannot see a parallel Hermes session as documented"
)
