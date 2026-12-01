# Plan de ACS · ReservaSalud · citas-api · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-01 | E025 (responsable de calidad de citas-api) | Primera versión: alcance con la línea base medida (Parte C), requisitos RC-1 a RC-5, marco normativo, roles, Definition of Done, inicio de la estrategia de pruebas, gates G0 a G6, seguridad, línea base de métricas, riesgos y revisión. Ajustes tras la revisión del PR #9: RC-3 provisional, métricas DORA y procedimiento break-glass |
| 0.1 (cierre Lab 2) | 2026-12-01 | E025 | G0 a G3 implantados y probados (E2, E12 a E14); columna v1.0.0 de §12; RC-3 confirmado con E10 (5,1 ms/prueba); dependencias sin uso eliminadas (ADR-0003); sin credenciales en el código (S6698) |

## 1. Propósito, alcance y contexto  ·  Lab 2

**Producto.** `citas-api` es el servicio HTTP (FastAPI + PostgreSQL) con el que ReservaSalud, una plataforma SaaS de citas médicas para clínicas privadas en España, reserva, cancela y consulta citas, y avisa al paciente por SMS (correo convertido en SMS por una pasarela). Versión de partida: 0.9, escrita en un fin de semana para la demo de la clínica piloto. Está en producción.

**Usuarios.** Pacientes, a través de la web y la app, que reservan, cancelan y consultan su historial; personal de recepción de las clínicas; y, de forma indirecta, los profesionales sanitarios, cuya agenda depende del servicio.

**Alcance de este plan.** Solo `citas-api` (código en `src/citas_api/`, pruebas, pipeline y configuración de este repositorio). Pagos, portal web y asistente de IA entran en el Lab 3.

**Línea base medida (Parte C, 01/12/2026, commit `aabad04`, evidencias E4 y E5).**

| Indicador | Valor de partida | Fuente |
|---|---|---|
| Líneas de código | 622 | SonarQube Cloud (E4) |
| Deuda técnica / ratio | 36 min / 0,2 % (mantenibilidad A, 0 issues) | SonarQube Cloud (E4) |
| Security issues / hotspots | 9 (rating E, 3 Blocker, entre ellas la inyección SQL S3649) / 0 | SonarQube Cloud |
| Reliability issues | 18 (todas High) | SonarQube Cloud |
| V(G) máxima | 13 (`reservar`); suma del archivo, 23 | Ruff C901 (E5) |
| Hotspot | `servicio_citas.py`: 10 cambios × 23 = 230 (main.py: 15) | git log (E5) |
| Bus factor de `servicio_citas.py` | 1 (el 80 % de los cambios son de una persona) | git shortlog (E5) |
| Pruebas automáticas / cobertura | 1 prueba de ejemplo / sin medir | Repositorio |
| Vulnerabilidad abierta | Inyección SQL en el historial (High, CVSS v4 8,7), GHSA-rg36-6j79-x53m | C.5 |
| Dependencias vulnerables | 8 alertas de Dependabot (4 altas: python-multipart 0.0.17) | Dependabot |
| Mensajes Conventional Commits | 4 de 15 | git log |

**Características críticas (ISO/IEC 25010:2023).** El plan de ReservaSalud (Tema 3, §3.8.4) marca como críticas la **seguridad**, la **fiabilidad** y la **capacidad de interacción**. Para `citas-api` se añade la **mantenibilidad**, porque es lo que el diagnóstico muestra que falla: el ratio de deuda (0,2 %) no ve el diseño acoplado, la complejidad ni el bus factor de 1.

**Requisitos de calidad medibles (GQM).**

