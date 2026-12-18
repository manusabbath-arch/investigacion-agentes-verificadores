# Investigación aplicada: agentes guiados por verificadores independientes

Informe consolidado del programa (Fases 0-3, 30/11-01/12/2026). Objetivo
original: investigar si pequeños experimentos reproducibles y falsables
demuestran la utilidad de agentes guiados por verificadores independientes,
sin construir infraestructura sin evidencia de que hace falta.

## Cómo verificar esto (proveniencia exacta)

Este repo es un empaquetado para revisión externa, no la fuente de verdad.
La fuente de verdad son los commits reales en sus repos y ramas de origen:

- **Fase 1** — `uy-datos-abiertos`, rama `exp/uydatafuzz`, repo **público**:
  https://github.com/manusabbath-arch/uy-datos-abiertos/tree/exp/uydatafuzz
  (commit citado en este informe: `d3c6728`). Copia en
  `evidencia/fase1-uydatafuzz/`.
- **Fase 2** — `hermes-skills`, rama `exp/uyverify-f2`, repo **privado**
  (no navegable sin acceso; por eso esta carpeta trae copias directas de los
  artefactos clave — compuerta, pre-registro, lectura de resultados, los 2
  recibos de revisión independiente). Commit citado: `7a5fd17`. Copia en
  `evidencia/fase2-uyverify-f2/`.
- **Fase 3** — Lean Lab (`~/lean-lab`), fuera de git hasta ahora; el código
  fuente completo de los 5 teoremas y los 3 documentos de evaluación están
  copiados enteros en `evidencia/fase3-lean-lab/` — no hay otra fuente más
  allá de esta copia.

Para que una sesión sin acceso al disco de esta máquina pueda evaluar el
trabajo: este `README.md` es autocontenido (no necesita abrir nada más), y
`evidencia/` tiene los artefactos citados para quien quiera verificar un
detalle puntual en vez de confiar en el resumen.

## Correcciones tras auditoría externa (01/12/2026)

Una revisión independiente (sesión externa que diseñó el plan original),
usando únicamente GitHub, encontró 5 inconsistencias reales en una versión
previa de este informe. Las cinco se verificaron contra los commits citados
y se corrigieron aquí:

1. El README decía "3 defectos" — el informe detallado de Fase 1 registra
   **6** (E1, E2, E3, E5a, E5b, E6). Corregido en la sección 6.
2. El README implicaba un defecto en OSE — los 6 confirmados caen solo en
   **RUT y BCU**; OSE recibió propiedades nuevas, no un defecto. Corregido.
3. El README decía "corregidos" — en ese momento **no lo estaban**: el
   diff entre `main` y el commit `d3c6728` no tocaba `rut.py` ni `bcu.py`.
   **Superado el mismo 01/12:** el commit `3538402` (rama `exp/uydatafuzz`)
   corrige los 6 en el código fuente (ver sección 6). Ese commit **no está
   en `origin/main`** de `uy-datos-abiertos` (verificado con
   `git merge-base --is-ancestor`): corregidos en la rama, no integrados.
4. El README decía "99 celdas con skill" — `LECTURA.md` dice **66** con
   skill + 33 de ruido (99 era el total, mal etiquetado). Corregido.
5. `hermes-skills` `main` y `exp/uyverify-f2` divergieron (21 vs 10 commits)
   — no recomendar fusión automática. Agregado en la sección 9.

También se agregó `Leanlab/Basic.lean` a `evidencia/fase3-lean-lab/`, que
faltaba para poder reconstruir el laboratorio completo.

## 1. Inventario de componentes reutilizables

Ya existían y se reutilizaron sin reconstruir:

- `uy-datos-abiertos/evals/` (Fase 1): `mutar.py` (mutación deliberada),
  `protocolo.md`, harness de mutation testing sobre `src/uydatos`.
- `hermes-skills/evals/`: `ronda.py` (sujetos con/sin skill + evaluador ciego,
  tope de gasto), `regate.py` (recalifica con otro juego de criterios sin
  re-llamar a los sujetos), `criterios_ciegos.py`, `poda_tabla.py` (tabla
  pareada original-vs-forma, reusada vía `f2_tabla.py` adaptado a 3 skills),
  `scripts/validate_skills.py`, `size_budget.py`, `description_budget.py`.
  Doctrina del tap: `hermes-skills-tap-workflow` («la copia es el bug»),
  guardia `scripts/recibo_check.py` (commit de riesgo alto exige recibo con
  revisor de familia distinta al autor).
