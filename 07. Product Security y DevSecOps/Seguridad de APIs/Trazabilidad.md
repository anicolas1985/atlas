# Trazabilidad de controles y evidencias

[Seguridad de APIs](README.md) · [Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Excepciones](Excepciones.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Del requisito a la prueba

Los identificadores V corresponden a [Validación de API REST](Patrones/API%20REST/Validacion.md). Las abreviaturas remiten a los [cuatro patrones](Arquitectura.md). Una referencia identifica una prueba prevista. Toda ejecución de laboratorio sigue pendiente. «Parcial» señala además que el caso escrito deja parte del criterio sin comprobar.

| Política | Lineamiento | Estándar | Patrón o caso previsto | Evidencia a reunir |
|---|---|---|---|---|
| POL-01 | LIN-01 | [STD-API-001](Estandar.md#std-api-001) | REST V18 | Inventario fechado, diferencias resueltas y respuesta de la versión retirada |
| POL-02 | LIN-02 | [STD-API-002](Estandar.md#std-api-002) | Todos, pendiente | Ficha de riesgo aprobada y patrones seleccionados |
| POL-03 | LIN-04 | [STD-API-003](Estandar.md#std-api-003) | REST V02, V08, V11, V12, V22, V23 y S2S | Decisiones del emisor y gateway sin credenciales, más revisión de la política de emisión |
| POL-04 | LIN-05 | [STD-API-004](Estandar.md#std-api-004) | REST V01, V04, parcial | Resultado de validación de tipos, campos obligatorios, límites y atributos excluidos |
| POL-04 | LIN-06 | [STD-API-005](Estandar.md#std-api-005) | REST V16, V17, parcial | Contrato, revisión de acceso a datos y resultados por operación aplicable |
| POL-04 | LIN-07 | [STD-API-006](Estandar.md#std-api-006) | REST V14, parcial | Configuración efectiva y evidencia de verificación por enlace |
| POL-04 | LIN-08 | [STD-API-007](Estandar.md#std-api-007) | Todos, pendiente | Registro de rotación y revisión de accesos sin valores secretos |
| POL-05 | LIN-09 | [STD-API-008](Estandar.md#std-api-008) | REST V05, V12, V16, parcial | Mediciones por ventana y sujeto, umbral aprobado y eventos correlacionados |
| POL-05 | LIN-10 | [STD-API-009](Estandar.md#std-api-009) | Función, pendiente | Matriz de roles y resultados por operación y umbral |
| POL-03 | LIN-11 | [STD-API-010](Estandar.md#std-api-010) | REST V06, V10, V13, V17, parcial | Rutas efectivas, reglas de acceso y revisión de plataforma |
| POL-06 | LIN-12 | [STD-API-011](Estandar.md#std-api-011) | REST V07, V15, V20, parcial | Alerta fechada, política de retención y revisión de campos redactados |
| POL-03 | LIN-03 | [STD-API-012](Estandar.md#std-api-012) | REST V01, V03, V09, V19, V21 y Función, parcial | Decisión correlacionada con recurso y rol, incluidos permiso insuficiente y objeto ajeno |
| POL-10 | LIN-13 | [STD-API-013](Estandar.md#std-api-013) | Externas, pendiente | Registro de destinos, contrato y resultado ante fallo |
| POL-07 | LIN-14 | [STD-API-014](Estandar.md#std-api-014) | Todos, pendiente | Informe por versión con brechas, responsables y decisión |
| POL-08 | LIN-15 | [STD-API-015](Estandar.md#std-api-015) | Proceso de excepciones | Resolución fechada, seguimiento y prueba de cierre |
| POL-09 | LIN-16 | [STD-API-016](Estandar.md#std-api-016) | REST V18, parcial | Aviso de retiro, confirmación de migración y catálogo reconciliado |

## Ejemplo de revisión de STD-API-012

Para la lectura de un recurso, V01 cubre un acceso permitido, V03 el aislamiento entre tenants y V09 la indisponibilidad del decisor. V19 registra el criterio ante permiso insuficiente (403 según [OpenAPI](Patrones/API%20REST/openapi.yaml)) y ante un objeto restringido dentro del mismo tenant cuando corresponda. El resultado sigue pendiente.

V07 mide continuidad de telemetría. V20 revisa los campos emitidos para verificar la exclusión de secretos. V16 necesita una operación de listado para evaluar paginación. El contrato REST actual solo describe una lectura individual.

## Controles bancarios

La [validación bancaria](Validacion-Bancaria.md) vincula BAN-01 a BAN-11 con criterios de aceptación, responsables propuestos y evidencias esperadas. Los resultados siguen pendientes de ejecución.

## Registro por versión

Copiar una fila por control y operación en el registro de evidencias del servicio. Mantener datos sensibles fuera de Git.

| Servicio, versión y entorno | Criterio y caso | Esperado | Observado | Evidencia protegida | Fecha y revisor | Decisión y seguimiento |
|---|---|---|---|---|---|---|
| Por completar | — | — | — | — | — | Pendiente |

Usar conforme, brecha, pendiente, no aplica con justificación o excepción con ID vigente. Una excepción conserva la brecha visible. Repetir la revisión si cambia la operación o el control.
