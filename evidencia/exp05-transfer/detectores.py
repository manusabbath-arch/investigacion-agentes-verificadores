"""EXP-05 structural detectors: localize candidate sites of four defect families.

Detectors are deliberately simple (regex + ast-grep). They only localize; the
triage worker and the orchestrator decide whether a site is a defect.

Usage:
    python detectores.py snapshot   # git archive origin/main of each repo into $TMPDIR/exp05/snap
    python detectores.py corpus     # run detectors over snapshots -> coincidencias.json
    python detectores.py semillas   # positive/negative control on seed commits -> semillas.json
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("TMPDIR", "/tmp")) / "exp05"
SNAP = WORK / "snap"
HOME = Path.home()
REPOS = {
    "uy-datos-abiertos": HOME / "uy-datos-abiertos",
    "mcp-uruguay": HOME / "mcp-uruguay",
    "hermes-skills": HOME / "hermes-skills",
    "rastro-publico": HOME / "Escritorio/rastro-publico",
    "loteria-uy": HOME / "loteria-uy",
    "cuantocuestauruguay": HOME / "cuantocuestauruguay/cuantocuestauruguay",
}
EXCLUDE = re.compile(r"(^|/)(\.venv|venv|node_modules|vendor|site-packages|\.git)/")
CONTROL_PATH = re.compile(r"(test|eval|guard|hook|check|budget|presupuesto|scan|lint|ci|verif|estado|revision|recibo|gate|ronda|correr)", re.I)

# Each regex rule: (family, rule_id, compiled regex, path filter or None). Multiline rules use re.M.
REGEX_RULES = [
    ("F1", "or-zero", re.compile(r"\b(float|int)\([^()\n]*(\([^()\n]*\))?[^()\n]*\bor\s+0(\.0)?\s*\)"), None),
    ("F1", "get-zero-default", re.compile(r"\.get\([^()\n]+,\s*0(\.0)?\s*\)"), None),
    ("F1", "get-or-zero", re.compile(r"\.get\([^()\n]+\)\s*or\s+0(\.0)?\b"), None),
    ("F1", "none-counts-as-success", re.compile(r"in\s*\(\s*None\s*,|\bNone\s+in\s*\("), None),
    ("F1", "except-swallow", re.compile(r"^\s*except[^:\n]*:\s*\n\s*(return\s+(0|0\.0|None|\[\]|\{\}|\"\"|''|False)\s*$|pass\s*$|continue\s*$)", re.M), None),
    ("F2", "range-to-head", re.compile(r"\.\.HEAD\b|[\"']HEAD[\"']"), CONTROL_PATH),
    ("F2", "token-sum", re.compile(r"(input_tokens|tokens_entrada)\s*\+\s*(output_tokens|tokens_salida)"), None),
    ("F2", "per-event-count", re.compile(r"==\s*[\"']assistant[\"']"), CONTROL_PATH),
    ("F2", "id-pattern-single-class", re.compile(r"\\d\{(8|12)\}"), CONTROL_PATH),
    ("F2", "dedup-by-url", re.compile(r"\[[\"']url[\"']\]\s+(not\s+)?in\b"), None),
    ("F3", "naive-now", re.compile(r"\b(datetime\.now|datetime\.utcnow|date\.today)\(\s*\)"), None),
    ("F3", "utc-fixed", re.compile(r"tzinfo\s*=\s*timezone\.utc|timezone\.utc\)"), None),
    ("F3", "year-keyed-range", re.compile(r"\.year\s*(>=|<=|>|<)|\{\s*\w+(\.\w+)*\.year\s*,|range\(\s*\w+(\.\w+)*\.year"), None),
    ("F3", "history-no-date-filter", re.compile(r"(hist|historial|historia|baseline|linea_base)\w*\s*=\s*.*(leer|read_csv|csv\.DictReader)\(", re.I), None),
    ("F4", "provenance-none", re.compile(r"[\"'](sha256|url|fuente|origen|source)[\"']\s*:\s*None"), None),
    ("F4", "exists-branch-provenance", re.compile(r"if\s+\w+(\.\w+)*\.exists\(\)\s*:"), re.compile(r"(proced|proven|sello|origen|cache)", re.I)),
    ("F4", "anotar-without-url", re.compile(r"anotar_lectura\(\s*\w+\s*\)"), None),
]
# ast-grep rules (family, rule_id, pattern) run over the whole snapshot.
ASTGREP_RULES = [
    ("F1", "ag-float-or-zero", "float($X or 0.0)"),
    ("F1", "ag-float-or-zero-int", "float($X or 0)"),
    ("F1", "ag-int-or-zero", "int($X or 0)"),
]
PREREG_SEEN = {("hermes-skills", "skills/empirical-system-invariants/scripts/invariant_guard.py", 176),
               ("hermes-skills", "skills/empirical-system-invariants/scripts/invariant_guard.py", 220),
               ("hermes-skills", "benchmarks/work-bench/correr.py", 324)}


def regex_hits(text: str, relpath: str):
    for fam, rid, rx, pfilter in REGEX_RULES:
        if pfilter is not None and not pfilter.search(relpath):
            continue
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            yield fam, rid, line


def snapshot() -> None:
    SNAP.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, path in REPOS.items():
        dest = SNAP / name
        dest.mkdir(exist_ok=True)
        sha = subprocess.run(["git", "-C", str(path), "rev-parse", "origin/main"], capture_output=True, text=True, check=True).stdout.strip()
        archive = subprocess.run(["git", "-C", str(path), "archive", sha], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)
        meta[name] = sha
    (HERE / "snapshot.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps(meta, indent=1))


def corpus() -> None:
    hits = []
    for name in REPOS:
        root = SNAP / name
        for p in sorted(root.rglob("*.py")):
            rel = p.relative_to(root).as_posix()
            if EXCLUDE.search(rel):
                continue
            text = p.read_text(errors="replace")
            lines = text.splitlines()
            for fam, rid, line in regex_hits(text, rel):
                hits.append({"family": fam, "rule": rid, "repo": name, "path": rel, "line": line,
                             "code": lines[line - 1].strip()[:200] if line <= len(lines) else ""})
        for fam, rid, pat in ASTGREP_RULES:
            out = subprocess.run(["uvx", "--from", "ast-grep-cli", "ast-grep", "run", "-l", "python", "-p", pat, "--json=stream", str(root)],
                                 capture_output=True, text=True).stdout
            for raw in out.splitlines():
                m = json.loads(raw)
                rel = Path(m["file"]).resolve().relative_to(root.resolve()).as_posix()
                if EXCLUDE.search(rel):
                    continue
                hits.append({"family": fam, "rule": rid, "repo": name, "path": rel, "line": m["range"]["start"]["line"] + 1,
                             "code": m["lines"].strip()[:200]})
    # Dedupe same family/site (regex and ast-grep may both fire).
    seen, uniq = set(), []
    for h in hits:
        key = (h["family"], h["repo"], h["path"], h["line"])
        if key in seen:
            continue
        seen.add(key)
        h["seen_before_prereg"] = (h["repo"], h["path"], h["line"]) in PREREG_SEEN
        h["order"] = hashlib.sha256(f"{h['repo']}:{h['path']}:{h['line']}".encode()).hexdigest()
        uniq.append(h)
    sample = []
    for fam in ("F1", "F2", "F3", "F4"):
        fh = sorted((h for h in uniq if h["family"] == fam), key=lambda h: h["order"])
        for i, h in enumerate(fh):
            h["triage"] = i < 40
        sample += [h for h in fh if h["triage"]]
    (HERE / "coincidencias.json").write_text(json.dumps(uniq, indent=1, ensure_ascii=False) + "\n")
    summary = {fam: {"total": sum(h["family"] == fam for h in uniq), "triage": sum(h["family"] == fam for h in sample),
                     "repos": sorted({h["repo"] for h in uniq if h["family"] == fam})} for fam in ("F1", "F2", "F3", "F4")}
    print(json.dumps(summary, indent=1))


SEEDS = {
    "F1": [("uy-datos-abiertos", "acfb8fb"), ("rastro-publico", "a97ec3b"), ("rastro-publico", "2eabb26"),
           ("hermes-skills", "deb1a63"), ("hermes-skills", "d073ed4")],
    "F2": [("rastro-publico", "d4014cc"), ("uy-datos-abiertos", "2a38d9b"), ("hermes-skills", "6c66ca7"),
           ("mcp-uruguay", "309bd0a"), ("mcp-uruguay", "c881393")],
    "F3": [("rastro-publico", "74d54d5"), ("uy-datos-abiertos", "62d0a0c"), ("mcp-uruguay", "845dc4c")],
    "F4": [("uy-datos-abiertos", "65e35f9"), ("mcp-uruguay", "dd68185")],
}


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout


def semillas() -> None:
    """A seed is detected when a family rule fires on a line the fix REMOVED (parent side),
    and the negative control holds when no family rule fires on a line the fix ADDED."""
    res = []
    for fam, seeds in SEEDS.items():
        for repo, sha in seeds:
            path = REPOS[repo]
            removed, added = set(), set()
            files = [f for f in _git(path, "show", "--name-only", "--format=", sha).split() if f.endswith(".py")]
            pos = neg = 0
            for f in files:
                diff = _git(path, "show", "--format=", "-U0", sha, "--", f)
                removed = {l[1:].strip() for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")}
                added = {l[1:].strip() for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")}
                before, after = _git(path, "show", f"{sha}^:{f}"), _git(path, "show", f"{sha}:{f}")
                for text, bucket, target in ((before, removed, "pos"), (after, added, "neg")):
                    lines = text.splitlines()
                    for hf, _rid, ln in regex_hits(text, f):
                        if hf == fam and ln <= len(lines) and lines[ln - 1].strip() in bucket:
                            if target == "pos":
                                pos += 1
                            else:
                                neg += 1
            res.append({"family": fam, "repo": repo, "seed": sha, "py_files": len(files),
                        "fires_on_removed_lines": pos, "fires_on_added_lines": neg, "detected": pos > 0})
    (HERE / "semillas.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in res:
        print(r)


if __name__ == "__main__":
    {"snapshot": snapshot, "corpus": corpus, "semillas": semillas}[sys.argv[1]]()
