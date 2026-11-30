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