| ID | Característica · subcaracterística | Objetivo → pregunta | Requisito medible | Cómo se mide (evidencia) | Línea base |
|---|---|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | Proteger los datos de salud → ¿hay vulnerabilidades graves abiertas? | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2, Dependabot y avisos GHSA | 1 inyección SQL alta y 4 CVE altas |
| RC-2 | Mantenibilidad · Modularidad | Que la arquitectura no se degrade → ¿respeta el código las capas? | 0 contratos de arquitectura rotos en main | import-linter en G0 y G1 | Sin contratos (todo en una clase) |
| RC-3 | Mantenibilidad · Capacidad para ser probado | Poder cambiar las reglas sin miedo → ¿se prueban sin infraestructura y de forma determinista? | Las reglas de reservar y cancelar se prueban con dobles: suite unitaria en verde con Docker parado, ≤ 50 ms por prueba de media (confirmado con E10: 5,1 ms de media) y 0 pruebas que dependan del reloj real | `pytest -m "not caracterizacion"` con los contenedores parados y `scripts/medir_suites.sh` (E10) | 0 pruebas unitarias; 2 de los 5 caminos de `cancelar` no se pueden probar de forma determinista |
| RC-4 | Mantenibilidad · Capacidad para ser analizado y modificado | No empeorar al cambiar → ¿el código nuevo es simple y está probado? | Código nuevo: V(G) ≤ 10 por función, cobertura ≥ 80 %, 0 issues nuevos y duplicación ≤ 3 % | Ruff C901 en G0 y G1; quality gate «Sonar way» en G2 | V(G) máxima 13; cobertura 0 % |
| RC-5 | Fiabilidad · Disponibilidad; Eficiencia de desempeño · Comportamiento temporal | Que reservar funcione → ¿cuántas reservas fallan o tardan? | *(Borrador, se medirá en el Lab 5)* SLO «Reservar cita»: ≥ 99,5 % de `POST /citas` sin error 5xx y p95 < 800 ms en una ventana de 28 días | Métricas y trazas en producción (Lab 5) | No medible todavía: no hay observabilidad |

Justificación de los umbrales con la línea base:
- RC-1 usa los plazos del plan, porque hoy hay una vulnerabilidad alta confirmada.
- RC-3 fija 50 ms porque una prueba con dobles no toca la red, y así distingue claramente las unitarias de las de caracterización. Es un umbral provisional: se fijará con la media medida en E10 (Parte G, `scripts/medir_suites.sh`) y, si hace falta, se ajustará en la v0.2, dejando constancia en la tabla de versiones.
- RC-4 usa V(G) ≤ 10, el umbral clásico de McCabe y el valor por defecto de Ruff: solo `reservar` (13) lo supera hoy. El resto de condiciones son las de «Sonar way» sobre código nuevo («Clean as You Code»).
- RC-5 es un borrador: no se copia el SLO del plan v3.2 porque citas-api todavía no tiene datos de producción.

## 2. Marco normativo  ·  Lab 2

- **RGPD (Reglamento (UE) 2016/679).** Las citas revelan datos de salud, que son categoría especial (art. 9). Consecuencias para el equipo:
  - **Pruebas:** solo con datos ficticios (`Paciente Prueba…`, teléfonos inventados), nunca copias de producción.
  - **Registros:** sin nombre ni teléfono en claro en los logs.
  - **IA:** nunca se pega en un asistente de IA un dato real de paciente; el código y los datos del repositorio son ficticios.
  - **EIPD:** por tratarse de datos de salud a escala, hace falta una evaluación de impacto (art. 35).
  - **Brechas:** una brecha como la inyección SQL de C.5 se notifica a la AEPD en 72 h (art. 33) si se explota. Por eso los avisos de seguridad se gestionan en privado (GHSA).
- **CRA (Reglamento (UE) 2024/2847) frente a NIS2 (Directiva (UE) 2022/2555).** Como vimos en la Práctica 2, el CRA regula productos con elementos digitales que se comercializan. Un SaaS puro como `citas-api` queda en principio fuera, salvo que sea la solución de tratamiento remoto de un producto. Lo relevante es NIS2:
  - ReservaSalud presta un servicio TIC al sector sanitario.
  - Si supera el umbral de mediana empresa estará obligada directamente.
  - Aunque no lo supere, sus clientes sujetos a NIS2 le exigirán por contrato medidas de seguridad en la cadena de suministro (art. 21.2.d).

  Este plan adopta desde ya esas medidas: SAST, SCA, gestión de vulnerabilidades con plazos y respuesta a incidentes.
