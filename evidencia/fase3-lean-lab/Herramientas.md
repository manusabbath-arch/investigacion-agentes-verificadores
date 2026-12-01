# Herramientas de interacción con agentes para Lean — evaluación (Fase 3)

Pendiente original de la Fase 3: «evalúa herramientas existentes para la
interacción con agentes». Verificado leyendo README y LICENSE de cada repo
(no asumido), con una prueba práctica donde fue trivial.

## `lean-lsp-mcp` (oOo0oOo/lean-lsp-mcp)

- **Licencia**: MIT. Libre de usar.
- **Qué hace**: servidor MCP que expone el Language Server de Lean (diagnósticos,
  estado de la meta, hover, búsqueda externa vía LeanSearch/Loogle/Lean Hammer)
  directamente a un agente, sin pasar por `lake build` completo cada vez.
- **Probado**: `uvx --from lean-lsp-mcp lean-lsp-mcp --help` instala y arranca en
  segundos (43 paquetes, stdio por defecto). Funciona de verdad, no es solo
  documentación.
- **Por qué importa para este programa**: hoy, cada iteración de prueba en este
  laboratorio costó 90-230 segundos de `lake build` completo solo para ver UN
  error de tipo. Con el LSP corriendo, el diagnóstico es incremental — el mismo
  ciclo que tardó ~10 minutos de ida y vuelta hoy (ver el log de la sesión:
  arreglar `sum_perm`/`sum_take_add_sum_drop` a los tumbos) sería de segundos.
- **Recomendación**: instalarlo como servidor MCP para cualquier sesión futura
  que itere pruebas en este laboratorio. No lo até a la configuración de Hermes
  en esta tarea porque registrar un MCP server es una decisión aparte (gobernada
  por la skill `hermes-mcp-servers`, con su propio protocolo de verificación) —
  queda como siguiente paso explícito si se decide usarlo.

## `lean-beam` (leanprover/lean-beam)

- **Licencia**: Apache 2.0. Libre de usar.
- **Qué hace**: más que LSP — ejecución especulativa de tácticas sin tocar el
  archivo fuente, checkpoints entre archivos dependientes, guardado desde el
  contexto ya verificado por el servidor (sin re-elaborar). Pensado para
  reparación de pruebas, búsqueda de pruebas, traducción/porting y
  autoformalización a escala.
- **Evaluación**: sobredimensionado para este laboratorio. Las 5 pruebas de la
  Fase 3 son pequeñas y de un solo archivo; la ejecución especulativa y los
  checkpoints multi-archivo de Beam resuelven un problema (proyectos Lean
  grandes, con muchos archivos interdependientes) que este laboratorio no tiene
  todavía. Guardarlo en el radar si el programa alguna vez formaliza algo más
  grande que estos 5 problemas.
- **Recomendación**: no instalar ahora. Re-evaluar si el laboratorio crece a
  varios archivos con dependencias cruzadas.

## `leanprover/skills` (plugin oficial de Agent Skills para Lean 4)

- **Licencia**: Apache 2.0. Libre de usar.
- **Qué trae**: 9 skills (`lean-proof`, `lean-setup`, `lean-bisect`, `lean-mwe`,
  `lean-pr`, `mathlib-build`, `mathlib-pr`, `mathlib-review`, `nightly-testing`),
  instalables por Claude Code, Gemini CLI o Codex CLI directamente desde el repo.
- **Detalle relevante para el programa**: cada skill se valida con casos de
  prueba en YAML (repo + commit SHA + prompt) contra un repo de testing separado
  (`leanprover/skills-testing`) — el mismo patrón de «la skill se mide, no se
  asume» que ya aplicamos en Fase 2 (UYVerify) con criterios ciegos y compuerta
  determinista. Confirma que el patrón del programa no es una rareza local.
- **Recomendación**: `lean-proof` («escribir pruebas un paso a la vez, prioridad
  de errores, el caso más difícil primero») es la más directamente aplicable a
  este laboratorio. No se instaló en el tap de Hermes en esta tarea: el tap tiene
  su propia doctrina (`hermes-skills-tap-workflow`, «la copia es el bug» — las
  skills se editan en el repo canónico, no se pegan copias sueltas) y adoptar una
  skill de tercero ahí es una decisión de catálogo, no una instalación de
  herramienta. Si se quiere, el camino correcto es evaluarla con el mismo
  protocolo de Fase 2 (UYVerify), no copiarla sin medir.

## Conclusión de la evaluación

De las tres, **`lean-lsp-mcp` es la única con un caso de uso inmediato y
medido hoy mismo** (el ciclo de iteración de esta misma sesión). Las otras dos
son legítimas pero resuelven problemas que este laboratorio todavía no tiene
(proyectos grandes, o un catálogo de skills Lean que necesitaría su propia
evaluación antes de adoptarse). Ninguna se instaló permanentemente en esta
tarea — la evaluación es el entregable; instalar/adoptar es la decisión
siguiente, explícita.