- Rutas de delegación verificadas en uso real: `claude -p` (solo lectura,
  niega escrituras en silencio en modo `-p`), `codex exec --sandbox
  workspace-write` (la que escribe), `delegate_task` (workers ephemeral de
  Hermes). Documentadas en la skill `cli-agent-delegation` (creada/actualizada
  en el camino) y en `lean4-proof-development` (creada en paralelo, converge
  con las mismas lecciones de esta sesión).
- `lean-lsp-mcp` (MIT), `leanprover/skills` (Apache 2.0) evaluados como
  candidatos reutilizables externos; `lean-beam` evaluado y descartado por
  sobredimensionado para el tamaño actual del laboratorio.

Nada de esto se construyó de cero: se usó lo que cada repo ya tenía, incluida
la guardia de recibos que frenó dos pushes y obligó a corregir antes de
avanzar.

## 2. Protocolos experimentales prerregistrados

- Fase 1: `uy-datos-abiertos/exp/uydatafuzz/protocolo.md` (rama `exp/uydatafuzz`).
- Fase 2: `hermes-skills/evals/runs/2026-11-30-uyverify-f2/PRE-REGISTRO.md`
  (rama `exp/uyverify-f2`), con banda de pérdida ±2 reusada de la poda A5
  previa (no re-derivada), tope de gasto de 15,50 USD, regla de corte a 12 USD
  en el piloto, y criterio de éxito/fracaso fijado antes de correr nada.
- Fase 3: el encargo original de esta tarea (enunciados de los 5 problemas,
  regla de «sin sorry, sin axiomas, sin tocar el enunciado», orden de
  dificultad) — sin archivo de prereg aparte, pero las reglas se citan
  verbatim en `Leanlab/Problemas.lean` como comentario de módulo.

Las tres fases fijaron la regla de éxito/fracaso ANTES de correr y la
mantuvieron después (ninguna condición de corte se relajó para que un
resultado pasara).

## 3. Línea base reproducible

- Fase 1: mutation score medido antes de las propiedades: **71 %** (15/21).
- Fase 2: brazo ORIGINAL de las 3 skills, 3 modelos (haiku/sonnet/opus), con y
  sin skill, semilla fija `20261130`, reusando el ORIGINAL de
  `designing-mechanical-guards` del run previo `2026-11-18-poda-a5` (no se
  pagó dos veces lo ya medido).
- Fase 3: toolchain `leanprover/lean4:v4.37.0-rc1` + Mathlib anclado al mismo
  tag (no "master" flotante) — reproducible byte a byte en otra máquina con el
  mismo `lakefile.toml`.

## 4. Código mínimo de los experimentos

- Fase 1: propiedades con Hypothesis sobre RUT/BCU/OSE, dependencia de
  desarrollo únicamente (no de producción).
- Fase 2: `gate.py` (compuerta determinista, ~170 líneas, corregida una vez
  tras hallazgo de revisión), `f2_tabla.py` (adaptación de 90 líneas del
  script existente de A5).
- Fase 3: `Leanlab/Problemas.lean` (98 líneas finales, 5 teoremas), sin
  infraestructura adicional — ni runner, ni orquestador, ni framework nuevo.

## 5. Resultados crudos

- Fase 1: 21 mutantes generados, 6 sobrevivientes a los tests viejos, 0
  sobrevivientes tras las propiedades nuevas. Mutation score final 100 % (21/21).
- Fase 2: 66 celdas con skill + 33 de ruido (sin skill) medidas, 2 juegos de
  criterios (autor + ciego) sobre las mismas respuestas. Costo total: **8,14
  USD de 15,50** (52 %). Archivos crudos en
  `hermes-skills/evals/runs/2026-11-30-uyverify-f2/` (respuestas, notas,
  costos por llamada, tablas).
- Fase 3: `lake build` final — exit 0, 27437 jobs, 0 errores. Comparación de
  estrategias por problema en `Leanlab/Estrategias.md`.

## 6. Contraejemplos / defectos confirmados

