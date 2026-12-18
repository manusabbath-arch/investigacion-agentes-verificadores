# EXP-04 — Resultados

Protocolo: `PRE-REGISTRO.md` (commit 8287d0f, anterior a toda clasificación).
Datos: `catalogo.json` (30 registros), `muestra.json`, `pool.json`.

## Resultado principal (pre-registrado)

| Etiqueta | n |
|---|---:|
| DEFECTO_PRODUCTO | 13 |
| DEFECTO_CONTROL | 11 |
| NO_DEFECTO | 6 |
| DUDOSO | 0 |

- Precisión del rótulo `fix`: **24/30 = 80 %** (IC Wilson 95 %: 63–91 %).
- Los 6 NO_DEFECTO: actualizaciones de dato externo (2), alta de feature (1),
  baseline de escáner (1), techo de presupuesto por crecimiento legítimo (1),
  CSS puramente visual (1).
- **11 de los 24 defectos (46 %, IC 28–65 %) están en los controles**: tests,
  evals, guardas, hooks, contadores de costo. Por repo: hermes-skills 5/5,
  mcp-uruguay 3/7, uy-datos-abiertos 2/6, rastro-publico 1/6.

## Evidencia

| Nivel | n | Nota |
|---|---:|---|
| E3 (conductual) | 7 | test del fix falla en el padre por la conducta y pasa en el fix |
| E3-api | 3 | falla en el padre solo porque la función nueva no existía (AttributeError): no prueba la conducta → cuenta como E2 |
| E2 | 10 | test en el commit, no reproducido |
| E1 | 4 | solo el diff (sin test de regresión) |

Con el criterio estricto: 7 defectos con reproducción conductual, 13 con test
no reproducido, 4 sin ningún test de regresión (1acb64f, b44c966, d4014cc,
deb1a63): son el hueco de prevención más barato de cerrar.

## Verificación del orquestador

- Etiquetas: 4/30 re-chequeadas contra el diff (65e35f9, a5ab825, deb1a63,
  b44c966), una por repo: **0 discrepancias**.
- Reproducciones: 3/7 E3 re-ejecutadas en los árboles extraídos (1261cde,
  d073ed4, a97ec3b): las 3 confirman falla en padre y pase en el fix.
- **Trampa encontrada al re-verificar:** en mcp-uruguay, correr el test del
  árbol del padre SIN `PYTHONPATH=src` lo hace pasar (2 passed), porque el
  venv tiene el paquete instalado en modo editable y importa el código ACTUAL
  del repo, no el del padre. Con `PYTHONPATH=src` falla como corresponde.
  Toda reproducción sobre un árbol extraído debe forzar la importación desde
  ese árbol; si no, produce falsos "el defecto no se reproduce".
- Ajuste aplicado por el orquestador: 3 E3 reportados por los workers se
  rebajaron a E3-api (8458d06, 74d54d5, 6c66ca7).

## Exploratorio (NO pre-registrado): familias de patrones

Agrupación hecha a posteriori por el orquestador; es una hipótesis para
EXP-05, no un resultado.

| Familia | Defectos | Repos | Fechas |
|---|---:|---:|---|
| AUSENTE-COMO-OK (falta/sin medir/centinela → se trata como válido o cero) | 5 | 3 | 19/10 uydatos → 25-26/10 rastro → 14-16/11 hermes |
| CONTROL-INCOMPLETO (la guarda mide un subconjunto de lo que dice cubrir) | 5 | 4 | 25/10 rastro → 17/11 uydatos → 19/11 hermes → 21/11 mcp |
| FECHAS (borde de zona horaria/año, look-ahead) | 3 | 3 | 26/10 rastro → 22/11 uydatos → 27/11 mcp |
| PLATAFORMA (Windows: separadores, CRLF, almacén TLS) | 3 | 2 | 28/10 → 16/11 |
| PROCEDENCIA (sello/URL de origen perdida) | 2 | 2 | 10/10 uydatos → 27/11 mcp |
| RECURSO-EXTERNO (id de recurso CKAN mutable/duplicado) | 2 | 1 | 14/10 → 27/11 |
| TEST-VACUO | 2 | 1 | 16-18/11 |

Lectura: en la muestra, 4 familias reaparecieron en un **segundo repo
semanas después** de corregirse en el primero (p. ej. PROCEDENCIA: 48 días
entre uydatos y mcp-uruguay). Cada reaparición es una oportunidad de
transferencia perdida en retrospectiva. Es la evidencia más directa hasta
ahora de que EXP-05 tiene un objetivo real, pero la agrupación es post hoc y
la muestra pequeña.

## Limitaciones

- Un clasificador por repo, mismo modelo (deepseek-v4-pro); la verificación
  independiente es parcial (4 etiquetas, 3 reproducciones).
- Muchos commits de estos repos los escribieron agentes con mensajes
  detallados y disciplina de "fix = defecto": el 80 % puede no generalizar a
  repos con otras convenciones.
- Costo de los workers no medido por llamada (ruta `coder` de Hermes); 4
  workers, 87 llamadas en total, ~4,5 min de pared. Dentro del tope de 3 USD
  según la tarifa de la ruta, pero no medido.

## Semillas propuestas para EXP-05

AUSENTE-COMO-OK, CONTROL-INCOMPLETO, FECHAS y PROCEDENCIA: las cuatro con
ocurrencias en ≥2 repos, y con candidatos concretos en `catalogo.json`
(`transfer_candidate`). Control negativo y presupuesto se pre-registran en
EXP-05 antes de buscar.

## Nota de proceso

El clasificador de rastro-publico escribió además su salida cruda en
`rastro-publico-result.json` (21:38), fuera de lo que se le pidió (devolver el
JSON en la respuesta). Es inocuo y coincide con su respuesta, pero es el mismo
tipo de desvío de superficie ya visto en la Fase 2: se versiona como dato
crudo y se registra.
