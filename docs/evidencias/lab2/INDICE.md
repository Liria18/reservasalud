# Índice de evidencias · Lab 2 · E025

| ID | Qué demuestra | Archivo | Commit | Enlace (PR, ejecución del pipeline o Release) |
|---|---|---|---|---|
| E1 | Versiones del equipo | [E1_20261130T193329Z.txt](E1_20261130T193329Z.txt) | `75f5801` |  |
| E2 | Push directo a main rechazado por el ruleset | [E2_20261130T193329Z.txt](E2_20261130T193329Z.txt) | `372d3b2` | Rechazo de GitHub en la propia evidencia (push directo) |
| E2b | Ruleset activo en el repositorio | [E2b_20261130T193332Z.txt](E2b_20261130T193332Z.txt) | `75f5801` | https://github.com/Liria18/reservasalud/rules/28420638 |
| E3 | Reserva creada, historial y SMS en Mailpit | [E3_20261130T194704Z.txt](E3_20261130T194704Z.txt) | `90a4f3d` |  |
| E4 | Línea base de SonarQube Cloud en main | [E4_20261201T092306Z.txt](E4_20261201T092306Z.txt) | `aabad04` |  |
| E5 | Hotspots y bus factor del historial; V(G) con Ruff | [E5_20261201T141948Z.txt](E5_20261201T141948Z.txt) | `aabad04` |  |
| E7a | Prueba de inyección SQL en rojo antes de corregir | [E7a_20261201T144948Z.txt](E7a_20261201T144948Z.txt) | `bbb54c8` |  |
| E7b | Prueba de inyección SQL en verde tras la consulta parametrizada | [E7b_20261201T145031Z.txt](E7b_20261201T145031Z.txt) | `bbb54c8` |  |
| E6 | Suite de caracterización completa en verde | [E6_20261201T145032Z.txt](E6_20261201T145032Z.txt) | `bbb54c8` |  |
| E6 | Suite de caracterización completa en verde (versión final tras la revisión) | [E6_20261201T145849Z.txt](E6_20261201T145849Z.txt) | `821b015` |  |
| E8 | Revisión de la IA tal cual (Claude, en el chat, no en un PR) y su auditoría en docs/revision-estructural.md | [E8_revision-ia.md](E8_revision-ia.md) | `abfed7a` | Chat (sin enlace): prompt literal en docs/lab2-ia.md, Entrada 2 |
| E9 | Refactorización por pasos y caracterización en verde sin el servicio heredado | [E9_20261201T163914Z.txt](E9_20261201T163914Z.txt) | `e840caa` |  |
| E10a | Medición: cinco ejecuciones de cada suite | [E10a_20261201T164552Z.txt](E10a_20261201T164552Z.txt) | `c90d47b` |  |
| E10b | Pruebas unitarias en verde con Docker parado | [E10b_20261201T164618Z.txt](E10b_20261201T164618Z.txt) | `c90d47b` |  |
| E11a | Prueba de fuego: dos contratos rotos | [E11a_20261201T165449Z.txt](E11a_20261201T165449Z.txt) | `694a141` |  |
| E11b | Tres contratos de arquitectura cumplidos | [E11b_20261201T165449Z.txt](E11b_20261201T165449Z.txt) | `694a141` |  |
| E13a | G1 en rojo: Trivy bloquea la CVE de python-multipart | [E13a_20261201T174425Z.txt](E13a_20261201T174425Z.txt) | `1976153` | https://github.com/Liria18/reservasalud/actions/runs/46700211769 · PR https://github.com/Liria18/reservasalud/pull/27 |
| E13b | G1 y G2 en verde: cuatro checks superados | [E13b_20261201T180053Z.txt](E13b_20261201T180053Z.txt) | `2ed4343` | https://github.com/Liria18/reservasalud/actions/runs/46708621987 · PR https://github.com/Liria18/reservasalud/pull/27 |
| E12a | G0: Gitleaks bloquea un secreto | [E12a_20261201T181336Z.txt](E12a_20261201T181336Z.txt) | `ef96a88` | Local: hook de pre-commit (G0), commit no creado |
| E12b | G0: import-linter bloquea un import prohibido | [E12b_20261201T181337Z.txt](E12b_20261201T181337Z.txt) | `ef96a88` | Local: hook de pre-commit (G0), commit no creado |
| E14a | G1: Semgrep bloquea SQL construido con cadenas | [E14a_20261201T181649Z.txt](E14a_20261201T181649Z.txt) | `4c0f4d2` | https://github.com/Liria18/reservasalud/actions/runs/46712733313 · PR https://github.com/Liria18/reservasalud/pull/28 (cerrado sin fusionar) |
| E14b | G3: la fusión sin aprobación se rechaza | [E14b_20261201T181816Z.txt](E14b_20261201T181816Z.txt) | `0b9c733` | https://github.com/Liria18/reservasalud/pull/29 (cerrado sin fusionar) |
| E14c | G3: estado del PR sin aprobación | [E14c_20261201T181817Z.txt](E14c_20261201T181817Z.txt) | `0b9c733` | https://github.com/Liria18/reservasalud/pull/29 (cerrado sin fusionar) |
| E15 | Release v1.0.0 con notas y paquete de evidencias | [E15_20261201T184207Z.txt](E15_20261201T184207Z.txt) | `2290194` | https://github.com/Liria18/reservasalud/releases/tag/v1.0.0 |
