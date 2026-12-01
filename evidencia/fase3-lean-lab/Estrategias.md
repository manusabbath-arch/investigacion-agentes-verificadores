# Comparación de estrategias — Fase 3, Lean Lab

Los 5 teoremas de `Leanlab/Problemas.lean` compilan verde (`lake build`, exit 0,
27437 jobs, 2026-12-01).

## Por problema

1. **Conservación de totales** (`sum_take_add_sum_drop`): se probaron DOS
   estrategias con resultados distintos.
   - Inducción manual sobre la lista (el primer intento, de este agente):
     funcionó pero costó varias rondas — problemas de aridad del inductor
     generado, reescrituras que no normalizaban `m + 1 - 1` a `m`, y un `rw`
     que solo reescribía la primera instancia de `List.sum_cons` dejando el
     lado derecho sin tocar.
   - Directa vía `calc` con dos lemas de Mathlib (`List.sum_append` +
     `List.take_append_drop`): la que quedó instalada (de otra sesión que
     trabajó en paralelo sobre el mismo archivo). Tres líneas, sin inducción
     manual, sin omega.
   - **Ganó la directa**: más corta, sin los baches de la inducción manual, y
     exactamente el tipo de atajo que el pre-registro pedía documentar («un
     lema directo de Mathlib y una inducción manual, AMBOS registrados cuando
     existen»). La hipótesis `n ≤ l.length` del enunciado original resultó
     innecesaria para la prueba final (el lema de Mathlib vale sin ella), por
     eso quedó renombrada a `_h` en vez de borrada — el enunciado no se tocó.
2. **Invariancia ante permutaciones** (`sum_perm`): una sola estrategia,
   inducción sobre `List.Perm` con sus 4 casos (`nil`, `cons`, `swap`,
   `trans`). No hubo alternativa directa de Mathlib explorada — existe
   `List.Perm.sum_eq` o similar probablemente, pero no se buscó porque la
   inducción manual cerró con un solo ajuste de aridad (el caso `swap` del
   recursor pide 3 nombres, no 6 — error de este agente, corregido).
3. **Conversión exacta** (`cents_roundtrip`): una sola estrategia. `omega`
   sobre `Nat.div_add_mod`, sin alternativa explorada — el problema es
   suficientemente chico como para que no haga falta comparar.
4. **Intervalos** (`sum_mem_Icc`): una sola estrategia, inducción manual
   directa. Compiló a la primera sin necesitar ajustes — no hubo punto de
   comparación real.
5. **Inventario no negativo** (`inventory_nonnegative`): una sola estrategia,
   aplicación directa de la hipótesis al sufijo total (`suf = movs`, probado
   con `by simp`). Trivial una vez identificado el caso correcto; no hubo
   alternativa.

## Honestidad del resultado

De los 5, solo el problema 1 tuvo una comparación real entre dos estrategias
completas y funcionando. Los problemas 2-5 cerraron con el primer enfoque
razonable que se intentó, sin una segunda vía explorada — no se inventa una
comparación que no ocurrió. Si el programa quiere comparación real en los 5,
el trabajo pendiente es: para 2-5, buscar explícitamente el lema directo de
Mathlib equivalente (si existe) y medir si acorta la prueba, igual que se hizo
con el problema 1.
