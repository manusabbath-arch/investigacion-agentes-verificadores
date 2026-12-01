# Formalizaciones matemáticas pendientes — investigación (Fase 3)

Pendiente original: «investiga formalizaciones matemáticas pendientes». Se
interpretó en terreno propio del programa (no como un tour de problemas
matemáticos abiertos ajenos): ¿hay invariantes numéricos en los repos reales
(`uydatos`, `mcp-uruguay`) que hoy solo se testean en Python y que
justificarían, con evidencia, una prueba formal nueva?

## Búsqueda

Grep dirigido en `uy-datos-abiertos/src` y `mcp-uruguay/src` por los patrones
de los 5 arquetipos ya probados: conservación de totales, permutación,
conversión exacta, cotas por intervalo, inventario no negativo.

## Hallazgo: el patrón «piso» ya recurre en el código real

Encontrado en DOS módulos independientes de `mcp-uruguay`:

- `herramientas/estado.py:463` (compras del Estado): cuando faltan adjudicaciones
  sin modalidad declarada, la cifra agregada por modalidad «es un piso» — una
  cota inferior, nunca el total real.
- `herramientas/rio_y_clima.py:101,663`: «agregación sobre horas sueltas es un
  piso, no el total del día»; una estación caída hace que su piso sea menor
  que el de otra con más lecturas.

Esto es exactamente la forma del **problema 4 ya probado**
(`sum_mem_Icc`: si cada elemento está en `[a,b]`, la suma está en
`[n·a, n·b]`) — la cota inferior de una suma parcial. El arquetipo elegido en
la Fase 3 no fue un ejercicio de texto genérico: capta un patrón que ya existe,
de forma independiente, en dos módulos de negocio distintos del repo real.

También se encontró `bcu.a_pesos_de` (`uydatos/bcu.py:146`): una conversión de
montos a pesos usando UI (unidad indexada) — candidato superficial a
«conversión exacta» (problema 3). Se investigó y se descartó como candidato
de formalización nueva: la bitácora del M8 (`odd/tasks/cerrar-m8-robustez.md`,
L5) ya documenta que esta función tiene un defecto cosmético conocido («lista
un mes dos veces cuando es monto y base») — es un bug de implementación en
Python con datos reales de UI/inflación (tablas externas, floats), no una
propiedad algebraica limpia como `centavos/100 + centavos%100 = centavos`. Una
prueba formal de `a_pesos_de` tendría que modelar floats y una tabla externa
de UI, divergiendo de lo que la función real hace — exactamente la confusión
que el pre-registro de la Fase 3 prohíbe («no confundir la demostración de una
especificación abstracta con la verificación del código Python real»).

## Conclusión (sin inventar trabajo para parecer productivo)

**No hay evidencia que justifique una formalización nueva ahora mismo.** El
único patrón real encontrado (piso/cota inferior) ya está cubierto por el
problema 4, que ya compila. El otro candidato aparente (`a_pesos_de`) es un
bug de implementación conocido y reportado, no una propiedad matemática
pendiente de probar — arreglarlo es trabajo de Python con un test de
regresión, no de Lean.

Si en el futuro aparece un invariante de negocio genuinamente nuevo (no
cubierto por los 5 ya probados) y con evidencia de que vale la pena blindarlo
matemáticamente en vez de solo con tests, la infraestructura de este
laboratorio (toolchain + Mathlib fijados, patrón de comparación de estrategias
documentado en `Estrategias.md`) ya está lista para recibirlo. Hasta entonces,
construir más formalizaciones sin ese disparador sería exactamente lo que el
programa pide evitar: medir antes de construir.