- **ENS (RD 311/2022).** Solo si una clínica o un servicio de salud público contrata el SaaS. Se revisará en el Lab 4.
- **AI Act (Reglamento (UE) 2024/1689).** El plan del Tema 3 clasifica la IA de sugerencia de huecos como de **riesgo mínimo**. En el Lab 3 se comprobará si esa clasificación se mantiene:
  - si sugiere huecos a pacientes, aplica la transparencia del art. 50;
  - si llegara a priorizar el acceso a la asistencia sanitaria, habría que revisar el anexo III.

## 3. Organización y roles  ·  Lab 2

| Actividad | Autor (responsable de calidad, E025, @Liria18) | Revisora asignada (@ireneyss) | Profesor (Tech Lead) |
|---|---|---|---|
| Escribir código, pruebas y documentación | R/A | C | I |
| Revisar y aprobar PR (G3) | — | R | A |
| Mantener el pipeline y los gates | R | C | A |
| Cambiar este plan | R | C (revisa el PR) | A (aprueba la versión) |
| Triaje y corrección de vulnerabilidades | R | C | A |
| Excepción a un gate (break-glass) | R (la pide y la registra) | C | A (la autoriza) |

R = responsable, A = aprueba y rinde cuentas, C = consultado, I = informado. CODEOWNERS (Parte I) asigna como propietarios a @Liria18 y a @ireneyss. Como GitHub no permite que el autor apruebe su propio PR, la aprobación siempre es de otra persona.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5

Pendiente (Lab 5). Borrador del SLO en RC-5.

## 5. Estándares y Definition of Done  ·  Lab 2

Un PR está terminado cuando:
1. El título y los commits siguen **Conventional Commits** (`feat`, `fix`, `test`, `refactor`, `docs`, `ci`, `build`, `chore`) y los commits los hace el autor desde su terminal, sin coautores de IA.
2. Enlaza su **Issue** (`Closes #N`) y la **plantilla de PR** está rellena, con el impacto en los gates y en la arquitectura.
3. **G0 a G3 están en verde**: pre-commit sin errores, los cuatro checks de CI superados, el quality gate aprobado y una aprobación de un code owner con las conversaciones resueltas.
4. La **suite de caracterización sigue en verde**. Un cambio de comportamiento intencionado lleva su propia prueba y va en un PR separado de cualquier refactorización.
5. Toda regla nueva o corregida tiene una prueba que la fija. Toda decisión de arquitectura tiene su **ADR**.
6. **Uso responsable de la IA**: lo relevante se registra en `docs/lab2-ia.md` con el prompt literal, y nunca se usan datos reales de pacientes.
7. Sin datos personales reales, sin secretos en el código y sin `git push --force` ni `--no-verify`.

Estilo: Ruff con las reglas de `pyproject.toml` (E, F, W, I, B, UP) y `ruff format`. Revisión con Conventional Comments (`issue (blocking)`, `suggestion`, `question`, `nitpick`).

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

Inicio. Se quiere una **pirámide**:
- **Base:** pruebas unitarias del dominio y de los casos de uso con dobles (fake de repositorio, spy de notificaciones y stub de reloj). Se ejecutan sin Docker, en milisegundos, y deben ser la mayoría (objetivo ≥ 70 % de las pruebas).
- **Centro:** pruebas de caracterización e integración contra PostgreSQL y Mailpit reales en Docker. Fijan el comportamiento de la versión 0.9 y protegen la refactorización.
- **Vértice:** unas pocas pruebas de extremo a extremo (Lab 3).

