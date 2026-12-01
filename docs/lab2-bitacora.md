# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

**Fecha:** 30/11/2026

### Parte 0 · Equipo
Python 3.12.3 · Git 2.43.0 · gh 2.106.0 (sesión Liria18) · Docker 29.8.1 · Docker Compose v5.5.1 · GNU Make 4.3.
Docker Desktop con integración WSL: `oralab-26ai` aparece en `docker ps -a` (Exited), así que Ubuntu usa el Docker de Docker Desktop.

### Parte A · Repositorio y mínimos obligatorios
- Repositorio público Liria18/reservasalud con los 15 commits del equipo fundador y la etiqueta `lab2-inicio`.
- PR #2: plantilla de PR · PR #4: Dependabot (pip y github-actions) · PR #5: declaración de IA y evidencias E1, E2 y E2b.
- Ruleset «main protegida» (id 28420638): activo, sin bypass, rama por defecto, borrado y force push bloqueados, PR obligatorio con 0 aprobaciones (soft gate; se endurece en la Parte I).
- Revisora: ireneyss (colaboradora con permiso de escritura).
- Dependabot ha detectado 8 vulnerabilidades en main (4 altas, 1 moderada, 3 bajas); se revisan en la Parte I.
- Evidencias: E1 (versiones), E2 (push directo rechazado con GH013, código 1) y E2b (ruleset activo).

### Parte B · Puesta en marcha y dominio
- `make entorno` y `make arrancar`: PostgreSQL 17.12 y Mailpit 1.34.0 en estado healthy y la API levantada.
- **Puertos de mi compose.yaml** (distintos de la guía): API 18000, Mailpit web 18025, SMTP 11025, PostgreSQL 15432. Las pruebas (conftest.py) ya usan esos puertos.
- Reservas: cardiología 10:00 → Dra. Lucía Ferrer y, a la misma hora, Dr. Andrés Molina (fin +45 min); dermatología → Dr. Pablo Santos (fin +30 min). Historial correcto y un SMS por reserva en Mailpit (`34600111222@sms.reservasalud.test`). Evidencia E3.
- Rechazos probados (todos 422): traumatologia «Especialidad desconocida»; sábado «La consulta no abre en fin de semana»; 10:10 «Las citas empiezan cada 15 minutos»; 600-111-555 «Teléfono no válido».
- Reglas de negocio: reservar comprueba, en este orden, especialidad, datos del paciente, teléfono, formato de la fecha, pasado, fin de semana, múltiplo de 15 y horario de 08:00 a 19:30 (todo con 422), y devuelve 409 si no hay ningún profesional libre. cancelar devuelve 404 si la cita no existe, 409 si ya estaba cancelada, 409 si ya ha pasado y 409 si quedan menos de 24 h.
- Observación para la Parte E: la disponibilidad solo compara la hora de inicio exacta (`inicio = :i`), no el solapamiento de intervalos.
- Mapa de componentes: 3 flechas rojas desde ServicioCitas (PostgreSQL con create_engine, SMTP con smtplib.SMTP y reloj con datetime.now()), más el acoplamiento a FastAPI por HTTPException. Sin dobles, reservar no se puede probar sin Docker y las reglas que dependen de la hora no son deterministas.

### Qué me bloqueó y cómo lo resolví
- El zip no estaba descargado: lo descargué del aula virtual y lo copié desde /mnt/c.
- La API no está en el 8000 de la guía sino en el 18000: lo comprobé en compose.yaml y conftest.py.

### Parte C · Diagnóstico (01/12/2026)
**SonarQube Cloud (main, análisis automático) · E4**

| Medida | Valor |
|---|---|
| Lines of Code | 622 |
| Maintainability | A · 0 issues de mantenibilidad (27 en total: 9 de seguridad y 18 de fiabilidad High) |
| Technical Debt | 36 min |
| Technical Debt Ratio | 0,2 % |
| Security | 9 issues (rating E; 3 blocker) · 0 hotspots |
| Duplications | 0,0 % |

