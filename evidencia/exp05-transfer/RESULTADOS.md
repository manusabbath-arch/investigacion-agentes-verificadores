# EXP-05 — Resultados

Protocolo: `PRE-REGISTRO.md` (commit 1f7ecc2). Detectores congelados en el mismo
commit; salidas en 3cb48ac (`semillas.json`, `coincidencias.json`,
`snapshot.json`). Reproductores en `reproductores/`.

## 1. Detectores

- Recall sobre las semillas: **9 de 15** se detectan (marcan una línea que el
  fix borró). Por familia: F1 3/5, F2 2/5, F3 2/3, F4 2/2. No detectan la
  semántica: `acfb8fb`, `2eabb26`, `2a38d9b`, `309bd0a`, `c881393` y
  `74d54d5` no tienen una forma sintáctica reconocible.
- El control negativo no es limpio: en 5 semillas el detector también marca
  líneas que AGREGÓ el fix (p. ej. 11 en `6c66ca7`, porque `HEAD` sigue en el
  código corregido). Los detectores localizan; no distinguen el código
  correcto del defectuoso.
- Corpus (origin/main de 6 repos): 685 coincidencias (F1 405, F2 59, F3 206,
  F4 15). Se triagearon 135 (40/40/40/15).

## 2. Resultado por brazo (confirmación hecha por el orquestador)

| Brazo | Reportados | CONFIRMADO | RECHAZADO | Llamadas API (harness) | Pared |
|---|---:|---:|---:|---:|---:|
| T (guiado por patrón) | 2 | **2** | 0 | 50 | 16,8 min |
| C (auditoría sin patrón, mismos archivos) | 4 | **3** | 1 | 60 | 25,7 min |

Por familia (T / C confirmados): F1 1 / 2 · F2 0 / 0 · F3 1 / 1 · F4 0 / 0.

**Solapamiento: 0.** Ningún defecto lo encontraron los dos brazos. C tenía
los archivos de los dos hallazgos de T y no los vio; T tenía los archivos de
los tres de C y tampoco los vio.

### Confirmados del brazo T

1. **hermes-skills `benchmarks/work-bench/medir.py:70`** (F1, transferencia
   dentro del repo desde `d073ed4`). `sum(f.get("costo") or 0 ...)` publica
   como 0 USD las corridas sin costo reportado. Contrato: el comentario de la
   línea 69, «El gasto es la plata que salió». Causa raíz compartida con el
   hallazgo exploratorio: `correr.py:290` no valida `total_cost_usd`.
2. **cuantocuestauruguay `scripts/arch002_daily_report.py:43`** (F3,
   transferencia a un repo que no estaba en EXP-04). El corte se arma con
   `datetime.utcnow()` (sin zona) y se compara contra una fecha con zona (el
   código mismo reescribe `Z` → `+00:00`): da `TypeError` en la primera
   entrada. Impacto bajo: en origin/main ningún código escribe
   `shadow_logs.jsonl`, así que el script está huérfano.

### Confirmados del brazo C

1. **rastro-publico `herramientas/qartod.py:77`**: el test de salto se aplica
   a la lluvia (P) con el umbral del río, cuando el docstring (líneas 19-20)
   enumera para P solo rango, flatline en seco y suma diaria. Un día normal
   de lluvia leve queda marcado `salto`.
2. **loteria-uy `scripts/validate_calendar_operational.py:90`**: el "mes
   siguiente" se calcula como `now + 30 días`. Desde el 31/01 salta a marzo y
   febrero no se valida. Contrato: «Check calendar for current and next
   month».
3. **loteria-uy `app/analysis/quiniela_stats.py:211`**: el esperado uniforme
   usa `multiplier = 20 / 1` cuando cada sorteo tiene 20 filas (`lista` 1-20)
   con 3 dígitos: debería ser 60 / 20. Todo `delta_pct` de la serie temporal
   sale 3× o 20× inflado. Contradice al propio módulo:
   `compute_digit_frequency_period` calcula `total_observations / 10`.

### Rechazado

- mcp-uruguay `evals/confirmar.py:71` (C): `formas()` toma solo la primera
  alternativa de un patrón `a|b`. El test falla, pero el "contrato" es el
  plural de un docstring y el `split("|")[0]` es una simplificación visible e
  intencional; además, para la pregunta citada (validez de cédula) no hay una
  fuente que confirmar. → `RECHAZADO_CONTRATO`. Es discutible y se deja
  registrado.