Técnicas de diseño de casos: partición de equivalencia y valores límite (horario, 24 h). Datos ficticios y relativos a la fecha actual (`dia_laborable()`), o reloj fijo en las unitarias. La cobertura del código nuevo (≥ 80 %) la mide G2. En el Lab 3 se completa con mutación, propiedades, contratos y E2E.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 · Pre-commit | Estilo, formato, secretos y arquitectura antes de cada commit | 0 errores de Ruff, 0 secretos (Gitleaks), 0 contratos rotos (import-linter), YAML/TOML válidos, archivos < 500 KB | Hard local: el commit no se crea. `--no-verify` solo con break-glass | Autor | `.pre-commit-config.yaml`; E12a y E12b | **Implantado (Lab 2)** |
| G1 · Integración en cada PR | Build, estilo, arquitectura, pruebas, SAST y SCA | 100 % de las pruebas en verde; 0 hallazgos ERROR de Semgrep (p/python y reglas propias); 0 CVE HIGH/CRITICAL con corrección disponible (Trivy) | Hard: checks obligatorios del ruleset | Autor (corrige); Tech Lead (mantiene el pipeline) | `.github/workflows/calidad.yml`; E13a, E13b y E14a | **Implantado (Lab 2)** |
| G2 · Calidad del código nuevo | Quality gate «Sonar way» (Clean as You Code) | Código nuevo: 0 issues nuevos, 100 % de hotspots revisados, cobertura ≥ 80 %, duplicación ≤ 3 % | Hard: check obligatorio con `sonar.qualitygate.wait=true` | Autor | `sonar-project.properties`; check «G2 · SonarQube Cloud»; E13b | **Implantado (Lab 2)** |
| G3 · Revisión | Aprobación de un propietario del código | ≥ 1 aprobación de un code owner sobre el último push, sin conversaciones abiertas y con la rama al día | Hard: ruleset de main | Revisora asignada | `.github/CODEOWNERS`, ruleset «main protegida»; E14b y E14c | **Implantado (Lab 2)** |
| G4 · Artefacto y despliegue | Imagen firmada, escaneada y desplegada por GitOps | A definir en el Lab 4 | Hard | Tech Lead | — | Planificado (Lab 4) |
| G5 · Pruebas avanzadas | E2E, mutación, contratos y evaluación del asistente de IA | A definir en el Lab 3 | Soft → hard | Autor | — | Planificado (Lab 3) |
| G6 · Producción | Canary y presupuesto de error del SLO | A definir en el Lab 5 | Hard (rollback automático) | Tech Lead | — | Planificado (Lab 5) |

Siguiendo el Tema 3 (§3.8.5), los gates entran de forma progresiva. El ruleset empezó en modo blando (PR obligatorio, 0 aprobaciones) y se endurece en la Parte I, cuando los checks ya se han visto funcionar.

**Procedimiento de excepción (break-glass).** Saltarse un gate (por ejemplo, `git commit --no-verify` en G0 o fusionar con un check en rojo) solo se permite ante una emergencia de producción y con la autorización del Tech Lead:
1. Antes de saltarlo (o, si no es posible, en las 24 h siguientes) se abre un Issue con la etiqueta `break-glass` que indica el gate, el motivo, el PR o commit afectado, el riesgo aceptado y quién lo autoriza.
2. El PR enlaza ese Issue en el apartado «Quality gates» de su plantilla.
3. En un plazo máximo de 7 días se abre un PR que vuelve a dejar el gate en verde y cierra el Issue.
4. Las excepciones del periodo se revisan en cada revisión del plan (§14).

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

**Plazos de corrección** (desde que se confirma la vulnerabilidad; plan de ReservaSalud, Tema 3 §3.8.4):

| Severidad | Plazo |
|---|---|
| Crítica | 48 h |
| Alta | 7 días |
| Media / baja | Propuesta v0.1: 30 días / siguiente versión (se revisará en v0.2) |

Las vulnerabilidades se documentan en un **aviso de seguridad privado** (GHSA), nunca en un Issue público. La primera es GHSA-rg36-6j79-x53m (inyección SQL, alta, plazo hasta el 08/12/2026).

**Controles al terminar el Lab 2:**
- SAST con Semgrep: p/python más la regla propia `sql-construida-con-cadenas` (CWE-89).
- SCA con Trivy en G1, más Dependabot (alertas y actualizaciones de seguridad agrupadas).
- Secretos: Gitleaks en G0, y secret scanning y push protection en GitHub.
- SonarQube Cloud: vulnerabilidades y hotspots.
- Acciones de GitHub y hooks de pre-commit fijados por SHA, y lockfile `requirements.txt` con versiones exactas.
- `permissions: contents: read` en el workflow.
- Las dependencias sin uso se eliminan, con su ADR.

## 9. Despliegue y gestión de cambios  ·  Lab 4

Pendiente (Lab 4).

## 10. Observabilidad e incidentes  ·  Lab 5

Pendiente (Lab 5).