**Ruff · E5:** `ruff check src` da 1 error (B904 en la línea 79). V(G) con C901: crear_tablas 3 · reservar 13 · cancelar 5 · historial 2.
V(G)(cancelar) a mano = 4 if + 1 = 5, igual que Ruff. Sin controlar el reloj solo 3 de sus 5 caminos son deterministas. Umbral propuesto para el código nuevo: V(G) ≤ 10.

**Hotspots y bus factor · E5**

| Archivo | Cambios | Σ V(G) | Cambios × V(G) |
|---|---|---|---|
| servicio_citas.py | 10 | 23 | 230 |
| main.py | 3 | 5 | 15 |

Hotspot: servicio_citas.py (unas 15 veces más que main.py). El 80 % de sus cambios son de Marta Ruiz (8 de 10): bus factor 1. Solo 4 de los 15 commits siguen Conventional Commits.

**Ratio de deuda:** 36 min / (30 min/línea × 622 líneas) = 36 / 18 660 = 0,19 % ≈ 0,2 % → A. Coincide con el sqale_debt_ratio, pero no refleja el riesgo real (V(G) 13, hotspot, bus factor 1, sin pruebas y con una inyección SQL).

**Vulnerabilidad:** el historial concatena el teléfono en el SQL (servicio_citas.py:179). Con un teléfono manipulado, la API devolvió las 4 citas de todos los pacientes. SonarQube la marca como pythonsecurity:S3649, Blocker. Borrador de aviso privado GHSA-rg36-6j79-x53m: High, CVSS v4 8,7, CWE-89, plazo de 7 días según el plan (08/12/2026). Se corrige en la Parte E con una prueba en rojo y después en verde.

## Sesión 2 (Partes D a F)

**Fecha:** 01/12/2026

### Parte D · Plan de ACS v0.1 y ADR-0001
- PR #9: `docs/quality/PLAN-ACS.md` v0.1, con la línea base de la Parte C, los requisitos RC-1 a RC-5 (ISO/IEC 25010:2023 con GQM; RC-5 es el borrador del SLO para el Lab 5), los gates G0 a G6 con sus cinco elementos y 6 riesgos (R1: bus factor). ADR-0001: puertos y adaptadores frente a capas clásicas, solo E2E o reescribir.
- Revisión de @ireneyss con Conventional Comments (praise, question, suggestion y nitpick). Respondí y apliqué los cambios en el mismo PR: RC-3 de 50 ms queda como umbral provisional hasta medir E10, añadí las métricas DORA en §12 y el procedimiento break-glass en §7. Después aprobó y fusioné.

### Parte E · Caracterización y corrección de la inyección SQL
- PR #13 (`test:`): 32 casos de caracterización (18 funciones), con EP y BVA del horario (07:45, 08:00, 08:15, 10:00, 10:10, 19:15, 19:30 y 19:45, más el fin de semana). Revisión de Irene: reforcé dos pruebas (el historial con espacios compara el JSON completo y el 404 comprueba que no cambia nada más) y lo aprobó.
- Comportamientos sospechosos fijados, sin corregir: #10, citas solapadas (la de las 10:15 va a la misma cardióloga que la de las 10:00), y #11, cardiología a las 19:30 que termina a las 20:15.
- No determinista: la regla de las 24 h y «ya ha pasado» dependen de `datetime.now()`. Se probarán en la Parte G con RelojFijo.
- PR #15 (`fix(seguridad):`): consulta parametrizada en `historial`. E7a en rojo (código 1) → E7b en verde, y E6 con 33 casos en verde. Con el contenedor reconstruido, el ataque devuelve `[]`. El aviso GHSA-rg36-6j79-x53m quedó cerrado sin publicar, con la versión corregida 1.0.0.

### Parte F · Revisión estructural y revisión con IA
- PR #17: `docs/revision-estructural.md`, con 8 hallazgos propios (SRP, DIP, capa HTTP, OCP, DRY más `quit()` sin `finally`, long method, efecto lateral en el constructor y B904) y la auditoría de 13 comentarios de la IA: 9 correctos, 3 discutibles y 1 alucinación (citó «OWASP A03» para la inyección, que en el Top 10:2025 es A05). Dos afirmaciones comprobadas ejecutando: con el SMTP caído, HTTP 500 pero la cita queda guardada; el contenedor va en UTC (15:14 frente a 16:14 en Madrid).
- E8: la revisión de la IA tal cual (Claude, en el chat). Entrada 2 en `docs/lab2-ia.md`.

