# ADR-0002: Convertir la arquitectura en una prueba con import-linter

- **Estado:** aceptada
- **Fecha:** 2026-12-01
- **Decisores:** responsable de calidad de citas-api, con la revisión del revisor asignado y la aprobación del Tech Lead

## Contexto
La ADR-0001 decidió puertos y adaptadores: el dominio no depende de la tecnología y las dependencias apuntan siempre hacia dentro (api → adaptadores → aplicacion → dominio). Es el requisito RC-2 del plan («0 contratos de arquitectura rotos en main»). Una regla así, si solo vive en un documento, se degrada en cuanto alguien añade un import «rápido».

La prueba de fuego de la Parte H (E11a) lo demuestra: dos líneas en `dominio/modelos.py` (`import smtplib` y `from sqlalchemy import text`) rompen **dos** contratos, el del dominio y el de los casos de uso, aunque `aplicacion/` no se tocara, por la dependencia transitiva `aplicacion → dominio.modelos → sqlalchemy`. En una revisión manual de ese PR nadie miraría `aplicacion/`.

## Opciones consideradas
1. **Revisión manual en cada PR.** Depende de la atención del revisor, no detecta las dependencias transitivas y no deja evidencia.
2. **Una prueba propia con el módulo `ast`** que recorra los imports. Es posible, pero habría que programar y mantener el grafo transitivo, los imports relativos y los paquetes externos: reinventar una herramienta.
3. **import-linter 2.17** (versión fijada en `requirements-dev.txt`), con tres contratos en `pyproject.toml`: capas (`layers`) y dos prohibiciones (`forbidden`) para el dominio y los casos de uso, con `include_external_packages = true` para ver fastapi, sqlalchemy y smtplib.
4. **No hacer nada** y confiar en la ADR-0001.

## Decisión
Elegimos la **opción 3**:
- Los contratos se ejecutan en **G0** (hook local de pre-commit) y en **G1** (job de pruebas del pipeline), así que una dependencia prohibida no llega ni a la revisión.
- Cualquier excepción (`ignore_imports`) necesita su propia ADR y la aprobación del code owner.

## Consecuencias
- **Positivas:**
  - La arquitectura se comprueba en segundos («Analyzed 24 files, 32 dependencies»), incluidas las dependencias transitivas.
  - La salida muestra la cadena completa de imports que rompe el contrato.
  - El requisito RC-2 pasa a ser medible.
- **Negativas (lo que aceptamos pagar):**
  - Otra herramienta que mantener y actualizar (fijada por versión).
  - La configuración vive en `pyproject.toml`, así que quien puede editarlo puede debilitar los contratos.
  - Hay que recordar `include_external_packages = true`: sin esa línea, import-linter se niega a evaluar los contratos `forbidden`.
- **Riesgo aceptado:** que alguien añada `ignore_imports` o elimine un contrato para «desbloquear» un PR sin justificarlo. Mitigación: CODEOWNERS sobre `pyproject.toml` (G3) y la norma de una ADR por excepción.
- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - Si aparece cualquier `ignore_imports` sin su ADR.
  - Si un contrato roto llega a `main` (RC-2 > 0).
  - Si el hook de G0 tarda más de 5 s y el equipo empieza a usar `--no-verify`.
  
  En cualquiera de esos casos, revisaremos esta decisión.