## 3. Lectura contra el pre-registro

- **Éxito mínimo del brazo T: cumplido.** 2 defectos confirmados en sitios
  distintos de sus semillas, uno de ellos en un repo nuevo.
- **¿T aporta sobre C?** Sí, según la regla fijada: encontró 2 confirmados
  que C no encontró, el 40 % de los 5 defectos únicos confirmados.
- **¿T reemplaza a C?** No. Con los mismos archivos y un presupuesto parecido,
  C encontró más (3 contra 2), y de otro tipo: errores de lógica con salida
  incorrecta (multiplicador, aritmética de meses, umbral mal aplicado),
  mientras que T encontró instancias del patrón. Coincide con lo que reporta
  el paper de ejecución simbólica agéntica (2611.15596): métodos distintos
  encuentran clases de defectos distintas.
- La precisión de los detectores es muy baja: 2 defectos en 135 coincidencias
  triageadas (1,5 %). El costo real lo pone el triage del LLM, no los
  detectores.

## 4. Lo que el diseño NO controla (límites honestos)

- **La localización favorece a C**: los archivos que auditó C los eligieron
  los detectores de T. Los 3 hallazgos de C salen de archivos que nadie
  habría mirado sin esos detectores. La conclusión correcta es que **los
  detectores sirven como localizador para ambos brazos**, no solo para T.
- n chico: 5 defectos. Las diferencias entre brazos son descriptivas, no
  estadísticas.
- Mismo modelo en los dos brazos y el orquestador conocía el brazo de cada
  candidato al confirmar: la confirmación no fue ciega.
- Presupuesto: C usó 77 llamadas autorreportadas contra 92 de T (C/F3 usó 22
  de 38). Por el harness fueron 60 contra 50. No es exactamente igual.
- Contaminación: el reproductor de T/F3 escribe `backend/logs/shadow_logs.jsonl`
  dentro del snapshot de cuantocuesta. Una re-ejecución del orquestador lo
  dejó ahí entre las 22:05:03 y las 22:05:36, con C/F3 ya corriendo. C no
  reportó nada sobre ese archivo. El reproductor guardado en `reproductores/`
  conserva ese efecto lateral; correrlo sobre una copia.

## 5. Hallazgo exploratorio (visto antes del pre-registro, fuera del conteo)

- hermes-skills `benchmarks/work-bench/correr.py:324` (`gastado()`): el tope
  de gasto cuenta como 0 las corridas con costo desconocido (timeouts y
  salidas no-JSON, `correr.py:281/287`). Con un tope de 0,50 USD y 20 timeouts
  facturados, el acumulador sigue diciendo 0,40 y deja seguir lanzando
  corridas. Contrato: `benchmarks/work-bench/PRE-REGISTRO.md:101-102`, «El
  acumulador lee `total_cost_usd` … y corta antes del tope». Reproductor:
  `reproductores/exploratorio_workbench_gastado.py`.

## 6. Implicación para el método

El pipeline que mejor rinde, con estos datos:
detector barato como **localizador** → **dos lecturas independientes** del
mismo archivo (una con el patrón, otra sin él) → reproductor obligatorio →
confirmación con contrato citado. Ninguna lectura sola alcanzó: cada una se
perdió todo lo que encontró la otra.

## Costos

110 llamadas API en 8 workers (ruta `coder`). Sin medición por llamada:
dentro del tope de 5 USD según la tarifa de la ruta, pero no medido.

## 7. Correcciones (ramas locales, sin push)

Cada corrección se hizo en un worktree nuevo desde `origin/main`
(`~/worktrees/exp05/<repo>`), con un test de regresión que falla antes del
fix (RED observado) y la suite del repo después.

