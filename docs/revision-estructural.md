# Revisión estructural de `servicio_citas.py` · Lab 2 · Parte F

Revisión de `src/citas_api/servicio_citas.py` (versión de `main` tras el PR #15) con los code smells y los principios SOLID del Tema 2 (§2.5), escrita como comentarios de un PR con Conventional Comments (Tema 2, §2.2).

## 1. Revisión propia (SOLID y code smells)

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| SRP · God class | `ServicioCitas` (29-202) | Alta | **issue (blocking):** la clase valida la solicitud, crea el esquema, persiste con SQL, decide qué profesional atiende, envía SMS y devuelve errores HTTP. Son seis motivos para cambiar en una sola clase, y por eso es el hotspot (230). Propongo separar dominio, casos de uso y adaptadores (ADR-0001). |
| DIP · dependencias creadas dentro | `create_engine` (35), `smtplib.SMTP` (131 y 172), `datetime.now()` (80, 153 y 155) | Alta | **issue (blocking):** el servicio crea sus dependencias concretas en lugar de recibirlas. No se pueden sustituir por dobles, así que ninguna regla se prueba sin Docker, y la regla de las 24 h no es determinista (Parte E). Propongo puertos `RepositorioCitas`, `Notificador` y `Reloj` inyectados por el constructor. |
| Capa de negocio que conoce HTTP | `HTTPException` (12, 70-87, 111, 150-157) | Media | **issue (non-blocking):** la lógica de negocio lanza `HTTPException` con códigos 404/409/422; si mañana se llama desde una cola o un CLI, los errores no tienen sentido. Propongo errores de dominio (`DatosNoValidos`, `SinDisponibilidad`…) y que la capa api los traduzca a HTTP en un único sitio. |
| OCP · dos fuentes de verdad | `DURACIONES` (15) frente a `if esp == "cardiologia"` (88-91) | Media | **issue (non-blocking):** la duración está en el diccionario y otra vez en un `if`. Si se añade una especialidad de 60 minutos y alguien solo actualiza `DURACIONES`, la cita durará 30 minutos sin que nada falle. Propongo calcular siempre `inicio + timedelta(minutes=DURACIONES[esp])`. |
| DRY · envío de SMS duplicado | `reservar` (122-133) y `cancelar` (163-174) | Media | **suggestion:** el bloque `EmailMessage` + `smtplib.SMTP` + `send_message` + `quit` se repite casi igual. Además, si `send_message` lanza una excepción, `quit()` no se llama y la conexión queda abierta. Propongo un único `Notificador.enviar(telefono, asunto, texto)` con `with smtplib.SMTP(...) as smtp:`. |
| Long method / complejidad | `reservar` (67-141), V(G) = 13 | Media | **suggestion:** con 13 caminos y 75 líneas supera el umbral de V(G) ≤ 10 del plan (RC-4). Propongo extraer la validación a una función pura del dominio (`validar_solicitud`) y la asignación a un caso de uso. |
| Efecto lateral en el constructor | `self.crear_tablas()` (38) | Baja | **question:** ¿por qué el constructor crea tablas e inserta profesionales? Instanciar el servicio toca la base de datos (y `main.py` lo hace al importar). ¿No debería ser una migración o una operación explícita del adaptador (`crear_esquema`)? |
| Excepción encadenada | `raise HTTPException(...)` dentro de `except ValueError` (79) | Baja | **nitpick:** Ruff B904: falta `from exc`, y se pierde la causa original en la traza. |

## 2. Auditoría de la revisión de la IA (E8)

Revisión de Claude (Anthropic) del archivo de `lab2-inicio`, guardada tal cual en `docs/evidencias/lab2/E8_revision-ia.md`. Clasifico 13 de sus 20 comentarios; cada clasificación lleva su prueba.

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| 1 · Inyección SQL en `historial` (179-184), «OWASP A03 Inyección», bloqueante | **Alucinación** (parcial): el hallazgo es correcto, pero la referencia es obsoleta | El fallo es real: lo reproduje en C.5 (la API devolvió las 4 citas) y la prueba `test_historial_no_es_vulnerable_a_inyeccion_sql` estaba en rojo (E7a). Pero en el OWASP Top 10:2025 vigente la inyección es **A05:2025**; la A03:2025 es *Software Supply Chain Failures*. A03 era la numeración de 2021, presentada como actual |
| 2 · Credenciales en la URL por defecto (31-34) | Correcto | Línea 33: `postgresql+psycopg://reservasalud:reservasalud@…`. SonarQube Cloud la marca como `secrets:S6698` Blocker en la línea 33 (salida del Paso C.2) |
| 3 · SMTP sin TLS (131 y 172), gravedad media | Discutible | Es cierto: SonarQube lo marca como `python:S5332`, pero con severidad **Low**. La «pasarela» es un servidor interno y Mailpit no ofrece TLS; si conviene cifrar depende de dónde esté la pasarela en producción, no del código |
| 4 · Condición de carrera entre `SELECT count(*)` e `INSERT` (99-119) | Correcto | En las líneas 99-119 no hay bloqueo, y el esquema (`crear_tablas`, 49-58) no tiene ninguna restricción `UNIQUE` sobre `(profesional_id, inicio)`. Con el aislamiento por defecto de PostgreSQL (READ COMMITTED), dos transacciones simultáneas pueden ver `count = 0` a la vez. No lo he reproducido con carga concurrente |
| 8 · Duración duplicada: `DURACIONES` y el `if` de cardiología (15 y 88-91) | Correcto | Líneas 15 y 88-91. Coincide con mi comentario OCP de la sección 1 |
| 10 · La disponibilidad solo compara `inicio = :i`, no el solapamiento (100-106) | Correcto | La prueba de caracterización `test_cardiologia_a_las_10_y_a_las_10_15_van_a_la_misma_profesional` pasa: las dos citas van a la Dra. Lucía Ferrer. Issue #10 |
| 11 · Si `send_message` falla, `quit()` no se ejecuta (131-133) | Correcto | En las líneas 131-133 no hay `try/finally`. La documentación de Python indica que `smtplib.SMTP` admite `with`, que llama a `quit()` al salir |
| 12 · Con el SMTP caído, la API devuelve 500 pero la cita queda guardada | Correcto | Ejecución: con `docker compose stop mailpit`, `POST /citas` respondió **HTTP 500**, y el historial de 600111777 mostró la cita (id 2, activa). Un reintento del cliente crearía un duplicado |
| 13 · Fechas *naive*: en un contenedor en UTC, «ahora» se desplaza | Correcto | Ejecución: `datetime.now()` dentro del contenedor dio **15:14**, mientras en WSL y en Madrid eran las **16:14**. Las reglas «en el pasado» y «24 h» se calculan con una hora de diferencia |
| 14 · No hay pruebas; las reglas con hora no son deterministas | Correcto | Al inicio había 1 prueba (Parte C). En la Parte E no pude caracterizar la regla de las 24 h ni «ya ha pasado» por depender de `datetime.now()` |
| 16 · Con varias réplicas, `count(*) == 0` puede insertar los profesionales dos veces | Discutible | Técnicamente posible, pero `compose.yaml` arranca una sola instancia de la API y no hay réplicas hasta el Lab 4. Es una hipótesis de despliegue, no un fallo actual. Gravedad baja bien puesta |
| 17 · Ruff B904 en la línea 79 | Correcto | `ruff check src` → «B904 Within an `except` clause, raise exceptions with `raise ... from err`» en `servicio_citas.py:79:13` (Paso C.2) |
| 18 · Cambiar la concatenación del SMS por f-strings | Discutible | Es una preferencia de estilo: no cambia el comportamiento ni lo detecta Ruff con nuestras reglas. Si se hace, la prueba `test_texto_exacto_del_sms_de_confirmacion` garantiza que el texto no cambie |

**Resumen:** 9 correctos, 3 discutibles y 1 alucinación (referencia OWASP obsoleta). Los 7 comentarios no clasificados (5-7, 9, 15, 19 y 20) repiten, en la mayoría de los casos, problemas de la sección 1 (SRP, DIP, capa HTTP, DRY, números mágicos).

### Comparación de las dos revisiones
- **Lo que encontré yo y la IA no:**
  - La cardiología a las 19:30 que termina a las 20:15, fuera del horario (Issue #11): la descubrí con los valores límite de la Parte E, no leyendo el código.
  - El contexto que no está en el archivo: que es el hotspot del repositorio (230) y que el 80 % de sus cambios son de una sola persona, lo que da prioridad a la refactorización.
- **Lo que vio la IA y yo no:** la condición de carrera al reservar, el 500 con la cita ya guardada cuando falla el SMTP, el desplazamiento horario del contenedor (UTC), las credenciales por defecto y el riesgo de duplicar profesionales con varias réplicas. Son sobre todo problemas de seguridad y de fiabilidad en producción, que una revisión centrada en SOLID no busca.
- **¿Detectó la inyección SQL?** Sí, como primer comentario y como bloqueante, con la corrección correcta (parámetro con nombre y prueba de regresión). Pero la acompañó de una referencia OWASP obsoleta (A03 en lugar de A05:2025).
- **Coste de verificar sin pruebas de caracterización:** sin la suite (33 casos en unos 3,5 s), cada afirmación o propuesta (por ejemplo, cambiar el texto del SMS a f-strings o tocar la consulta de disponibilidad) habría que comprobarla a mano en `/docs` y en Mailpit, unos minutos por comentario: más de una hora para los 20. Además, sin la seguridad de que una propuesta «inocente» no cambia otra cosa. Con la suite, el riesgo de aplicar una propuesta se comprueba en segundos, y solo hicieron falta dos experimentos puntuales (puntos 12 y 13).

