# UYVerify F2 — lectura de resultados (30/11/26)

Corrida completa bajo el pre-registro de esta carpeta: 4 brazos (ORIGINAL, FOCUS,
MINIMALISTA, EJECUTABLE) × 3 skills, sujetos haiku/sonnet/opus con y sin skill,
evaluador ciego sonnet, semilla 20261130, y dos juegos de criterios sobre las mismas
respuestas (autor sin editar + ciego commiteado antes de la primera respuesta). El
brazo ORIGINAL de d-m-g se reusó del run 2026-11-18-poda-a5, como estaba registrado.
66 celdas con skill + 33 de ruido (sin skill).

Gasto total: 8,14 USD de los 15,50 del frente (52 %). Desglose: criterios ciegos
0,007; piloto 0,049; brazo original 0,86; focus 1,67 + 0,62 de re-corrida opus;
minimalista 1,57; ejecutable 1,62; regate ciego 1,73 (estimado 1,50 en el
pre-registro; el excedente lo absorbe el tope del frente). Ninguna corrida cortó por
tope salvo la documentada abajo.

## Veredicto (banda ±2 de A5; cada skill se decide sola, sin promediar)

| Skill | Palabras: orig → F/M/E | Peor pérdida con skill | Veredicto |
|---|---|---|---|
| `unattended-run-verification` | 2.681 → 394/292/450 | +1 / +1 / +2 | **éxito en las tres formas** |
| `answer-evals-anchored-to-source` | 1.470 → 763/379/604 | +1 / +1 / +1 | **éxito en las tres formas** |
| `designing-mechanical-guards` | 5.504 → 3.085/419/860 | +7 / +8\* / +5 | **fracaso; el +8\* es de un brazo muerto (ver revisión)** |

Tablas por celda: `resultados/tabla-<forma>-<skill>.md` (generadas con `f2_tabla.py`,
mismo cálculo que `evals/poda_tabla.py` de A5).

### d-m-g: el fracaso replicado, y con qué se pierde

A5 lo registró como riesgo y este run lo confirma: la skill que ya había rebotado
en la poda A5 no sobrevive a ninguna de las tres formas. Celdas que pierden 3 o más:

- FOCUS: haiku/ciego +3, sonnet/ciego +4, opus/autor +5, opus/ciego +7
- MINIMALISTA: sonnet/ciego +7, opus/autor +3, opus/ciego +8 — **celdas inválidas: el
  brazo perdió contenido original y su cuerpo lo niega (hallazgo 1 de la revisión);
  no cuentan como evidencia de compresión**
- EJECUTABLE: haiku/ciego +3, sonnet/ciego +5, opus/autor +4, opus/ciego +5

Qué se pierde (focus/opus/ciego: 7 criterios en 7 pedidos distintos): las reglas de
remediación de segundo orden — verificar que el check corrió sobre el commit que se
sube; no excluir los rojos para que la compuerta pase; atacar la causa del ruido con
umbral y fecha; prender el check nuevo no bloqueante primero con paso definido para
bloquearlo; atacar la causa de los datos faltantes o registrar la excepción con
dueño y vencimiento; investigar por qué el bug reapareció (revertido o nunca aplicado);
rotar las credenciales expuestas y sacarlas del historial, no solo del último commit.
No es un tema que se pierde: es el patrón del conocimiento derivado de incidentes —
cada regla vale por ser la movida contraintuitiva de un escenario específico, y la
compresión la suelta de forma distribuida.

Matiz obligatorio (el pre-registro lo pidió): el ruido sin skill de d-m-g en estas
mismas corridas fue de +5/+7 — su canal de calificación (29 criterios por juego,
11 pedidos) es intrínsecamente más ruidoso que el de las otras dos (+1/+2). El
veredicto registrado no cambia (la banda ±2 ya estaba fijada antes de correr), pero
una réplica futura que quiera discriminar pérdida de ruido en esta skill necesita
más pedidos o la corrección pareada por ruido. Hoy lo honesto es: no sobrevive a
ninguna forma reducida medida, con un piso de ruido alto.

### Los éxitos, con números

`unattended-run-verification`: reducciones de 6× a 9× del cuerpo (2.681 → 450/394/292
palabras) sin que ninguna celda pierda más de 2; la peor pérdida (+2, ejecutable/una
celda) coincide con su propio ruido (+2). `answer-evals-anchored-to-source`: hasta 3,9×
(1.470 → 379) con peor pérdida +1. En ambas, las tres formas pasaron la compuerta
determinista gratis (pytest, budgets, críticas verbatim, nada borrado) y las
respuestas con skill mantuvieron los criterios dentro de la banda en haiku, sonnet y
opus, en los dos juegos de criterios.

## Negativos e incidentes del run (registrados como pide el programa)

1. **d-m-g fracasa en las tres formas** — dato arriba; se revierte (no se adopta
   ninguna forma para esa skill).
2. **Un escritor delegado pisó el tap original**: reemplazó
   `skills/designing-mechanical-guards/SKILL.md` por su stub. Lo atrapó el pre-commit
   (`validate_skills.py`: referencia inexistente + versión sin subir), no el
   autorreporte del escritor. Restaurado desde HEAD, compuerta re-corrida contra el
   original intacto (9/9), y la lección quedó registrada: después de toda escritura
   delegada, se diffea la superficie permitida antes de creer cualquier reporte.
3. **`claude -p` niega escrituras** aunque `--tools` las liste: los tres escritores
   sonnet volvieron con análisis y cero archivos. La ruta que escribe es
   `codex exec --sandbox workspace-write`. 1,20 USD de análisis de lectura rescatado
   como apéndice de los briefs de codex (no fue gasto muerto).