| Defecto | Repo / rama | Commit | Verificación |
|---|---|---|---|
| work-bench: costo desconocido = 0 en el tope (`correr.py`) y en la tabla (`medir.py`) | hermes-skills `fix/exp05-workbench-costo-desconocido` ([PR #31](https://github.com/manusabbath-arch/hermes-skills/pull/31)) | 0707c48, 17452da | 4 tests nuevos RED→GREEN; work-bench 73 passed; riesgo del guard: `medio` (sin recibo) |
| qartod aplica salto a la lluvia | rastro-publico `fix/exp05-qartod-lluvia` ([PR #47](https://github.com/manusabbath-arch/rastro-publico/pull/47)) | d336f5d | 1 test RED→GREEN; suite 456 passed (pre-commit del repo) |
| arch002: fecha sin zona contra fecha con zona | cuantocuestauruguay `fix/exp05-arch002-zona-horaria` ([PR #13](https://github.com/manusabbath-arch/cuantocuestauruguay/pull/13)) | 588db13 | 3 tests; backend 132 passed |
| quiniela: multiplicador del esperado | loteria-uy `fix/exp05-quiniela-calendario` ([PR #84](https://github.com/manusabbath-arch/loteria-uy/pull/84)) | dd308ae | 2 tests RED→GREEN; suite por archivo igual a origin/main salvo los tests nuevos |
| calendario: mes siguiente = +30 días | loteria-uy (misma rama) | 0bdceca | 1 test RED→GREEN + 1 de preservación (cambio de año) |

Decisiones tomadas en las correcciones:

- work-bench: ante una llamada facturada sin costo conocido, el tope **frena**
  (fail-closed, `sin_presupuesto` con motivo) en lugar de estimar el costo.
  Es la doctrina del repo («no se adivina el costo») y la de `ronda.py`. Se
  puede cambiar a "estimar con el tope por corrida" si frenar la matriz por un
  timeout resulta demasiado estricto.
- qartod: las filas de lluvia ya marcadas `salto` en `diarios.csv` no se
  re-marcan (`marcar()` es idempotente). El fix no reescribe datos guardados.
- quiniela: el esperado pasa a ser `observaciones / 10` por período, la misma
  regla que `compute_digit_frequency_period`, en vez de un multiplicador fijo.

Bloqueo en cuantocuesta: el hook local `.git/hooks/pre-commit` exige que
`.git` sea un directorio (`[ ! -d ".git" ]`), así que rechaza cualquier
`git worktree`. El guard de la sesión prohíbe `--no-verify`, con razón. El
cambio queda en stage en `~/worktrees/exp05/cuantocuesta`. Para commitearlo
hay que hacer una de dos cosas: arreglar el hook (`git rev-parse --git-dir` en
lugar de `-d .git`) o commitear desde el checkout principal, que hoy está en
otra rama (`fix/a4-etl-api-key`).

Entorno: al venv de loteria-uy le faltaban dependencias declaradas en
`requirements.txt` (pytest, scipy, entre otras). Se instalaron con
`uv pip install -r requirements.txt` para poder correr los tests.

Suite de loteria-uy: `pytest tests/` completo se cuelga en el segundo test tanto
en la rama como en `origin/main` (timeout de 1500 s en ambos). Se corrió
archivo por archivo (82, 90 s cada uno) en los dos árboles: los resultados son
idénticos salvo los 4 tests nuevos; `tests/test_ablation.py` se cuelga en ambos.

Actualización (02/12):

- work-bench: a pedido del usuario se reemplazó el "frena ante el primer costo
  desconocido" por un estimado conservador por llamada: `COSTO_DESCONOCIDO_USD = 1,00`
  (máximo medido en 614 ejecuciones históricas: 0,80 USD), configurable con
  `--costo-desconocido` (17452da). Se descartó un estimado de 10 USD por llamada:
  con el tope de 60 de la matriz, 6 timeouts la habrían frenado, y 10 es 12× el
  peor costo observado. Contra los jsonl históricos, el clasificador deja fuera los
  registros que no llamaron al agente y cuenta los 2 timeouts/no-JSON del piloto.
- cuantocuesta: se commiteó (588db13) arreglando el chequeo de raíz del hook
  local. El primer intento mostró un segundo defecto del hook: dentro de un
  worktree, su `git add app/` (corrido desde `backend/` cuando el `black` del PATH
  reformatea) agregó `backend/app` como `app/` en la raíz (71 archivos). Se deshizo
  ese commit local (nunca se empujó), se commiteó con las herramientas del venv y
  el hook se restauró al original. Queda anotado en el PR.
- Push y PR autorizados por el usuario: 4 PRs abiertos.
