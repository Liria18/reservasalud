He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E025

## Entrada 1

- **Herramienta:** Claude (Anthropic), en el chat
- **Prompt (literal, copiado tal cual):**
  ¿El primer PR lo debe revisar mi compañera?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** la regla pull_request del ruleset que creé con gh api (/tmp/ruleset.json): `{ "type": "pull_request", "parameters": { "required_approving_review_count": 0, ... } }`
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Pasos A.3 a A.5 (PR #2 y ruleset «main protegida»)
- **Propósito (para qué lo necesitaba):** entender por qué el primer PR entraba sin la aprobación de mi revisora y si eso era correcto según el plan de ACS
- **Qué hace (con mis palabras; línea a línea si es corto):** el plan implanta los gates de forma progresiva (Tema 3, §3.8.5): primero como soft gates y después endurecidos. La regla pull_request obliga a que todo cambio en main entre por PR (un push directo se rechaza con GH013), pero required_approving_review_count = 0 todavía no exige aprobación. La aprobación de un propietario del código es el gate G3 y llega en la Parte I, con CODEOWNERS y el ruleset endurecido a 1 aprobación. Además, en el A.3 mi revisora aún no era colaboradora (se invita en el A.4).
- **Evidencia de ejecución:** docs/evidencias/lab2/E2_*.txt (push directo rechazado, código de salida 1) y E2b_*.txt (ruleset «main protegida» activo)

## Entrada 2

- **Herramienta:** Claude (Anthropic), en el chat
- **Prompt (literal, copiado tal cual):**
  Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request.
  Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja)
  y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.
  (seguido del contenido de src/citas_api/servicio_citas.py de la etiqueta lab2-inicio)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** docs/evidencias/lab2/E8_revision-ia.md (revisión completa tal cual, con 20 comentarios y fragmentos de código propuestos)
- **Dónde lo usé (parte, archivo o pregunta):** Parte F, pasos F.2 y F.3: evidencia E8 y sección 2 de docs/revision-estructural.md
- **Propósito (para qué lo necesitaba):** obtener la revisión de una IA del servicio heredado para compararla con mi revisión SOLID y auditarla, separando aciertos, opiniones discutibles y alucinaciones
- **Qué hace (con mis palabras; línea a línea si es corto):** es una revisión tipo PR de 20 comentarios agrupados en seguridad, diseño, fiabilidad, pruebas, rendimiento y estilo, cada uno con línea, principio, gravedad y propuesta. Detecta la inyección SQL de historial como bloqueante, la falta de inversión de dependencias, la duración duplicada, el solapamiento de citas y la falta de pruebas. No acepté ninguna propuesta sin comprobarla: la clasifiqué con pruebas en docs/revision-estructural.md.
- **Evidencia de ejecución:** docs/evidencias/lab2/E8_revision-ia.md y la tabla de auditoría de docs/revision-estructural.md, donde cada clasificación se apoya en una línea del código, una prueba de caracterización (E6, E7a/E7b) o una ejecución

## Entrada 3

- **Herramienta:** Claude (Anthropic), en el chat
- **Prompt (literal, copiado tal cual):**
  «Tengo ReservarCita en aplicacion/citas.py que recibe repo, notificador y reloj por el constructor. ¿Cómo escribo CancelarCita y ConsultarHistorial con el mismo patrón, sin cambiar el comportamiento del servicio heredado (mismo SMS de cancelación y teléfono sin espacios en el historial)?»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** las clases `CancelarCita` y `ConsultarHistorial` de src/citas_api/aplicacion/citas.py (commit cd30321)
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Paso G.3, src/citas_api/aplicacion/citas.py
- **Propósito (para qué lo necesitaba):** escribir los dos casos de uso que la guía deja al estudiante, sin cambiar el comportamiento que fijan las pruebas de caracterización
- **Qué hace (con mis palabras; línea a línea si es corto):** CancelarCita recibe repo, notificador y reloj por el constructor (inyección de dependencias). Al llamarla con un id: 1) pide la cita al repositorio y, si no existe, lanza CitaNoEncontrada("La cita no existe"), que la API traduce a 404; 2) lee el reloj una sola vez y llama a comprobar_cancelable, que aplica en el mismo orden que el heredado «ya cancelada», «ya ha pasado» y «menos de 24 h» (OperacionNoPermitida → 409); 3) guarda la cita con estado «cancelada» mediante actualizar; 4) envía por el notificador el SMS «Cita cancelada» con el mismo texto que el heredado (especialidad, fecha dd/mm/aaaa, hora y Ref.). ConsultarHistorial solo necesita el repositorio: quita los espacios del teléfono con replace(" ", "") y devuelve repo.historial(tel). Ninguna de las dos importa SQLAlchemy ni smtplib: solo hablan con los puertos.
- **Evidencia de ejecución:** docs/evidencias/lab2/E9_*.txt (33 pruebas de caracterización en verde sin servicio_citas.py, incluidas las de cancelar y las del historial) y E10b_*.txt (pruebas unitarias en verde con Docker parado: test_cancelar_una_cita_inexistente…, test_cancelar_una_cita_pasada…, test_cancelar_dos_veces…, test_cancelar_con_24_horas_o_mas…[24h01m y 24h exactas], test_cancelar_con_23h59m_se_rechaza y test_historial_quita_los_espacios_del_telefono)

<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->
