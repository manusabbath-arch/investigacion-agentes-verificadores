"""Repro: confirmar.formas() fails to produce the documented date forms when
`patron` is an anchored regex (e.g. "^2020-07-09$"), which is exactly the
shape `patron` has for tipo=="texto" questions (see the fallback branch's
`.strip("^\\b()")`, which assumes a leading "^" and other regex wrappers).

Contract (module docstring, mcp-uruguay/evals/confirmar.py:3-4):
    "en alguna de las formas en que se escribe: `49,84`, `1.101.296`,
    `09/07/2020`."
So for an ISO date question, formas() must include the dd/mm/yyyy form
(e.g. "09/07/2020") among the returned strings.

Bug: `re.fullmatch(r"(\\d{4})-(\\d{2})-(\\d{2})", pregunta["patron"])` is
matched against the RAW patron string, which still has its anchor
characters ("^" ... "$") literally in it. Since the digits regex has no
anchors of its own, re.fullmatch requires matching the ENTIRE string
including the literal "^" and "$" characters, which never matches an
all-digit regex -> `m` is None -> falls through to the generic fallback
`pregunta["patron"].strip("^\\b()").split("|")[0]`. That strip() set is
missing "$", so for "^2020-07-09$" it returns "2020-07-09$" verbatim
(with a literal trailing dollar sign) instead of a real date form like
"09/07/2020". That string will essentially never appear in any real
source page, so the question is wrongly reported as not confirmable
even when the correct date is present in the source text in the
documented format.
"""

import sys

SNAP_ROOT = "/home/mamba/.hermes/cache/scratch/exp05/snap/mcp-uruguay/evals"
sys.path.insert(0, SNAP_ROOT)

import confirmar  # noqa: E402

print("confirmar.__file__ =", confirmar.__file__)
assert confirmar.__file__.startswith(
    "/home/mamba/.hermes/cache/scratch/exp05/snap/"
), "module did not load from snapshot"

# A tipo=='texto' question with an ISO date, patron given as an anchored
# regex -- exactly how the fallback branch's strip("^\\b()") implies
# patrones are normally shaped (anchors + escapes).
pregunta = {
    "id": "fecha-ejemplo",
    "tipo": "texto",
    "patron": "^2020-07-09$",
}

formas = confirmar.formas(pregunta)
print("formas() returned:", formas)

# Contractual requirement: the dd/mm/yyyy form must be present (it is the
# literal example given in the module docstring).
assert "09/07/2020" in formas, (
    f"documented date form '09/07/2020' missing from formas() output {formas!r}; "
    "the anchored patron leaked into the result instead of being parsed as a date"
)

# Further: aparece() must therefore be able to find a source page that
# literally contains the official date format "09/07/2020".
texto_fuente = "el valor se publico el 09/07/2020 segun el informe oficial"
encontrada = any(confirmar.aparece(f, texto_fuente) for f in formas)
assert encontrada, (
    "none of the forms produced by formas() match a source that literally "
    "contains the documented date format '09/07/2020'"
)

print("OK - no bug (unexpected)")
