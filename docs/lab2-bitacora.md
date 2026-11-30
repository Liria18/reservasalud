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

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
