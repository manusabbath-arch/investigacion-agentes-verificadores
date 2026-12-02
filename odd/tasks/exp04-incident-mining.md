# EXP-04 Historical Defect Mining (+ Phase 0 consolidation)
Branch: exp/04-incident-mining. Delivery: ask-on-risk. Runner: none (measurement experiment; evidence = git diffs + reproduced tests).
Engram mirror: PENDING (engram resolves cwd=/home/mamba, not this repo).

## Specs
- S1 Phase 0: "Verifica el estado actual de los seis defectos identificados en UYDataFuzz" and "Resuelve las inconsistencias documentales."
- S2 EXP-04: "Identifica hasta 30 commits candidatos relacionados con defectos, regresiones, incidentes o correcciones de controles." Per confirmed case record: repo and commit, affected version, violated contract, observable behavior, root cause, fix, existing regression, abstract pattern, transfer possibility, evidence level.
- S3 "No clasifiques cambios de estilo, mejoras opcionales o refactorizaciones como defectos." / "No contabilizaría un commit como incidente simplemente porque su mensaje contiene la palabra `fix`."
- S4 Pre-register before executing; budget USD 0-3; read-only on source repos.

## Tasks
- T1 S1 inline: README correction 3 superseded; 3538402 verified NOT in origin/main. done
- T2 S4 inline: PRE-REGISTRO.md + deterministic sample (pool.json, muestra.json). done
- T3 S2-S3 delegated (mapping trigger: 30 diffs across 4 repos exceed inline budget): 4 read-only classifiers, one per repo. done (87 api calls, 4.5 min)
- T4 S2 inline: spot-check >=4 classifications, aggregate metrics, write catalog + EXP-05 seeds. done (RESULTADOS.md, catalogo.json)

## Log
- L1 (01/12/2026) user: "respecto a como avanzar estoy de acuerdo con tu enfoque y criterio, podes avanzar segun mejor recomiendes" (approved Phase 0 + EXP-04, USD 0-3, read-only on source repos).
- L2 Firecrawl wired as Hermes web.extract_backend; abstracts of 2611.15596 and 2510.09907 confirm the reported figures.
- L3 Results: precision 24/30, 11/24 defects in controls; spot-check 4 labels 0 discrepancies, 3 E3 re-run confirmed; editable-install trap found (PYTHONPATH=src required). Next: pre-register EXP-05 with seeds AUSENTE-COMO-OK, CONTROL-INCOMPLETO, FECHAS, PROCEDENCIA.
- L4 (01/12/2026) user: "podes avanzar segun mejor recomiendes en profundidad". EXP-05 run under the same feature doc (pre-reg 1f7ecc2, detector outputs 3cb48ac). T arm 2/2 confirmed, C arm 3/4 confirmed, overlap 0; detectors useful as localizer, not as discriminator. Exploratory: work-bench gastado() cap counts unknown cost as 0. Next: decide whether to fix the 6 confirmed defects in their repos (local branches) and report them.
