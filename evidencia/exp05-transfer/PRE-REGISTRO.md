# EXP-05 — Cross-Repository Defect Transfer: pre-registro

Fijado el 01/12/2026 antes de correr los detectores sobre el corpus y antes de
cualquier triage. Una excepción declarada: al probar que ast-grep funcionaba
se corrió una sola consulta (`float($X or 0.0)`), que mostró 3 coincidencias en
hermes-skills. Por eso esa consulta y esos 3 sitios se reportan aparte, como
"vistos antes del pre-registro".

## Pregunta

¿Los patrones abstractos extraídos de defectos ya corregidos (EXP-04) permiten
encontrar defectos genuinos en otros lugares, mejor que una auditoría sin el
patrón sobre exactamente los mismos archivos?

## Semillas (EXP-04, familias con ocurrencias en ≥2 repos)

| Familia | Semillas |
|---|---|
| F1 AUSENTE-COMO-OK | acfb8fb, a97ec3b, 2eabb26, deb1a63, d073ed4 |
| F2 CONTROL-INCOMPLETO | d4014cc, 2a38d9b, 6c66ca7, 309bd0a, c881393 |
| F3 FECHAS | 74d54d5, 62d0a0c, 845dc4c |
| F4 PROCEDENCIA | 65e35f9, dd68185 |

## Corpus

Snapshot `git archive origin/main` de: uy-datos-abiertos, mcp-uruguay,
hermes-skills, rastro-publico, loteria-uy, cuantocuestauruguay. Se analiza el
estado publicado, no las ramas locales. Archivos `*.py`, sin `.venv`. Los
árboles quedan en un directorio temporal y los repos no se tocan.

## Brazo T (guiado por patrón)

1. Detectores estructurales por familia (`detectores.py`: ast-grep vía
   `uvx --from ast-grep-cli` más regex), fijados en este commit.
2. Validación de cada detector sobre las semillas: debe marcar el sitio en el
   árbol PADRE de al menos una semilla (control positivo) y no marcarlo en el
   árbol del FIX (control negativo). Si un detector no reconoce ninguna de sus
   propias semillas, se reporta y la familia sigue solo con lo que detecte.
3. Si una familia tiene más de 40 coincidencias en el corpus, se triagean 40,
   elegidas ordenando por `sha256(repo:path:line)`.
4. Triage: un worker por familia, que recibe la descripción del patrón, los
   diffs de las semillas y la lista de coincidencias. Por cada coincidencia
   decide DEFECTO_CANDIDATO / NO_APLICA, y por cada candidato entrega un test
   reproductor más la cita del contrato (docstring, README, test existente,
   mensaje de error o regla del dominio).

## Brazo C (control, sin patrón)

Un worker por familia, mismo modelo (ruta `coder`) y mismo tope de llamadas
que el de T en esa familia. Recibe exactamente los mismos archivos que tocaron
las coincidencias de T, pero sin el catálogo, sin las semillas y sin las líneas
marcadas. El encargo es una auditoría de defectos genérica con la misma
exigencia de reproductor y contrato.

Esto aísla el valor del CONOCIMIENTO del patrón con la localización
controlada: los dos brazos miran los mismos archivos.

## Confirmación (la hace el orquestador, igual para ambos brazos y a ciegas
## respecto del brazo cuando sea posible)

- `CONFIRMADO`: el test reproductor falla sobre el snapshot (importando desde
  el snapshot, con `PYTHONPATH` explícito) Y el contrato citado existe y dice
  lo que el reporte afirma.
- `RECHAZADO_CONTRATO`: el test falla, pero el "contrato" es un requisito
  imaginado.
- `RECHAZADO_REPRO`: el test no falla o no corre.
- `DUPLICADO`: el mismo defecto ya reportado por el otro brazo o en la misma
  familia. Se cuenta para ambos brazos si los dos lo encontraron.

## Métricas

- Por familia: coincidencias, coincidencias triageadas, candidatos, confirmados.
- Por brazo: confirmados, rechazados, precisión = confirmados / reportados.
- Recall de los detectores sobre semillas (positivo/negativo).
- Llamadas a modelo y tiempo de pared por brazo.

## Criterios

- Éxito mínimo del brazo T: ≥1 defecto CONFIRMADO en un sitio distinto al de
  su semilla.
- Comparación T vs C: descriptiva (n chico). T "aporta" solo si encuentra
  confirmados que C no encontró. Si C encuentra lo mismo o más, el resultado
  es que el patrón no aporta sobre una auditoría localizada: es válido y se
  reporta así.

## Restricciones

Solo lectura en los repos fuente. Los reproductores viven en el directorio
temporal y, los confirmados, en `evidencia/exp05-transfer/reproductores/`
de este repo. No se corrige código fuente en este experimento. Tope de 5 USD
en llamadas a modelo; el costo por llamada de la ruta no se mide y se
reportan llamadas y tiempo.
