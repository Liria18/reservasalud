# ADR-0001: Refactorizar citas-api a puertos y adaptadores (arquitectura hexagonal)

- **Estado:** aceptada
- **Fecha:** 2026-12-01
- **Decisores:** responsable de calidad de citas-api, con la revisión del revisor asignado y la aprobación del Tech Lead

## Contexto
`citas-api` 0.9 concentra toda la lógica en una sola clase, `ServicioCitas` (`src/citas_api/servicio_citas.py`), que valida, persiste, asigna profesional, envía SMS y devuelve errores HTTP. El diagnóstico de la Parte C (evidencias E4 y E5) lo cuantifica:

- **Complejidad:** V(G) de `reservar` = 13 (por encima del umbral de 10 de RC-4); suma del archivo, 23.
- **Hotspot:** `servicio_citas.py` acumula 10 cambios × 23 = **230**, frente a 15 de `main.py` (unas 15 veces más).
- **Bus factor 1:** el 80 % de sus cambios (8 de 10) son de una persona que está a punto de irse.
- **Pruebas:** 0 pruebas de esas reglas. `ServicioCitas` crea sus tres dependencias externas (`create_engine`, `smtplib.SMTP` y `datetime.now()`), así que ninguna regla se puede probar sin Docker. 2 de los 5 caminos de `cancelar` (la cita pasada y la regla de las 24 h) no se pueden probar de forma determinista.
- **Acoplamiento a HTTP:** la lógica de negocio lanza `HTTPException`.
- **Dos fuentes de verdad para la duración** (`DURACIONES` y un `if` de cardiología).
- **Las métricas de SonarQube no lo ven:** deuda de 36 min, ratio del 0,2 %, mantenibilidad A. La calificación no refleja el riesgo de cambio.

Los Labs 3 a 5 añadirán pagos, un portal y un asistente de IA, así que el servicio tiene que poder cambiar sin miedo.

## Opciones consideradas
1. **Puertos y adaptadores (hexagonal) con inyección de dependencias.** El dominio (reglas puras y errores de negocio) declara puertos (`RepositorioCitas`, `Notificador`, `Reloj`); los casos de uso los reciben por el constructor; los adaptadores (SQL, SMTP, reloj del sistema) los implementan; una raíz de composición en `api/` elige las implementaciones concretas.
2. **Capas clásicas sin inversión de dependencias** (rutas → servicio → repositorio concreto). Ordena el código, pero el servicio sigue importando y creando SQLAlchemy y smtplib: las reglas no se pueden probar sin infraestructura y el reloj sigue sin controlarse.
3. **No refactorizar y probar solo de extremo a extremo.** Es lo más barato a corto plazo, pero cada prueba necesita PostgreSQL y Mailpit (lenta) y la regla de las 24 h sigue siendo no determinista. Además, el hotspot y el bus factor no mejoran.
4. **Reescribir desde cero.** Elimina la deuda de golpe, pero sin red de seguridad se pierden comportamientos que hoy están en producción y que solo conoce quien se va. Es la opción de mayor riesgo con el bus factor actual.

## Decisión
Elegimos la **opción 1**, aplicada siguiendo a Feathers:
1. primero, pruebas de caracterización (Parte E);
2. después, refactorización en pasos pequeños, con un commit por paso y la caracterización en verde en todos ellos (Parte G).

Es la única opción que vuelve las reglas probables sin Docker y de forma determinista (RC-3). Además, separa la tecnología del dominio de forma verificable (RC-2), que la Parte H convierte en contratos de import-linter. Cualquier corrección de comportamiento (por ejemplo, el solapamiento de citas) va en un PR aparte.

## Consecuencias
- **Positivas:**
  - Las reglas se prueban con dobles en milisegundos y sin depender de la hora real.
  - El dominio no conoce HTTP ni la base de datos.
  - Cambiar PostgreSQL o la pasarela de SMS solo afecta a un adaptador.
  - Las duraciones tienen una única fuente de verdad.
  - El conocimiento de Marta queda en pruebas y no en una persona.
- **Negativas (lo que aceptamos pagar):**
  - Más archivos e indirección: de 2 módulos a unos 10, con `Protocol` e inyección, y una curva de aprendizaje para el equipo.
  - El tiempo de la refactorización (una sesión) sin funcionalidad nueva.
  - Se mantienen a propósito comportamientos discutibles: la asignación solo por hora de inicio y el historial con una consulta por cita, hasta que tengan su propio Issue y su propio PR.
- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - Si la suite unitaria necesita Docker o tarda más de 50 ms por prueba de media (RC-3).
  - Si aparece cualquier excepción `ignore_imports` en import-linter sin su ADR.
  - Si en la v1.1.0 (Lab 3) más del 30 % de los PR de funcionalidad tienen que modificar a la vez el dominio y un adaptador por motivos técnicos.
  
  En cualquiera de esos casos, revisaremos la decisión en una nueva ADR.
