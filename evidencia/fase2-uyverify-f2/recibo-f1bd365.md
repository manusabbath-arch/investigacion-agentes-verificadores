# Recibo de revisión: f1bd365 (adopción de las formas FOCUS medidas en UYVerify F2)

veredicto: cambios
autor_modelo: gpt-5.6-terra (cuerpos de las skills) + glm-5.3 (ediciones de adopción)
revisor_modelo: deepseek-v4.1-flash
arreglado-en: c4d185895997fc7ad12cf66ffd76691b0d32c22d

## Qué se revisó

Revisión independiente de solo lectura sobre el commit f1bd365 en el worktree
uyverify-f2: adopción de las formas FOCUS de unattended-run-verification (1.4.0) y
answer-evals-anchored-to-source (1.2.0), medidas en evals/runs/2026-11-30-uyverify-f2/.
El revisor usó `git show`/`git diff`/`wc`/`grep`/`diff` en modo lectura contra el
commit padre, y comparó los SKILL.md instalados contra las variantes medidas.

## Hallazgos y su resolución

1. **El commit instala el SKILL.md de la variante pero pedía verificar el resto
   del árbol** (referencias y scripts compartidos entre variante medida e
   instalado). **Resuelto con evidencia, sin cambio de código**: diff de los cinco
   archivos compartidos (heartbeat-schedule-backup, source-freshness,
   vendor-gap-evidence, literatura-evals-2026, scorer-and-runs) — idénticos
   byte a byte; los scripts `.py` idénticos (solo difieren los `.pyc` de caché,
   ruido de compilación). El árbol instalado es el medido, completo.
2. **«Movido textual» era una afirmación inflada**: cuatro citas de-pathadas por
   regla de un solo nivel y una frase reescrita (la cita a designing-mechanical-guards),
   sin declarar. **Arreglado en c4d1858**: los encabezados declaran las adaptaciones
   de la adopción una por una.
3. **Rutas `references/` dentro de las referencias instaladas**: verificado falso
   en el árbol instalado — cero rutas `references/` dentro de archivos de
   references/; `validate_skills.py` 28/0 garantiza la regla de un solo nivel.
   (El revisor leyó probablemente la copia del run dir, que conserva las rutas
   originales como evidencia, correctly intacta.)
4. **Versiones equivocadas en los encabezados** (citaban la versión nueva en vez
   de la previa). **Arreglado en c4d1858**: guia-original-movida cita v1.3.0,
   contenido-original cita v1.1.0.
5. **catalogos-y-listas.md sin procedencia**. **Arreglado en c4d1858**: el
   encabezado nombra las secciones de origen (1, 2 y Verificación del cuerpo
   original v1.1.0).

Lo que ya cuadraba según el revisor: los 7 archivos del commit y nada más,
descriptions idénticas byte a byte al padre, frontmatter solo cambia version,
filas de registro de EVALS.md, y toda referencia citada desde los SKILL.md existe.

## Lo que este recibo no afirma

- El revisor no ejecutó validate_skills.py, size_budget.py ni pytest; el 28/0, los
  budgets y los 276 tests (con las dependencias del CI) los corrió el orquestador.
- El revisor no juzga la validez del experimento F2 ni si las formas FOCUS son
  buenas: eso lo midió el run y lo lee LECTURA.md.
- No se verificó que las skills funcionen instaladas: la F2 no midió activación y
  la description no cambió.
- Los ids de modelo son declaraciones, no pruebas (el protocolo lo advierte); el
  autor es mixto por diseño: los cuerpos los escribió gpt-5.6-terra vía codex, las
  ediciones de adopción las hizo el orquestador (glm-5.3).
- La revisión de claude-sonnet-5-5 que se intentó primero no ocurrió: la CLI
  estaba sin crédito (límite de 5 horas); el revisor efectivo fue deepseek.
