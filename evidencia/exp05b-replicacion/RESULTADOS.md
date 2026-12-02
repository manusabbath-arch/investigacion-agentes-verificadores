# EXP-05b — Resultados

Prerregistro: `PRE-REGISTRO.md` (ee4c99c) con dos enmiendas sobre el confirmador
(4c74823, 7c48c87). Veredictos del orquestador sobre C2, escritos antes del
confirmador: `VEREDICTOS-ORQUESTADOR.md` (0783c07). Clave del pool ciego:
`pool-key.json`.

## 1. Brazo C2 (claude-sonnet-5, ciego, mismos archivos y tope que C)

| | C (deepseek-v4-pro, EXP-05) | C2 (claude-sonnet-5) |
|---|---|---|
| Reportados | 4 | 5 |
| Confirmados | 3 | 2 (1 duplicado de C) |
| Rechazados | 1 | 3 |
| Llamadas autorreportadas | 77 | 68 (13 + 18 + 25 + 12) |
| Tiempo de pared | ~5 min | 4 min 56 s |

- **Solapamiento**: C2 ∩ C = 1 (qartod, salto aplicado a la lluvia). C2 ∩ T = 0.
- **Nuevo de C2**: `uy-datos-abiertos/src/uydatos/ina.py:228`. El rango se
  valida en UTC mientras la URL pide días locales en -03:00, así que se rechazan
  filas legítimas de las últimas 3 h del día pedido. Es exactamente el defecto
  que corrige 62d0a0c, una semilla F3 de EXP-05. **El fix no está en main**:
  vive en el PR #11 de uy-datos-abiertos (`fix/roturas-en-vivo-0.18.1`), abierto
  desde el 22/11, con CI verde y sin merge. Es el tercer caso de "fix que no
  llegó" en este programa (3538402, ronda.py → work-bench, 62d0a0c).
- **C2 no encontró** ninguno de los dos defectos de loteria-uy que vio C
  (quiniela y calendario), aunque tenía esos archivos. Sus notas dicen que
  revisó en profundidad 6 de los 32 archivos de F1 y 19 de 35 en F3 antes de
  quedarse sin presupuesto.
- **Lectura prerregistrada que aplica**: "C2 encuentra defectos distintos". Tres
  lecturas independientes (T, C y C2) dan conjuntos casi disjuntos: de 6
  defectos únicos confirmados entre las tres, solo 1 lo encontraron dos de
  ellas. La recomendación pasa a ser **varias lecturas** y no "este modelo".
- Precisión de C2: 2/5. Sus 3 rechazos son la clase que este protocolo está
  hecho para filtrar: una rama inalcanzable (columna NOT NULL), una exclusión
  documentada como deliberada y una entrada que el repo nunca produce.

## 2. Confirmación ciega (deepseek-v4.1-flash, 12 candidatos sin brazo)

Acuerdo con el orquestador: **10 de 12**. Los dos desacuerdos:

| K | Candidato | Orquestador | Confirmador | Resolución con evidencia ejecutable |
|---|---|---|---|---|
| K04 | T: `medir.py:70` gasto publicado | CONFIRMADO | RECHAZADO_CONTRATO | El confirmador citó el docstring sobre **aciertos** («`invalid` y `sin_presupuesto` no son fallos… sumarlas como cero inventa un rojo»), que trata del puntaje y no del gasto. El contrato del gasto está en la línea 69: «El gasto es la plata que salió». Una corrida facturada sin costo sí sacó plata. Además, el mismo confirmador dio CONFIRMADO al mismo mecanismo en `correr.py` (K09). Se mantiene CONFIRMADO. |
| K11 | C: `confirmar.py` formas() con alternación | RECHAZADO | CONFIRMADO | Se ejecutó `confirmar()` sobre las dos preguntas con patrón anclado, con una fuente que dice «la cedula es invalida»: las dos devuelven `no_aplica` (son `via: cálculo`) **antes** de usar `formas()`. Lo que devuelve `formas()` nunca se busca. Se mantiene RECHAZADO. |

El prerregistro fijó que con ≥2 desacuerdos **los veredictos de EXP-05 se
reportan como dependientes del confirmador**, y así se reportan. Las dos
discrepancias se resolvieron a favor del veredicto original con evidencia
ejecutable, no con un tercer juicio. Las dos fueron errores del confirmador: un
contrato mal leído y un flujo de control que no siguió. En el sentido contrario,
el confirmador dejó al descubierto que la razón dada en EXP-05 para rechazar
K11 era falsa, aunque el rechazo se sostiene (ver la corrección en
`VEREDICTOS-ORQUESTADOR.md`).

## 3. Incidente: contaminación del snapshot (otra vez)

El confirmador justificó K07 (arch002) con «los datos del repo usan timestamps
Z», citando `backend/logs/shadow_logs.jsonl` dentro del snapshot. **Ese archivo
no es del repo**: lo escribió el reproductor T_F3 cuando lo volví a correr a las
12:34:25. El `rm` que debía borrarlo estaba en el mismo comando que el guard
bloqueó por `--no-verify`, así que nunca se ejecutó. El `chmod -R a-w` de las
13:40 congeló el snapshot con el archivo adentro.

- El brazo C2 no lo leyó: ningún transcript lo menciona.
- El veredicto de K07 no cambia, porque el defecto se reproduce con datos
  sintéticos. Lo que sobra es el argumento de "datos del repo" del confirmador.
- El reproductor T_F3 escribe dentro del árbol que audita. Con el snapshot en
  solo lectura sale con `PermissionError` y no por el defecto. Hay que
  reescribirlo para que use un directorio temporal.
- El archivo se borró a las 14:05.

Lección para el protocolo: un comando compuesto que un guard bloquea no ejecuta
**ninguna** de sus partes. La limpieza debe ir en un comando aparte y
verificarse con `ls`.

## 4. Límites

- El confirmador es de la misma familia que T y C (enmienda 2): las rutas de
  otras familias no tenían saldo (OpenCode, OpenRouter, xAI).
- C2 cubrió pocos archivos en F1 y F3 por presupuesto. "No encontró" no es "no
  existe".
- n chico: 6 defectos únicos entre tres lecturas.
- Costo en USD no medido por llamada. C2 hizo 68 llamadas en la ruta paga de
  Anthropic, el confirmador 22 y el revisor del recibo 7.