### Revisiones al compañero (F.4, criterio 7)
- Plan de ACS de @ireneyss, revisión con Conventional Comments: https://github.com/ireneyss/reservasalud/pull/9
- Caracterización de @ireneyss (praise, question sobre el reinicio de ids, suggestion de comprobar que el 404 no envía SMS y nitpick de comprobar `inicio` en los casos 201): https://github.com/ireneyss/reservasalud/pull/12
- Aprobaciones en sus PR #26 (gates G0 a G2) y #29 (pruebas de fuego): https://github.com/ireneyss/reservasalud/pull/26 y https://github.com/ireneyss/reservasalud/pull/29

### Qué me bloqueó y cómo lo resolví
- Los heredocs largos se ven mezclados en la terminal: compruebo cada archivo con `md5sum`.
- La rama de la corrección salía de la primera versión de las pruebas: la rehice desde `main` con `git cherry-pick` antes de abrir el PR, sin hacer ningún force push sobre un PR.
- `gh pr view --json reviewDecision` sale vacío mientras el ruleset pide 0 aprobaciones: compruebo las aprobaciones con la API de reviews.


## Sesión 3 (Partes G y H)

**Fecha:** 01/12/2026

### Parte G · Refactorización a puertos y adaptadores
- PR #20 (`refactor:`), con 5 commits, uno por paso, y la caracterización en verde (33) después de cada uno:
  - G.2: dominio (errores, modelos y puertos como `Protocol`).
  - G.3: casos de uso `ReservarCita`, `CancelarCita` y `ConsultarHistorial` (Entrada 3 de IA).
  - G.4: adaptadores SQL, SMTP (con `with`) y reloj.
  - G.5: raíz de composición en `api/app.py`.
  - G.6: borrado de `servicio_citas.py`.
- E9: los 5 commits, `No such file or directory` para el heredado y 33 passed.
- Decisión: `agenda.solapa()` compara solo la hora de inicio, igual que el heredado, así que el comportamiento del Issue #10 se mantiene a propósito. Los puertos por defecto de `dependencias_de_produccion` son los de mi `compose.yaml` (15432 y 11025).
- PR #22 (`test:`): 18 pruebas unitarias con fake (RepositorioEnMemoria), spy (NotificadorEspia) y stub (RelojFijo). La regla de las 24 h por fin es determinista: 24 h 1 min se permite, 24 h exactas se permiten (`<`) y 23 h 59 min se rechaza. `test_api.py` comprueba la traducción a 404, 409 y 422.
- Mediciones (E10a, 5 ejecuciones): caracterización 33 pruebas, 3,213 s → **97,4 ms/prueba**; unitarias 18 pruebas, 0,093 s → **5,1 ms/prueba**. E10b: 18 passed con la lista de contenedores vacía.
- Cálculo para 400 pruebas: todas de caracterización, 400 × 97,4 ms = 38,96 s; pirámide del 90 %, 0,9 × 400 × 5,1 + 0,1 × 400 × 97,4 = 5,73 s → unas **6,8 veces** más rápida. RC-3 se cumple (5,1 ms ≤ 50 ms y sin Docker).

### Parte H · La arquitectura como prueba
- Tres contratos de import-linter en `pyproject.toml` (capas y dos `forbidden`): 3 kept.
- Prueba de fuego (E11a): `import smtplib` y `from sqlalchemy import text` en `dominio/modelos.py` → 1 kept, **2 broken** y código 1. Se rompe también el contrato de los casos de uso sin tocar `aplicacion/`, por la dependencia transitiva `aplicacion → dominio.modelos → sqlalchemy`. Tras `git restore`, E11b: 3 kept, 0 broken.
- ADR-0002: import-linter frente a revisión manual, una prueba propia con `ast` o no hacer nada. Riesgo aceptado: `ignore_imports` sin justificar. PR #24.