- Fase 1: **6 defectos confirmados y CORREGIDOS** en `src/uydatos` — E1, E2,
  E3 (resuelto 3-1 por panel independiente tras una primera lectura dudosa),
  E5a, E5b, E6. Los seis caían en **RUT y BCU**; OSE recibió propiedades y
  pruebas nuevas pero ningún defecto confirmado. Cada uno fue confirmado de
  forma independiente antes de incorporarse como regresión. (E4, una
  limitación conocida del algoritmo oficial de cédula, se clasificó
  correctamente como EXPECTED, no como defecto — no cuenta en los 6.)
  **Actualización (01/12, commit `3538402` en `exp/uydatafuzz`): los 6 están
  corregidos en el código fuente, no solo detectados.** Al arreglarlos se
  encontró un defecto secundario en los propios tests: 3 de los 6
  `xfail(strict)` nunca habían ejecutado su caso generado por Hypothesis — un
  `InvalidArgument` por mezclar `@example()` de un argumento con `@given()`
  multi-parámetro quedaba enmascarado como "falla esperada" sin probar nada
  real. Se corrigió junto con el defecto de producto. Suite completa: 620
  passed, 3 skipped, ruff y mypy limpios.
- Fase 2: ningún defecto de *producto*, pero **un hallazgo de proceso real**:
  la variante `minimalista` de `designing-mechanical-guards` perdió contenido
  original mientras su propio cuerpo afirmaba lo contrario («contiene
  textualmente el cuerpo original completo» — era falso). Lo encontró el
  revisor independiente (`claude-sonnet-5-5`), no la compuerta determinista
  ni el autorreporte del escritor que la armó. Verificado con `grep` antes de
  actuar (7 referencias citadas inexistentes, confirmadas una por una).
- Fase 3: ningún contraejemplo — es el tipo de verificador que no los admite
  (o compila con prueba válida, o no compila).

## 7. Informe crítico — positivo y negativo

**Lo que funcionó:**
- La compuerta determinista (Fase 2) es gratis y corrió primero: detectó 9/9
  variantes vivas en su primera versión, y tras el hallazgo del revisor,
  reprodujo ese mismo hallazgo de forma mecánica (8/9, misma celda muerta) una
  vez corregida — la corrección generalizó, no fue un parche puntual.
- El patrón de revisión independiente por FAMILIA distinta de modelo
  (`claude` vs `codex`/`gpt` vs `deepseek`) encontró defectos reales en DOS
  ocasiones separadas (Fase 2, dos veces: el commit de variantes y el commit
  de adopción) que ni la compuerta ni el autorreporte del escritor habían
  visto. No es casualidad aislada — se repitió.
- Fase 1 demostró con números que la cobertura no mide la fuerza del test
  (100 % de cobertura con mutantes vivos) — exactamente la lección que
  motivó medir con mutación en vez de confiar en el porcentaje.
- El patrón de arquetipos elegido en Fase 3 (conservación, permutación,
  conversión, intervalos, inventario) no fue arbitrario: el patrón "piso"
  (cota inferior) de uno de ellos recurre de forma independiente en DOS
  módulos reales de `mcp-uruguay` (`compras_estado`, `rio_y_clima`).

**Lo que falló o costó más de lo esperado:**
- `claude -p` niega escrituras en modo `-p` sin avisar — 3 intentos de
  escritor delegado en Fase 2 volvieron con análisis de texto y cero archivos
  antes de identificar que la ruta correcta era `codex exec --sandbox
  workspace-write`. Costo real: tiempo, no dinero (el análisis se rescató
  como insumo, no se perdió del todo).
- Un escritor delegado violó su superficie permitida y pisó el tap original
  de `designing-mechanical-guards` — lo atrapó el pre-commit del repo, no el
  autorreporte. Incidente real, resuelto, pero confirma que el autorreporte
  de un escritor delegado NUNCA alcanza como verificación.
- En Fase 3, otra sesión trabajó en paralelo sobre el mismo archivo
  (`Leanlab/Problemas.lean`) sin coordinación previa — se detectó por
  evidencia indirecta (el archivo cambiaba entre dos lecturas de solo lectura
  propias) y se resolvió deteniendo la edición y confirmando con el usuario,
  no revirtiendo nada. El trabajo de ambas sesiones convergió al mismo
  resultado final (build verde), pero el tiempo de coordinación fue real.
