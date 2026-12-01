# Recibo de revisión: 1a7db46 (variantes UYVerify F2: 9 skill-variantes + compuerta)

veredicto: cambios
autor_modelo: gpt-5.6-terra
revisor_modelo: claude-sonnet-5-5
arreglado-en: ce4f0a71074e1464136c56e26b9e39cbe2b1d535

## Qué se revisó

Revisión independiente de solo lectura (Read/Glob/Grep, sin shell, 94 s) sobre el
commit 1a7db46: las nueve variantes de skills del experimento UYVerify F2 bajo
`evals/runs/2026-11-30-uyverify-f2/variantes/`, la compuerta `gate.py` y su salida.
Muestreo profundo de tres variantes (una por forma), lectura de `gate.py` completa,
búsqueda de tres textos del original de d-m-g en todas las variantes, y de los
scripts nuevos de las formas ejecutables.

## Hallazgos (el veredicto «cambios» viene de acá)

1. **Bloqueante — la variante minimalista de designing-mechanical-guards perdió
   contenido y su cuerpo lo niega**: `SKILL.md:36` afirma que
   `references/orientacion-completa-original.md` «contiene textualmente el cuerpo
   original completo»; ese archivo es el cuerpo de la variante FOCUS (conserva su
   comentario «Diferencia FOCUS respecto de A5» en la línea 246), remite a siete
   referencias inexistentes en esa carpeta (hook-command, consumer-denominator,
   compile-and-consumer, ci-and-free-text, baseline-sealing-and-paths,
   blocked-fix-and-invocation, support-files) y textos del original («cheapest
   unblock», «## Support files») no aparecen en ningún archivo del brazo.
   Verificado de forma independiente por el orquestador (grep) antes de corregir.
2. **Bloqueante — `gate.py` no detectaba esa pérdida**: el umbral de 95 % sobre el
   total de la carpeta se compensa con archivos nuevos (pasó por 170 palabras) y el
   control de archivos solo miraba nombres, no contenido.
3. La compuerta no corría `validate_skills.py` ni el punto 3 de la Etapa 1 del
   pre-registro (anclas literales derivables); los topes de palabras de FOCUS y
   EJECUTABLE no estaban pre-registrados.
4. Menores: CRITICAS-KEPT vacía pasaba; las críticas se buscaban con frontmatter
   incluido; la lista de críticas es autodefinida; `check_guard.py` es heurística
   de expresiones regulares.

## Qué se arregló (ce4f0a7)

- La compuerta ahora exige: toda cita local `references/x.md` resuelta en la
  carpeta de la variante (las citas calificadas `otra-skill/references/x.md` del
  tap no cuentan), piso de palabras por archivo de referencia original (los
  archivos nuevos ya no compensan texto borrado), CRITICAS-KEPT no vacía, y las
  críticas se buscan en el cuerpo sin frontmatter.
- Re-corrida sobre las nueve: **8/9 vivas; minimalista-d-m-g MUERTA** por sus siete
  referencias citadas inexistentes — el mismo brazo inválido del hallazgo 1.
- `LECTURA.md` declara las celdas minimalista-d-m-g inválidas (no cuentan como
  evidencia de compresión), las desviaciones que quedan (topes de palabras
  no pre-registrados, ancla literal sin implementar, lista de críticas autodefinida,
  heurística de check_guard) y esta revisión completa.
- El brazo muerto NO se reescribió para pasar: el pre-registro lo prohíbe.

## Lo que este recibo no afirma

- El revisor no ejecutó pytest, `gate.py`, los budgets, `validate_skills.py` ni
  git; tomó `gate.json` como registro, no como verificación propia.
- No vio el diff de 1a7db46: revisó el árbol posterior al commit de resultados.
- No comparó frontmatter ni líneas críticas de las otras seis variantes; la
  completitud de los «originales movidos» de las otras dos skills se apoya en
  muestras y totales, no en comparación byte a byte.
- De los scripts nuevos leyó `check_guard.py`, `check_scheduler.py` y
  `test_new_checks.py`; no evaluó cobertura de los demás.
- No revisó los resultados de la Etapa 2, tablas, costos ni criterios.
- El id del modelo autor lo determinó el orquestador (`~/.codex/config.toml`),
  no el revisor.