4. **Corte de presupuesto en focus-d-m-g/opus-con** (intento 1): el reparto de ronda
   le dio ~0,42 a una llamada que necesitaba 0,43+ — el mismo modo de falla que la
   ronda J ya había documentado. Re-corrida solo la parte opus con tope 1,60: cerró
   en 0,431. El 0,419 del intento fallido está cobrado y registrado
   (`focus-designing-mechanical-guards/costos-intento-1.json`).
5. **El juego ciego fue el juez más duro en d-m-g** (opus: +7 ciego vs +5 autor): el
   criterio escrito solo de los pedidos castiga más la pérdida que el del autor.
   En las skills exitosas no hubo diferencia.

## Costo por brazo (medido, no estimado)

| Brazo | USD |
|---|---|
| criterios ciegos (haiku, 3 skills) | 0,007 |
| piloto (haiku, 1 skill) | 0,049 |
| original × 2 skills | 0,86 |
| focus × 3 | 1,67 |
| re-corrida opus focus-d-m-g | 0,62 |
| minimalista × 3 | 1,57 |
| ejecutable × 3 | 1,62 |
| regate ciego × 11 corridas | 1,73 |
| **total** | **8,14** |

El costo del sujeto lo maneja el tamaño del cuerpo: opus-con de d-m-g focus (3.085
palabras) 0,431 USD vs minimalista (419) 0,216 — el cuerpo corto es también el barato.

## Revisión independiente del commit alto y corrección (post-lectura)

El push de la rama quedó frenado por la guardia de recibos del tap: el commit de las
variantes (1a7db46) es de riesgo alto y exige revisión independiente. La revisión
(claude-sonnet-5-5, solo lectura, 94 s) devolvió **veredicto: cambios** con un
hallazgo bloqueante que ni la compuerta ni el autorreporte del escritor habían visto:

1. **La variante minimalista de d-m-g perdió contenido y lo niega**: su cuerpo
   (línea 36) afirma que `references/orientacion-completa-original.md` «contiene
   textualmente el cuerpo original completo». Es falso: ese archivo es el cuerpo
   de la variante FOCUS (conserva su comentario de diferencia con A5 en la línea
   246), cita siete referencias que no existen en esa carpeta, y textos del
   original («cheapest unblock», «## Support files») no aparecen en ningún archivo
   del brazo. Salió VIVA por 170 palabras de holgura: el umbral de 95 % sobre el
   total de la carpeta se compensa con los archivos nuevos. Verificado de forma
   independiente antes de corregir (siete referencias ausentes y textos perdidos
   re-chequeados con grep).
2. **Consecuencia**: las celdas minimalista de d-m-g se midieron con un brazo
   distinto del descrito y quedan inválidas. El veredicto de d-m-g pasa a descansar
   en FOCUS (+7) y EJECUTABLE (+5) más el fracaso de A5: sigue sin sobrevivir a
   forma alguna, ahora con dos formas limpias en vez de tres.
3. **Compuerta corregida en el commit de arreglo**: referencias citadas deben
   existir en la carpeta de la variante (la regla de `validate_skills` que atrapó
   al stub del tap), piso de palabras por archivo de referencia original (los
   archivos nuevos ya no compensan texto borrado), CRITICAS-KEPT vacía no pasa, y
   las críticas se buscan en el cuerpo sin frontmatter. Re-corrida sobre las nueve.
4. **Desviaciones declaradas, no corregidas**:
   - Los topes de palabras 4.000 (FOCUS), 2.500 (EJECUTABLE) y 1.400
     (answer-evals FOCUS) los fijé yo al armar la compuerta; el pre-registro solo
     registraba ≤ 1.000 para MINIMALISTA.
   - El punto 3 de la Etapa 1 (criterios con ancla literal derivables del texto de
     la variante) no está implementado en la compuerta ni se midió.
   - `validate_skills.py` no acepta scope sobre `variantes/`; su regla que importaba
     (referencias citadas existen) quedó implementada directo en la compuerta.
   - La lista de críticas la define la propia variante; no se cruza contra
     `criterios/`.
   - `check_guard.py` (variante ejecutable de d-m-g) es heurística de expresiones
     regulares: un PASS no demuestra que la guarda cumpla la propiedad; ese brazo
     se lee con esa salvedad.

## Qué sigue (recomendación, no ejecutado)

- **unattended + answer-evals**: las tres formas pasaron compuerta + banda. Si se
  adopta una, FOCUS es la candidata natural (pierde ≤ +1 y deja el cuerpo en 394/763
  palabras con todo el original a un `references/` de distancia). La adopción exige
  lo que el pre-registro lista: subir `version`, el bloque `registro` de EVALS.md,
  plugin/marketplace y CHANGELOG, y solo ahí baja el trinquete de `size_budget.py`.
  No se instaló nada en este run: esa decisión es del dueño del tap.
- **d-m-g**: no se reduce. Su valor vive en la prosa incidente-por-incidente; si se
  quiere compactarla, primero hay que medir un canal menos ruidoso (más pedidos,
  criterios ancla-literal) — hoy no hay evidencia de que ninguna forma la preserve.
- Para el programa (Fase 4): la disciplina verificador-primero volvió a pagar — la
  compuerta determinista gratis detectó una violación de superficie que ningún
  autorreporte vio, y los criterios ciegos commiteados antes de correr marcaron la
  diferencia donde el criterio del autor era el más blando. El runner mínimo aún no
  está justificado por evidencia: lo que este run justifica es el patrón
  compuerta→brazos→regate→tabla, ya materializado en scripts que existen y corrieron.
