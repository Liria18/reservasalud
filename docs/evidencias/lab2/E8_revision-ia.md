Herramienta: Claude (Anthropic) · Fecha: 2026-12-01 · Dónde: chat (no en el PR) · Archivo revisado: src/citas_api/servicio_citas.py de la etiqueta lab2-inicio · Prompt: la instrucción de la guía (Paso F.2)

## Revisión de `servicio_citas.py` (citas-api 0.9) como Pull Request

**Veredicto: cambios solicitados (Request changes).** Hay una vulnerabilidad de seguridad bloqueante y varios problemas de diseño que impiden probar el servicio. Detalle por problema:

### Seguridad

1. **Líneas 179-184 · OWASP A03 Inyección / CWE-89 · Gravedad: ALTA (bloqueante).** `historial` construye el SQL con un f-string: `f" WHERE telefono = '{tel}' ORDER BY inicio"`. El teléfono llega del path de la URL, así que un valor como `x' OR '1'='1` devuelve las citas de todos los pacientes (datos de salud). **Propuesta:** consulta con parámetro con nombre, como en el resto del archivo: `text("... WHERE telefono = :t ORDER BY inicio"), {"t": tel}`, y una prueba de regresión con ese ataque.
2. **Líneas 31-34 · Credenciales en el código (CWE-798) · Gravedad: MEDIA.** La URL por defecto de la base de datos incluye usuario y contraseña (`reservasalud:reservasalud`). Si falta `DATABASE_URL` en producción, el servicio arranca con unas credenciales conocidas en lugar de fallar. **Propuesta:** sin valor por defecto en producción: `os.environ["DATABASE_URL"]`, y que el valor de desarrollo viva solo en `compose.yaml` o en un `.env` no versionado.
3. **Líneas 131 y 172 · Transporte sin cifrar (CWE-319) · Gravedad: MEDIA.** `smtplib.SMTP(...)` envía los SMS (con especialidad, fecha y profesional) sin TLS. **Propuesta:** `smtp.starttls()` (o `SMTP_SSL`) configurable por entorno; en desarrollo, Mailpit puede seguir sin TLS.
4. **Líneas 99-119 · Condición de carrera (CWE-362) · Gravedad: MEDIA.** La disponibilidad se comprueba con un `SELECT count(*)` y después se hace el `INSERT`. Dos peticiones simultáneas para la misma hora pueden ver al mismo profesional libre y reservarlo las dos. **Propuesta:** restricción única en base de datos sobre `(profesional_id, inicio)` para las citas activas (índice único parcial) o `SELECT ... FOR UPDATE`.

### Diseño (SOLID)

5. **Líneas 29-201 · SRP · Gravedad: ALTA.** `ServicioCitas` valida, crea el esquema, accede a la base de datos, asigna profesional, envía correo y genera respuestas HTTP. **Propuesta:** separar en dominio (reglas puras), casos de uso (`ReservarCita`, `CancelarCita`, `ConsultarHistorial`) y adaptadores (repositorio SQL, notificador SMTP).
6. **Líneas 35, 80, 131, 153-155 y 172 · DIP · Gravedad: ALTA.** El servicio crea sus dependencias (`create_engine`, `smtplib.SMTP`, `datetime.now()`), así que no se pueden sustituir. **Propuesta:** recibir por el constructor un repositorio, un notificador y un reloj (interfaces con `typing.Protocol`), y construir las implementaciones reales en un único punto (raíz de composición).
7. **Líneas 12 y 70-157 · Separación de capas · Gravedad: MEDIA.** La lógica de negocio lanza `fastapi.HTTPException`: el servicio depende del framework web. **Propuesta:** excepciones de dominio propias (`DatosNoValidos`, `SinDisponibilidad`, `CitaNoEncontrada`, `OperacionNoPermitida`) y un manejador en la capa HTTP que las traduzca a 422/409/404.
8. **Líneas 15 y 88-91 · OCP / DRY · Gravedad: MEDIA.** La duración está en `DURACIONES` y se vuelve a codificar en un `if esp == "cardiologia"`. Añadir una especialidad obliga a tocar dos sitios. **Propuesta:** `fin = inicio + timedelta(minutes=DURACIONES[esp])`.
9. **Líneas 121-133 y 163-174 · DRY · Gravedad: MEDIA.** El envío del SMS está duplicado en `reservar` y `cancelar`. **Propuesta:** un método `_enviar_sms(telefono, asunto, texto)` o, mejor, un `Notificador` inyectado.

