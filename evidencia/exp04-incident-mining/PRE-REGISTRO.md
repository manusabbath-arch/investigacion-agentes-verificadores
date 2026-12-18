# EXP-04 — Historical Defect Mining: pre-registro

Fijado el 01/12/2026 ANTES de clasificar ningún commit. Este archivo se
commitea antes de los resultados; cualquier cambio posterior queda en el diff.

## Pregunta

1. ¿Cuántos de los commits que su autor rotuló `fix`/`revert` corresponden a
   un defecto real (contrato observable incumplido)?
2. De los defectos confirmados, ¿cuántos dejan un patrón abstracto con
   candidatos de transferencia a otro repositorio (semillas para EXP-05)?

## Universo y muestra (determinista, sin elección manual)

- Repos (clones locales): `uy-datos-abiertos`, `mcp-uruguay`, `hermes-skills`,
  `rastro-publico`.
- Pool: `git log --all --no-merges -i -E --grep='^(fix|revert)'` →
  159 commits (`pool.json`): 28 / 51 / 55 / 25.
- Muestra: 30 commits estratificados (8 / 8 / 7 / 7), elegidos ordenando cada
  repo por `sha256(sha)` y tomando los primeros (`muestra.json`). Nadie elige
  "los interesantes".

## Clasificación (una etiqueta por commit)

- `DEFECTO_PRODUCTO`: el código anterior producía un comportamiento observable
  que viola un contrato (documentado, implícito en tests/docstring, o una
  regla del dominio) para usuarios del producto.
- `DEFECTO_CONTROL`: el defecto está en un control (test, eval, guarda, hook,
  presupuesto, CI) que dejaba pasar o bloqueaba indebidamente. Se cuenta
  aparte: es la familia de "verificador defectuoso" del programa.
- `NO_DEFECTO`: estilo, lint, refactor, docs, cambio de requisito, dato externo
  que cambió (actualización, no defecto), mejora opcional.
- `DUDOSO`: la evidencia del repo no alcanza para decidir.

La palabra "fix" en el mensaje NO es evidencia. Se decide por el diff.

## Nivel de evidencia

- `E3`: regresión que falla en el padre y pasa en el commit, REPRODUCIDO por
  nosotros (árbol del padre extraído con `git archive` en un directorio
  temporal, sin tocar el repo fuente).
- `E2`: el commit trae/modifica un test que cubre el caso, no reproducido.
- `E1`: solo el diff de producto muestra el defecto.
- `E0`: solo el mensaje.

## Métricas fijadas de antemano

- Precisión del rótulo `fix` = (DEFECTO_PRODUCTO + DEFECTO_CONTROL) / 30.
- Distribución por etiqueta y por nivel de evidencia.
- Nº de patrones abstractos con ≥1 candidato de transferencia concreto
  (archivo:función en OTRO repo) → semillas de EXP-05.

Sin umbral de éxito: es un experimento de medición. Un resultado bajo
(p. ej. precisión < 50 %) es un hallazgo válido sobre el rótulo, no un fracaso.

## Método y presupuesto

- Clasificación: 4 workers de solo lectura (uno por repo, modelo de razonamiento
  de la ruta `coder` de Hermes), formato fijo por commit.
- Verificación: el orquestador re-verifica al menos 1 clasificación por repo
  contra el diff (4/30) y registra cuántas difieren. Una discrepancia se
  resuelve por evidencia del diff, no por votación.
- Tope: 3 USD en llamadas a modelo. El costo de los workers no se mide por
  llamada en esta ruta: se registra como "no medido" en vez de inventarlo.
- Restricciones: solo lectura en los repos fuente; ninguna escritura fuera de
  este repo de investigación y de directorios temporales.
