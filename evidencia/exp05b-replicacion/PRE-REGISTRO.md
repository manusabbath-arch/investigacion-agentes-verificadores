# EXP-05b — Replicación del brazo ciego con otra familia de modelo y confirmación a ciegas: pre-registro

Fijado el 02/12/26, ANTES de lanzar ningún worker. Responde a los dos sesgos
principales que EXP-05 declaró: los dos brazos usaron el mismo modelo
(`deepseek-v4-pro`, ruta `coder`) y el orquestador confirmó sabiendo de qué
brazo venía cada candidato.

## Preguntas

1. ¿Una auditoría ciega con un modelo de otra familia sobre los mismos archivos
   encuentra los mismos defectos que C (deepseek), otros, o ninguno?
2. Un confirmador de otra familia, sin saber el brazo de origen, ¿coincide con
   los veredictos del orquestador sobre los candidatos de EXP-05 y EXP-05b?

## Brazo C2 (ciego, otra familia)

- Modelo: `claude-sonnet-5` (ruta `deep`, Anthropic). Ninguno de los
  productores de EXP-05 es de esa familia.
- Instrucciones: las MISMAS de C (`$TMPDIR/exp05/inputs/<FAM>_C_instructions.md`
  y `C_common.md`), con estos únicos cambios: escribe en `$TMPDIR/exp05/C2/<FAM>/`,
  tampoco puede leer `$TMPDIR/exp05/C/` (trabajo del otro brazo ciego), y no
  puede escribir dentro del snapshot (los reproductores crean sus archivos en su
  propio directorio). El snapshot se pone en solo lectura (`chmod -R a-w`)
  para que la contaminación de EXP-05 no se repita.
- Mismos archivos (F1 32, F2 14, F3 35, F4 8) y mismo tope de llamadas por
  familia que C: F1 17, F2 22, F3 38, F4 15 (92 en total).
- Snapshot: el mismo de EXP-05 (`snapshot.json`, origin/main previo a los
  fixes). Los 6 defectos de EXP-05 siguen presentes en él.

## Confirmación a ciegas

- Pool: todos los candidatos de T (2), C (4) y C2 (n), más el exploratorio de
  work-bench (1). Se les quita el brazo y el modelo, se renombran `K01..Kn` con
  un orden fijado por `sha256(path:line)`, y se le entregan a un confirmador.
- Confirmador: `omen-alpha` (ruta `opencode-coder`), distinto de todos los
  productores. Si la ruta no responde, se usa `deepseek-v4.1-flash` (ruta
  `verifier`) y se declara. Corre cada reproductor contra el snapshot y lee el
  contrato citado; dictamina `CONFIRMADO`, `RECHAZADO_CONTRATO` o
  `RECHAZADO_REPRO` con la misma definición de EXP-05.
- El orquestador dictamina los candidatos nuevos de C2 ANTES de ver el
  veredicto del confirmador, y los anota en el informe con hora.

## Métricas

- C2: reportados, confirmados (por el orquestador y por el confirmador),
  solapamiento con C y con T (mismo path y misma causa).
- Acuerdo orquestador–confirmador: proporción de veredictos iguales sobre el
  pool completo, con la lista de los desacuerdos.
- Llamadas autorreportadas por worker.

## Criterios

Sin umbral de éxito. Lecturas fijadas de antemano:

- Si C2 reencuentra la mayoría de los defectos de C, la cosecha de C no era una
  idiosincrasia de deepseek.
- Si C2 encuentra defectos distintos, el resultado de EXP-05 ("lecturas
  independientes encuentran cosas distintas") se extiende a modelos distintos y
  la recomendación pasa a ser "varias lecturas", no "este modelo".
- Si el confirmador ciego discrepa con el orquestador en ≥2 casos, los
  veredictos de EXP-05 se reportan como dependientes del confirmador.

## Restricciones y presupuesto

Solo lectura en los repos fuente y en el snapshot. No se corrige código en este
experimento. Presupuesto: 92 llamadas del brazo C2 y hasta 30 del confirmador;
tope orientativo 10 USD (ruta paga de Anthropic). Costo por llamada no medido
por el harness; se reporta el conteo.

## Enmienda (02/12, 13:58, antes de que ningún confirmador diera veredictos)

Las dos rutas del confirmador fallaron sin llegar a responder:
`opencode-coder` devolvió HTTP 400 («omen-alpha isn't included in OpenCode Go»)
y `verifier` devolvió HTTP 402 (sin saldo). La única familia disponible que no
produjo candidatos es OpenAI: el confirmador pasa a ser `openai/gpt-4o-mini`
(ruta `general`). Es un modelo más débil que los productores, y eso limita la
lectura del acuerdo: un desacuerdo puede ser un error del confirmador. Por eso
cada desacuerdo se resuelve con evidencia ejecutable y no con un tercer juicio.

## Enmienda 2 (02/12, 14:01, todavía sin veredictos del confirmador)

`general` (OpenRouter) también devolvió HTTP 402 por falta de saldo. Las rutas
`grok` (xAI) y OpenCode Console estaban sin saldo desde el 21/11. La única ruta
con saldo que no es `deep` (C2) ni `coder` (T y C) es `fast`:
`deepseek-v4.1-flash`, un modelo distinto pero de la MISMA familia que los
productores de T y C. El confirmador sigue ciego al brazo, que era el sesgo
principal a corregir. Lo que esta confirmación ya no controla es la
independencia de familia respecto de T y C, y queda declarado como límite.
