#!/usr/bin/env python3
"""Compuerta determinista de UYVerify F2 (Etapa 1 del pre-registro).

Por cada variante en variantes/<forma>/<skill>/ verifica:
  1. palabras del cuerpo contra el objetivo de su forma
  2. frontmatter identico al original (description incluida: no se toca)
  3. pytest sobre los scripts que envia la variante
  4. cada linea de CRITICAS-KEPT.md presente verbatim en el cuerpo
  5. size_budget y description_budget apuntando a la carpeta de la forma

Un brazo que no pasa la compuerta esta muerto y se reporta como tal, sin discusion
y sin gastar un dolar de la Etapa 2.

Uso:  uv run --no-project python evals/runs/2026-11-30-uyverify-f2/gate.py
Salida: evals/runs/2026-11-30-uyverify-f2/resultados/gate.json
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
RUN = Path(__file__).resolve().parent
VARIANTES = RUN / "variantes"
RESULTADOS = RUN / "resultados"

SKILLS = [
    "unattended-run-verification",
    "designing-mechanical-guards",
    "answer-evals-anchored-to-source",
]
FORMAS = ["focus", "minimalista", "ejecutable"]
OBJETIVO = {"focus": 4000, "minimalista": 1000, "ejecutable": 2500}
# La skill mas chica tiene un techo propio para FOCUS (no tiene 4000 palabras que cortar).
OBJETIVO_POR_SKILL = {("focus", "answer-evals-anchored-to-source"): 1400}


def frontmatter(texto: str) -> str:
    m = re.match(r"\A---\n(.*?)\n---\n", texto, re.S)
    return m.group(1) if m else ""


def plano(texto: str) -> str:
    return re.sub(r"\s+", " ", texto)


def correr(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, timeout=600)


def revisar_variante(forma: str, skill: str) -> dict:
    carpeta = VARIANTES / forma / skill
    fila: dict = {"forma": forma, "skill": skill}
    if not carpeta.is_dir():
        fila["veredicto"] = "MUERTA: no existe la carpeta"
        return fila
    cuerpo = (carpeta / "SKILL.md").read_text(encoding="utf-8")
    original = (RAIZ / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    motivos: list[str] = []

    # 1. palabras contra el objetivo de la forma
    objetivo = OBJETIVO_POR_SKILL.get((forma, skill), OBJETIVO[forma])
    n = len(cuerpo.split())
    fila["palabras"] = n
    fila["objetivo_palabras"] = objetivo
    if n > objetivo:
        motivos.append(f"palabras: {n} > {objetivo}")

    # 2. frontmatter identico (description incluida)
    if frontmatter(cuerpo) != frontmatter(original):
        motivos.append("frontmatter distinto al original")

    # 3. pytest de los scripts que envia
    ruta_tests = carpeta / "scripts" / "tests"
    if ruta_tests.is_dir():
        r = correr(["uv", "run", "--no-project", "--with", "pytest", "python", "-m", "pytest", "-q", str(ruta_tests)])
        fila["pytest_exit"] = r.returncode
        if r.returncode != 0:
            cola = (r.stdout or "").strip().splitlines() or (r.stderr or "").strip().splitlines()
            fila["pytest_tail"] = cola[-3:]
            motivos.append(f"pytest de scripts: exit {r.returncode}")
    else:
        fila["pytest_exit"] = None

    # 4. criticas verbatim (el autorreporte de CRITICAS-KEPT.md se verifica, no se cree)
    kept = carpeta / "CRITICAS-KEPT.md"
    if not kept.is_file():
        motivos.append("sin CRITICAS-KEPT.md")
        fila["criticas"] = "sin archivo"
    elif not kept.read_text(encoding="utf-8").strip():
        motivos.append("CRITICAS-KEPT.md vacio")
        fila["criticas"] = "vacio"
    else:
        # el cuerpo sin frontmatter: las criticas van al cuerpo, no al frontmatter
        cuerpo_sin_fm = re.sub(r"\A---\n.*?\n---\n", "", cuerpo, count=1, flags=re.S)
        cuerpo_plano = plano(cuerpo_sin_fm)
        faltan = [
            linea.strip()[:70]
            for linea in kept.read_text(encoding="utf-8").splitlines()
            if linea.strip() and plano(linea.strip()) not in cuerpo_plano
        ]
        fila["criticas_faltan"] = faltan
        if faltan:
            motivos.append(f"criticas ausentes del cuerpo: {len(faltan)}")

    # 5. budgets apuntando a la carpeta de la forma
    r = correr(["uv", "run", "--no-project", "python", "scripts/size_budget.py", "--skills", str(VARIANTES / forma)])
    fila["size_budget_exit"] = r.returncode
    if r.returncode != 0:
        motivos.append("size_budget rojo")
    r2 = correr(
        ["uv", "run", "--no-project", "python", "scripts/description_budget.py", "--skills", str(VARIANTES / forma)]
    )
    fila["description_budget_exit"] = r2.returncode
    if r2.returncode != 0:
        motivos.append("description_budget rojo")

    # 6. nada se borra: todo archivo original (salvo evals/) sigue en la variante,
    #    el total de palabras de la carpeta no se evaporó (mover no es borrar) y
    #    cada referencia original conserva su contenido (piso por archivo, para
    #    que los archivos nuevos no compensen texto borrado), y toda referencia
    #    citada en los .md de la variante existe (regla de validate_skills que
    #    atrapó al stub del tap y a la revisión 1a7db46 no le hubiera hecho falta)
    orig_dir = RAIZ / "skills" / skill
    faltan_archivos = [
        str(p.relative_to(orig_dir))
        for p in orig_dir.rglob("*")
        if p.is_file()
        and "evals/" not in p.relative_to(orig_dir).as_posix()
        and "__pycache__" not in p.parts
        and not (carpeta / p.relative_to(orig_dir)).is_file()
    ]
    fila["archivos_origen_faltan"] = faltan_archivos[:8]
    if faltan_archivos:
        motivos.append(f"archivos originales ausentes: {len(faltan_archivos)}")

    refs_rotas = []
    for md in carpeta.rglob("*.md"):
        # filtro sobre el path RELATIVO: la variante vive bajo evals/runs/ del repo
        # y el path absoluto siempre contiene "evals"
        rel = md.relative_to(carpeta)
        if "__pycache__" in rel.parts or "evals" in rel.parts:
            continue
        texto = md.read_text(encoding="utf-8")
        # cita LOCAL: `references/x.md` sin prefijo de skill. Una cita calificada
        # (`otra-skill/references/x.md`) apunta a otra skill del tap y no es
        # pecado de la variante (doctrina del tap: calificar con su nombre).
        for cita in re.findall(r"(?<![A-Za-z0-9_.-]/)references/([A-Za-z0-9._-]+\.md)", texto):
            if not (carpeta / "references" / cita).is_file():
                refs_rotas.append(f"{md.relative_to(carpeta)} -> {cita}")
    fila["referencias_rotas"] = refs_rotas[:8]
    if refs_rotas:
        motivos.append(f"referencias citadas inexistentes: {len(refs_rotas)}")

    pisos_rotos = []
    for ref_orig in (orig_dir / "references").glob("*.md"):
        ref_var = carpeta / "references" / ref_orig.name
        if ref_var.is_file():
            n_orig = len(ref_orig.read_text(encoding="utf-8").split())
            n_var = len(ref_var.read_text(encoding="utf-8").split())
            if n_var < n_orig * 0.95:
                pisos_rotos.append(f"{ref_orig.name}: {n_var} < 95% de {n_orig}")
    fila["referencias_recortadas"] = pisos_rotos[:8]
    if pisos_rotos:
        motivos.append(f"referencias originales recortadas: {len(pisos_rotos)}")

    def _palabras_dir(d: Path) -> int:
        return sum(len(p.read_text(encoding="utf-8").split()) for p in d.rglob("*.md") if p.is_file())

    total_variante = _palabras_dir(carpeta)
    total_origen = _palabras_dir(orig_dir)
    fila["palabras_carpeta"] = total_variante
    fila["palabras_carpeta_origen"] = total_origen
    if total_variante < total_origen * 0.95:
        motivos.append(f"total carpeta: {total_variante} < 95% del original ({total_origen})")

    fila["veredicto"] = "MUERTA: " + "; ".join(motivos) if motivos else "VIVA"
    return fila


def main() -> int:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    filas = [revisar_variante(forma, skill) for forma in FORMAS for skill in SKILLS]
    (RESULTADOS / "gate.json").write_text(
        json.dumps(filas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    vivas = sum(1 for f in filas if f["veredicto"] == "VIVA")
    for f in filas:
        print(f"{f['forma']:12} {f['skill']:32} {f['veredicto']}")
    print(f"---\nvivas: {vivas}/{len(filas)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