## 11. Fiabilidad y resiliencia  ·  Lab 5

Pendiente (Lab 5).

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Línea base v0.9 (01/12/2026) | v1.0.0 (Parte J) |
|---|---|---|
| V(G) máxima (Ruff C901) | 13 (`reservar`) | 8 (`validar_solicitud`) |
| Pruebas automáticas (casos) | 1 | 52 (33 de caracterización + 19 unitarias) |
| Cobertura | Sin medir | 99,3 % (SonarQube Cloud) |
| Contratos de arquitectura | 0 | 3 cumplidos, 0 rotos (import-linter) |
| Vulnerabilidades altas/críticas abiertas (código) | 1 (inyección SQL) | 0 (inyección corregida en #15; credencial por defecto S6698 eliminada) |
| CVE altas en dependencias | 4 (python-multipart 0.0.17) | 0 (dependencia eliminada, ADR-0003; 0 alertas de Dependabot) |
| Ratio de deuda técnica (SonarQube) | 0,2 % (A) | 0,0 % (A, 0 min) |
| Security issues (SonarQube) | 9 (rating E) | 0 (rating A) |
| Bus factor de `servicio_citas.py` | 1 (80 % de una persona) | Archivo eliminado. En `src/` el 95 % de las líneas son de E025 (bus factor 1, ahora mitigado con 33 pruebas de caracterización, 3 ADR y CODEOWNERS con 2 propietarios) |
| Commits con Conventional Commits | 4 de 15 | 16 de 18 desde `lab2-inicio` (los 2 restantes son merge commits de GitHub) |
| Lead time for changes (DORA) | Sin medir (Lab 5) | |
| Change failure rate (DORA) | Sin medir (Lab 5) | |

Las métricas de entrega (DORA) se medirán desde el Lab 5, cuando haya despliegues. Se dejan ya en la tabla para que se vea qué se va a medir.

## 13. Riesgos  ·  Lab 2

| ID | Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|---|
| R1 | **Bus factor 1**: la única persona que entiende `servicio_citas.py` (el 80 % de sus cambios) deja la empresa | Alta (ya ha avisado) | Alto | Fijar su conocimiento en pruebas de caracterización (Parte E) y en ADR; sesiones de traspaso antes de su salida; CODEOWNERS con dos propietarios y revisión obligatoria (G3) |
| R2 | Fuga de datos de salud por la inyección SQL u otra vulnerabilidad | Media (confirmada y explotable sin autenticación) | Muy alto (RGPD, notificación a la AEPD, reputación) | Corrección con prueba de regresión (Parte E), aviso privado GHSA, regla propia de Semgrep en G1 y plazos de §8 |
| R3 | La refactorización cambia el comportamiento sin que nadie lo note | Media | Alto | Suite de caracterización (≥ 25 casos) antes de tocar el código, pasos pequeños con un commit cada uno, y refactorización y corrección en PR distintos |
| R4 | Dependencias con CVE conocidas (4 altas en python-multipart) | Alta | Medio | Trivy bloquea en G1, Dependabot vigila a diario y las dependencias sin uso se eliminan (ADR-0003) |
| R5 | Pruebas no deterministas porque las reglas dependen del reloj real | Alta | Medio | Puerto `Reloj` y stub `RelojFijo` (Parte G); en la caracterización, fechas relativas con `dia_laborable()` |
| R6 | La revisora asignada no está disponible y los PR se bloquean en G3 | Media | Medio | Avisar con antelación y, como último recurso, que el Tech Lead apruebe dejándolo registrado (break-glass) |

## 14. Mejora continua y revisión  ·  Lab 2

- **Frecuencia:** al final de cada laboratorio (v0.1 → v1.0 en el Lab 5) y de forma extraordinaria tras cualquier vulnerabilidad alta o crítica o tras un incidente.
- **Quién aprueba:** el responsable de calidad propone el cambio por PR; lo revisa la revisora asignada (G3) y aprueba la versión el Tech Lead.
- **Dónde queda el historial:** en la tabla de versiones de este documento y en el historial de Git de `docs/quality/PLAN-ACS.md`. Cada versión enlaza con las evidencias de `docs/evidencias/` y con las ADR de `docs/adr/`.
