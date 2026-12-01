# UYVerify F2 - pre-registro (30/11/26, commiteado antes de correr)

Fase 2 del programa «agentes guiados por verificadores». Fase 1 (UYDataFuzz, en
`uy-datos-abiertos`, rama `exp/uydatafuzz`) cerró con mutation score 71 % → 100 %, tres
defectos confirmados independientemente y la lección metodológica central: la cobertura no
mide la fuerza del test. Este frente mide si el conocimiento de una skill sobrevive a
cuatro formas de escribirla, con la compuerta determinista corriendo primero y gratis.

## Hipótesis

**H-F2.** Una skill puede reducirse a una forma FOCUS (catálogos e historias a
`references/`, cuerpo con reglas + cuándo abrir cada referencia), MINIMALISTA (el núcleo
irreducible, ≤ 1.000 palabras) o EJECUTABLE (reglas mecanizables como scripts + tests,
cuerpo que las invoca) sin perder más de dos criterios por celda — la banda medida de la
poda A5, que se reusa y no se re-deriva — y pasando antes una compuerta determinista que
no gasta nada.

## Qué se compara

| Brazo | Qué es |
|---|---|
| ORIGINAL | la skill como está publicada |
| FOCUS | poda A5: catálogos e historias a `references/`, reglas y puertas en el cuerpo |
| MINIMALISTA | núcleo irreducible: solo reglas críticas, sin historias ni catálogos |
| EJECUTABLE | reglas mecanizables convertidas en `scripts/` con tests, cuerpo que las invoca |

Skills (un tipo de conocimiento cada una):

- `unattended-run-verification` (2.681 palabras, 5 pedidos): especializada; ya envía
  `source_freshness.py` y `verified_backup.py` con sus tests — verificador determinista
  propio que EJECUTABLE extiende.
- `designing-mechanical-guards` (5.504, 11 pedidos): reglas derivadas de incidentes
  reales, sin scripts propios. **La poda A5 la revirtió** (una celda perdió 3 en
  opus/autor): su brazo FOCUS no puede repetir aquel corte — la diferencia con el corte
  revertido se documenta en su carpeta al armarlo — y la celda que salió mal no se
  re-corre.
- `answer-evals-anchored-to-source` (1.470, 5 pedidos): método genérico; ya envía
  `anchored_eval.py` con sus tests.

Pedidos: TODOS los de cada skill (21 en total), del `evals/evals.json` de cada una. No se
toca ninguna `description` (no se mide activación). La clasificación de cada regla
(genérica / especializada / restricción crítica / heurística experimental / derivada de
incidente / mecanizable) se commitea en `criterios/` ANTES de cortar nada: ninguna regla
crítica se elimina por no haber sido usada recientemente.

## Etapa 1: compuerta determinista (gratis, corre primero)

Un brazo que no pasa la compuerta está muerto y se reporta como tal, sin gastar un dólar:

1. `pytest` verde sobre los scripts que envía la skill (los tres ya envían tests;
   EJECUTABLE agrega los suyos y ellos también entran a la compuerta).
2. `scripts/validate_skills.py`, `description_budget.py` y `size_budget.py` verdes para
   cada variante.
3. Los criterios con ancla literal (el 11 % medido de 475 en EVALS.md) siguen
   derivables del texto de la variante.

## Etapa 2: sujetos (paga; la corre una persona con este pre-registro commiteado)

Mismo patrón que A5: una semilla igual en todos los brazos, haiku/sonnet/opus, evaluador
ciego Sonnet, un sujeto con skill y uno sin por pedido, y dos juegos de criterios sobre
las mismas respuestas (los del autor, sin editar; y ciegos generados SOLO de los pedidos,
commiteados antes de la primera respuesta). El brazo ORIGINAL de
`designing-mechanical-guards` se reusa del run `2026-11-18-poda-a5` (mismos pedidos,
mismos criterios del autor): lo medido no se paga dos veces.

    python3 evals/ronda.py --out evals/runs/2026-11-30-uyverify-f2/<brazo> --tope-usd 1.20 \
      --modelos haiku,sonnet,opus --semilla 20261130 --peso-evaluador 0.4 --minimo-sujeto 0.12 \
      --skills <skill>

## Gasto

Tope del frente: **15 USD** (presupuesto total del programa: 30 USD; gastado en Fase 1: 0).

| Concepto | Tope |
|---|---|
| Piloto de una llamada (haiku, una skill) | 0,30 |
| Criterios ciegos de las tres skills | 0,50 |
| 2 brazos ORIGINAL (d-m-g se reusa de A5) | 2,40 |
| 9 brazos de variante (3 formas × 3 skills) | 10,80 |
| Regate con criterios ciegos | 1,50 |
| **Total máximo** | **15,50** |

Si hace falta recortar, sale primero el brazo EJECUTABLE de `designing-mechanical-guards`
(el más caro de armar y correr). Esperado según el rendimiento de A5: 6-9 USD. Si el
piloto estima la corrida completa por encima de 12 USD, se corta y se replanifica; no se
baja el piso por sujeto para hacerla entrar. Nunca se programa nada: lo corre una persona.

## Qué cuenta como éxito o fracaso (fijado antes de ver nada)

- Compuerta determinista fallida → el brazo está muerto; se reporta, no se reescribe
  para pasar.
- Celda = skill × forma × modelo × juego de criterios. Éxito de una forma para una skill:
  ninguna de sus celdas pierde 3 o más criterios contra ORIGINAL.
- Fracaso: alguna celda pierde 3 o más → esa forma se revierte para esa skill. Cada skill
  se decide sola; no se promedian modelos ni juegos.
- Se reportan siempre: todas las celdas, el brazo sin skill (ruido medido), palabras
  antes y después, y qué regla quedó fuera cuando una forma pierde.
- No hay umbral para ganar: una forma que mejora no es un éxito mayor, y no se repite una
  celda que salió mal.

## Riesgos declarados antes de correr

- **Autor = armador** (A5 §23): los criterios del autor los escribió el autor de las
  skills; el segundo juego ciego mitiga, no arregla.
- **El 61 % de los criterios del repo es prosa** (kappa 0,08 grader-vs-dueño,
  EVALS.md:864-869): las celdas se leen con esa banda de ruido; la compuerta determinista
  es la parte sin ruido y por eso corre primero.
- **d-m-g ya rebotó en A5**: su FOCUS difiere del corte revertido y la celda fallida no
  se re-corre; si vuelve a perder, el dato es «esa skill no sobrevive a ninguna forma
  reducida», no una sorpresa.
- **Los sujetos pueden abrir `references/`** (límite declarado por A5): esto mide si
  PUEDEN encontrar la referencia cuando el cuerpo se lo indica, no si siempre lo hacen.
- **Opus puede no discriminar** (A5 lo declaró): se reporta igual.
- **EJECUTABLE agrega scripts nuevos**: sus tests entran a la compuerta; una regla que
  no puede testearse deterministamente se queda como regla de prosa — no se finge
  mecanizable.

## Al terminar

Cambiar un `SKILL.md` exige subir su `version`, el bloque `registro` de `EVALS.md`,
`plugin.json`, `marketplace.json` y una entrada en `CHANGELOG.md`. Los reverts van en
commits propios con su motivo. El trinquete de `scripts/size_budget.py` baja a lo medido
solo si la forma ganadora quedó instalada. Resultado en `LECTURA.md` de esta carpeta, con
el negativo incluido.