### Fiabilidad

10. **Líneas 100-106 · Error de lógica en la disponibilidad · Gravedad: ALTA.** La consulta comprueba `inicio = :i`, es decir, solo si otra cita empieza exactamente a la misma hora. Una cita de cardiología de 10:00 a 10:45 no impide reservar a las 10:15 con la misma profesional. **Propuesta:** comprobar el solapamiento de intervalos: `inicio < :fin AND fin > :inicio`.
11. **Líneas 131-133 y 172-174 · Gestión de recursos · Gravedad: MEDIA.** Si `send_message` lanza una excepción, `s.quit()` no se ejecuta y la conexión SMTP queda abierta. **Propuesta:** `with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10) as s: s.send_message(msg)`.
12. **Líneas 93-133 · Atomicidad entre base de datos y notificación · Gravedad: MEDIA.** La cita se confirma en la base de datos antes de enviar el SMS. Si el SMTP falla, el cliente recibe un 500 aunque la cita ya existe; si reintenta, se crea una cita duplicada. **Propuesta:** capturar el error de envío y registrarlo (o encolar el SMS: patrón *outbox*) sin devolver 500 por un fallo de notificación.
13. **Líneas 80 y 153-155 · Fechas sin zona horaria · Gravedad: MEDIA.** `datetime.now()` y `fromisoformat` usan fechas *naive*. En un contenedor en UTC, «ahora» va una o dos horas por detrás de la hora de Madrid, y las reglas del pasado y de las 24 h se desplazan. Además, `cancelar` llama dos veces a `datetime.now()`. **Propuesta:** fechas con zona (`zoneinfo.ZoneInfo("Europe/Madrid")`) y una única lectura del reloj por operación.

### Pruebas

14. **Todo el archivo · Testabilidad · Gravedad: ALTA.** No hay pruebas, y por el punto 6 no se pueden escribir pruebas unitarias. Las reglas que dependen de la hora (pasado, 24 h) no son deterministas. **Propuesta:** antes de refactorizar, pruebas de caracterización contra PostgreSQL real; después, pruebas unitarias con dobles (repositorio en memoria, notificador espía, reloj fijo), incluidos valores límite (08:00, 19:30, exactamente 24 h).

### Rendimiento

15. **Líneas 186-190 · Consultas N+1 · Gravedad: BAJA.** `historial` hace una consulta por cita para obtener el nombre del profesional. **Propuesta:** un `JOIN profesionales p ON p.id = c.profesional_id` en la consulta principal.
16. **Líneas 38 y 59-65 · Efecto lateral en el constructor · Gravedad: BAJA.** Crear el servicio crea tablas e inserta profesionales. Además, con varias réplicas arrancando a la vez, el `count(*) == 0` puede insertar los profesionales dos veces. **Propuesta:** migraciones (Alembic) o un `crear_esquema()` explícito llamado en el despliegue.

### Estilo

17. **Línea 79 · Ruff B904 · Gravedad: BAJA.** `raise HTTPException(...)` dentro de `except ValueError` sin `from err`. **Propuesta:** `except ValueError as exc: raise ... from exc`.
18. **Líneas 127-130 y 168-171 · Legibilidad · Gravedad: BAJA.** El texto del SMS se construye concatenando cadenas con `+`. **Propuesta:** f-strings: `f"ReservaSalud: cita de {esp} el {inicio:%d/%m/%Y} a las {inicio:%H:%M} con {elegido.nombre}. Ref. {nuevo_id}"`.
19. **Líneas 67, 143 y 176 · Tipado · Gravedad: BAJA.** `reservar(self, datos)` recibe un `dict` sin tipos y ningún método tiene anotaciones. **Propuesta:** anotar los parámetros y el retorno, y recibir un modelo (dataclass o Pydantic) en lugar de un `dict`.
20. **Líneas 84-87 · Números mágicos · Gravedad: BAJA.** `15`, `time(8, 0)` y `time(19, 30)` están escritos dentro de la lógica. **Propuesta:** constantes con nombre (`PASO_MINUTOS`, `APERTURA`, `ULTIMO_INICIO`) junto a `DURACIONES`.

**Prioridad recomendada:** 1 (bloqueante, antes de nada) → 14 (red de seguridad) → 5-7 (refactorización) → 10, 4 y 12 (cambios de comportamiento, cada uno en su propio PR con su prueba) → el resto.
