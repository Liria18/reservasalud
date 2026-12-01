# ADR-0003: Eliminar python-multipart, sin uso y con 4 CVE altas

- **Estado:** aceptada
- **Fecha:** 2026-12-01
- **Decisores:** responsable de calidad de citas-api, con la revisión del revisor asignado y la aprobación del Tech Lead

## Contexto
El primer pipeline de G1 (PR #27, ejecución https://github.com/Liria18/reservasalud/actions/runs/46700211769, evidencia E13a) se bloquea en el job «G1 · SCA (Trivy)». Trivy encuentra **4 vulnerabilidades HIGH** con corrección disponible en `python-multipart==0.0.17`:

| CVE | Problema | Corregida en |
|---|---|---|
| CVE-2024-53981 | Denegación de servicio | 0.0.18 |
| CVE-2026-24486 | Escritura arbitraria de archivos | 0.0.22 |
| CVE-2026-42561 | Denegación de servicio | 0.0.27 |
| CVE-2026-53539 | Denegación de servicio | 0.0.30 |

Dependabot muestra las mismas alertas desde el Paso A.6. Según el plan (§8), una vulnerabilidad alta se corrige en 7 días.

Antes de decidir, se comprobó el uso real:
- `grep -rn "multipart\|Form(\|UploadFile" src/` → **ningún uso** (FastAPI solo la necesita para `Form` o `UploadFile`).
- `pip show python-multipart` → `Required-by:` vacío: ningún otro paquete depende de ella.
- `git log -- requirements.in`: entró con el commit «wip justificantes» para subir justificantes médicos, una funcionalidad **aplazada** que nunca se terminó.

## Opciones consideradas
1. **Actualizarla** a la 0.0.30, que corrige las cuatro. Cierra las CVE, pero mantiene una dependencia que no aporta nada y que seguirá recibiendo CVE (superficie de ataque y mantenimiento sin beneficio). Es lo que propone el PR de Dependabot.
2. **Eliminarla** de `requirements.in` y regenerar el lockfile con `pip-compile`.
3. **Aceptar el riesgo y documentarlo** (VEX `not_affected`, `vulnerable_code_not_in_execute_path`). Es técnicamente defendible porque no se usa, pero deja el paquete instalado en la imagen y obliga a mantener la excepción en Trivy.

## Decisión
Elegimos la **opción 2**: una dependencia sin uso solo aporta superficie de ataque. Se elimina de `requirements.in` y se regenera `requirements.txt`. El PR de Dependabot que la actualiza se cierra sin fusionar, enlazando esta ADR.

## Consecuencias
- **Positivas:**
  - G1 en verde sin excepciones.
  - Las 4 alertas de Dependabot se cierran solas al fusionar.
  - Una dependencia menos en la imagen y en el SBOM.
- **Negativas (lo que aceptamos pagar):**
  - Cuando se retome la subida de justificantes, habrá que volver a añadir `python-multipart` (en su última versión, en su propio PR y con G1 en verde).
  - Si alguien usara `Form` o `UploadFile` sin ella, FastAPI fallaría al arrancar. Es un fallo explícito y no silencioso, y lo detectarían las pruebas.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si en el Lab 3 alguna funcionalidad necesita formularios multipart y hay que reintroducir la dependencia. En ese caso, esta ADR se marcará como «sustituida» por la que justifique el nuevo uso.
