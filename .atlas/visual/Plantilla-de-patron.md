# Plantilla de patrón: cómo subir un patrón de nivel B a A

> Propuesta, pendiente de aprobación. La referencia es [API REST](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md) y su [ADR-0002](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/gobierno/ADR-0002.md). Criterios en [Estandar-de-profundidad.md](Estandar-de-profundidad.md).

## Orden de trabajo

1. **Medir.** `python3 .atlas/visual/medir_profundidad.py --md .atlas/visual/profundidad-medida.md` y mirar la columna de brechas del patrón.
2. **Capa técnica.** Ampliar `arquitectura.json` (zonas, nodos, flujos con interfaz, campos, validación y STRIDE). Completar `parametros.json` y `casos.json` **desde el STRIDE**, no por cantidad. Agregar contrato formal y `config.yaml` con su prueba si aplican.
3. **Regenerar.** `build_diagramas.py` y `build_pruebas.py`; luego `--check` en ambos.
4. **Resumen y «Cómo probarlo».** Escribirlos a mano en el README, fuera de los marcadores `<!-- atlas:… -->`, siguiendo el ejemplo de API REST.
5. **Carpeta `gobierno/`.** Copiar de API REST y adaptar: Politica, Proceso, Excepciones, Runbook, Adopcion y un ADR.
   - Requisitos de la política: uno por grupo de parámetros, cada uno con su parámetro y su caso.
   - Tabla de correspondencia con la política de dominio del dominio del patrón.
   - Runbook: un escenario por modo de fallo ya descrito en «Operación y escenarios de fallo».
   - Adopción: una fila por requisito con Reference completada y el resto «Por completar».
6. **Verificar.** Pruebas del patrón, pruebas de `.atlas/visual`, `f02.py audit` (sin enlaces rotos) y medir de nuevo.

## Qué se adapta y qué no

| Se adapta al patrón | Se mantiene |
|---|---|
| Requisitos, parámetros, casos, escenarios, ADR | Estructura de secciones y de `gobierno/` |
| Procesos que dependan de su tecnología | Roles genéricos y campos «Por asignar» |
| Riesgo residual y límites propios | Estado «propuesto, sin pruebas ejecutadas» |

## Lo que no se hace

- No inventar dueños, aprobadores, plazos ni política corporativa.
- No afirmar pruebas que no se ejecutaron.
- No agregar parámetros o casos sin amenaza o riesgo que los justifique.
- No dar a la política del patrón autoridad propia: aplica la de dominio.

## Orden sugerido de la replicación

Primero tres patrones piloto de dominios distintos (propuesta: uno de 04, uno de 09 y uno de 10) para ver qué no se transfiere; luego ajustar esta guía y escalar por dominio.
