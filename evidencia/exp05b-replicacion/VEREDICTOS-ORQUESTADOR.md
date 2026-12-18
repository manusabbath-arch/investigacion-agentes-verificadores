# EXP-05b: veredictos del orquestador sobre C2 (antes del confirmador ciego)

Escrito el 2026-12-02 a las 13:52 -03, antes de armar el pool y de lanzar el
confirmador. Los 5 reproductores salen con exit 1 sobre el snapshot y su
`__file__` apunta al snapshot (re-ejecutados a las 13:45:19).

| id C2 | Sitio | Veredicto | Razón |
|---|---|---|---|
| F1-1 | rastro-publico `herramientas/qartod.py` flag() | CONFIRMADO (DUPLICADO de C) | El mismo defecto que encontró C en EXP-05 (salto aplicado a la lluvia). |
| F1-2 | cuantocuesta `scripts/monitor_canary.py:118-119` | RECHAZADO (entrada no admitida) | `days_ago='N/A'` revienta en `< 7` solo si `fecha` es NULL, pero `Precio.fecha` es `nullable=False` (`backend/app/models/models.py:31`) y la consulta es un inner join con `max()`: la rama es inalcanzable. |
| F2-1 | loteria-uy `scripts/session_guard.py:5` | RECHAZADO_CONTRATO | El docstring nombra a hermes, pero el comentario junto a `AGENTS` (líneas 38-41) dice que Hermes se excluye a propósito porque es el host. Es una deriva de documentación, no un defecto de comportamiento. |
| F3-1 | uy-datos-abiertos `src/uydatos/ina.py:228` | CONFIRMADO (nuevo) | Valida el rango en UTC pero pide al API en -03:00. Es exactamente el defecto que corrige 62d0a0c (semilla F3 de EXP-05), **pero 62d0a0c no está en origin/main**: vive solo en `origin/fix/roturas-en-vivo-0.18.1`. |
| F4-1 | mcp-uruguay `evals/confirmar.py:58` formas() | RECHAZADO (entrada no admitida) | Ninguna pregunta de fecha usa un patrón anclado. Los únicos patrones con `^` son de `via: cálculo`, que `confirmar()` devuelve como `no_aplica` antes de buscar formas. |

## Corrección a EXP-05

En EXP-05 el candidato de C sobre `formas()` se rechazó con esta razón: "la
confirmación real la hace `confirmar()` con el patrón completo". **Esa razón es
falsa**: `confirmar()` busca solo lo que devuelve `formas()`. El rechazo se
sostiene por otra razón: los dos patrones afectados (`cedula-valida`,
`cedula-invalida`) son de `via: cálculo` y nunca se buscan en una página.