### Qué me bloqueó y cómo lo resolví
- `ruff check src` fallaba por el B904 del archivo heredado mientras seguía existiendo: comprobé solo los paquetes nuevos hasta borrarlo en G.6.
- Para no repetir el lío de ramas de la Parte E, abrí la rama de las pruebas unitarias después de fusionar el PR de la refactorización.


## Sesión 4 (Partes I y J)

**Fecha:** 01/12/2026

### Parte I · Gates G0 a G3
- **G0** (`.pre-commit-config.yaml`, hooks fijados por SHA): la primera pasada corrigió espacios y saltos de línea en 4 documentos; la segunda, todo Passed. G0 bloqueó un commit real: Gitleaks marcó `sonar.projectKey` (identificador público) como `generic-api-key`. Lo resolví con `.gitleaksignore` por fingerprint y justificado, sin `--no-verify`.
- **G1 y G2** (`.github/workflows/calidad.yml`, `.semgrep/reservasalud.yml` y `sonar-project.properties`): análisis automático de SonarQube desactivado y `SONAR_TOKEN` como secreto.
  - Primer pipeline del PR #27: 3 jobs en verde y **Trivy en rojo**, con 4 HIGH en python-multipart 0.0.17 (E13a).
  - Nadie la usaba, así que la eliminé (`pip-compile`) y lo documenté en la ADR-0003. Con eso, 4 checks en verde (E13b).
- **G3**: CODEOWNERS (@Liria18 y @ireneyss) y el ruleset «main protegida» endurecido: 1 aprobación de un code owner, descartar aprobaciones antiguas, aprobación del último push, conversaciones resueltas y los 4 checks obligatorios con la rama al día.
- **Pruebas de fuego:**
  - E12a: Gitleaks bloquea un `ghp_…` falso.
  - E12b: import-linter bloquea `import sqlalchemy` en el dominio.
  - E14a: Semgrep bloquea con `sql-construida-con-cadenas` (PR #28); también falla la prueba de seguridad de la Parte E.
  - E14b y E14c: la fusión sin aprobación se rechaza, con `REVIEW_REQUIRED` (PR #29).
  - Los PR #28 y #29 se cerraron sin fusionar.

### Parte J · Revisión final y Release
- Antes de publicar, SonarQube marcaba en `main` 1 vulnerabilidad (`secrets:S6698`, Blocker): la contraseña de la URL por defecto en `api/app.py`, la misma que había señalado la revisión de la IA (E8, punto 2). La corregí en su propio PR (`fix(seguridad)`), con una prueba unitaria para mantener la cobertura del código nuevo. SonarQube quedó en 0 vulnerabilidades y seguridad A.
- Plan de ACS cerrado (PR #35): G0 a G3 «Implantado (Lab 2)» y columna v1.0.0 de §12 rellena:

  | Métrica | v0.9 | v1.0.0 |
  |---|---|---|
  | V(G) máxima | 13 | 8 |
  | Pruebas | 1 | 52 |
  | Cobertura | sin medir | 99,3 % |
  | Contratos de arquitectura | 0 | 3 cumplidos |
  | Vulnerabilidades altas | 1 | 0 |
  | CVE altas en dependencias | 4 | 0 |
  | Deuda | 0,2 % | 0,0 % |
  | Security issues | 9 (E) | 0 (A) |

  RC-3 confirmado (5,1 ms/prueba). `pyproject.toml` en la versión 1.0.0.
- `scripts/verificar_lab2.sh`: 31 OK y solo faltaba la E15, que se guarda después de la Release.
- Release **v1.0.0** con notas generadas a partir de los PR y el paquete `evidencias-lab2-E025.tar.gz` con su `.sha256` adjuntos: https://github.com/Liria18/reservasalud/releases/tag/v1.0.0 (E15).

### Qué me bloqueó y cómo lo resolví
- Semgrep tardó 6 minutos en una ejecución (el runner estaba lento); no hizo falta relanzarlo.
- En la prueba de G0 con import-linter, el hook de Ruff habría borrado el import sin usar antes de que llegara import-linter: añadí `# noqa: F401` para que la prueba fuera válida.