- El canal de calificación de `designing-mechanical-guards` (Fase 2) es
  intrínsecamente más ruidoso que el de las otras dos skills (su brazo SIN
  skill también varía ±5/±7 entre juegos de criterios) — una futura réplica
  necesita más pedidos o corrección pareada por ruido para discriminar
  pérdida real de ruido de medición.

## 8. Recomendación de continuidad o abandono

**Continuar, con alcance acotado — no abandonar, no escalar sin evidencia
nueva.**

- El patrón verificador-primero (compuerta determinista gratis → sujetos →
  revisor independiente de familia distinta) pagó en las tres fases con
  evidencia concreta, no solo en teoría. Vale la pena mantenerlo como default
  para el próximo trabajo de agentes en estos repos, no como ceremonia.
- **Fase 4 (runner autónomo): NO construir todavía.** El patrón
  compuerta→brazos→regate→tabla ya existe materializado en scripts que
  corrieron de verdad en las tres fases (`gate.py`, `ronda.py`, `regate.py`,
  `f2_tabla.py`, y el ciclo manual de Lean). No hay evidencia de que falte un
  orquestador autónomo para lo que estas tres fases necesitaron. Construirlo
  ahora sería exactamente lo que el pre-registro del programa pedía evitar:
  infraestructura sin evidencia de utilidad.
- **Fase 3 (Lean): no escalar a formalizar código Python real** sin un
  invariante de negocio nuevo y con evidencia de que vale la pena blindarlo
  matemáticamente — la búsqueda de hoy no encontró ninguno que no esté ya
  cubierto o que no sea, en realidad, un bug de Python a arreglar con un test.

## 9. Conocimiento transferible a los repositorios existentes

- **`uy-datos-abiertos`**: 6 defectos **confirmados y corregidos** en el
  código fuente (commit `3538402`, rama `exp/uydatafuzz`), mutation score
  100% documentado. Listo para integrar a `main`.
- **`hermes-skills`**: `unattended-run-verification` 1.4.0 y
  `answer-evals-anchored-to-source` 1.2.0 (formas FOCUS) adoptadas en el tap,
  con doble revisión independiente y recibos (`exp/uyverify-f2`, push hecho).
  `designing-mechanical-guards` NO se reduce — decisión con evidencia, no
  omisión. Lección operativa nueva en la skill `cli-agent-delegation`:
  `claude -p` niega escrituras, diffear la superficie de un escritor delegado
  después de cada escritura. **Antes de fusionar la rama `exp/uyverify-f2`:
  `main` tiene 21 commits que esa rama no tiene, y la rama tiene 10 que
  `main` no tiene — divergencia real, no fusionar sin revisar los cambios
  concurrentes.**
- **`mcp-uruguay`**: hallazgo de que el patrón "piso" (cota inferior cuando
  falta dato) ya está documentado en dos módulos (`compras_estado`,
  `rio_y_clima`) — útil si alguna vez se quiere unificar esa prosa en una
  sola convención del repo, no se tocó el código en esta tarea.
- **Lean Lab** (`~/lean-lab`, fuera de los repos git existentes, infra nueva
  y reutilizable): toolchain + Mathlib fijados, 5 teoremas verdes, skill
  `lean4-proof-development` ya instalada con las lecciones de hoy
  (plantilla `mathlib` de `lake new` no existe, `rw` vs `simp only`, aridad
  de `List.Perm.rec.swap`, truncar logs con `tail` esconde errores reales).
- **Engram**: 4 observaciones reclasificadas al proyecto correcto
  (`hermes-skills`, `leanlab`) tras detectar que corrían con cwd en
  `/home/mamba` y caían todas en `home-mamba`. Memoria de notas de Hermes
  liberada de 97 % a 82 % tras podar 3 entradas obsoletas con aprobación
  explícita del usuario.

## Gasto total del programa

| Fase | Gasto medido |
|---|---|
| 0 (inspección) | 0 USD (lectura de referencias externas, sin llamadas pagas) |
| 1 (UYDataFuzz) | 0 USD (Hypothesis local, sin llamadas a modelo) |
| 2 (UYVerify F2) | 8,14 USD de 15,50 de tope (incluye 2 revisiones independientes) |
| 3 (Lean Lab) | 0 USD (sin llamadas a modelo pagas; tiempo de cómputo local) |
| **Total** | **8,14 USD de 30 USD de presupuesto del programa** |
