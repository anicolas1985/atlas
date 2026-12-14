# Capas de gobierno y ejecución para BAN-03

[Seguridad de APIs](README.md) · [Validación bancaria](Validacion-Bancaria.md) · [Política bancaria](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md)

Propuesta de diseño. Los responsables de la entidad deben revisar las decisiones operativas y aprobar los valores. La prueba VB-03 sigue sin ejecución registrada.

## Artefactos por capa

| Identificador | Tipo | Título | Contenido | Estado |
|---|---|---|---|---|
| LIN-BAN-03 | lineamiento | Integridad de la transferencia | Conservar un identificador de extremo a extremo. Ante confirmación incierta, consultar la fuente autorizada antes de resolver el movimiento o habilitar un nuevo intento. | propuesto |
| PROCESO-BAN-03 | proceso | Conciliación de transferencias | Operaciones toma el caso, reconcilia el estado del canal, el procesador y el registro contable, comunica el resultado y documenta cualquier incidente. | propuesto |
| PROCEDIMIENTO-BAN-03 | procedimiento | Resolver una confirmación incierta | Mantener el estado pendiente. Consultar por identificador. Si el débito está confirmado, comunicar el resultado. Si existe una diferencia, registrar un incidente y conciliar antes de decidir. Una corrección manual requiere aprobación independiente. | propuesto |
| CONTROL-BAN-03 | control | Un único débito por operación | Un reintento con el mismo identificador de operación conserva un único efecto financiero. Al cerrar la conciliación, el canal, el procesador y el registro contable reflejan el mismo resultado. | propuesto |
| PARAM-BAN-03-IDEMPOTENCIA | parametro | Vigencia de la clave de idempotencia | Pagos y Tecnología deben definir una vigencia compatible con la ventana admitida de reintentos y el tratamiento de confirmaciones tardías. Valor pendiente de aprobación. | pendiente |
| PARAM-BAN-03-CONCILIACION | parametro | Plazo de conciliación | Operaciones debe definir un plazo de resolución y escalamiento según la criticidad de la operación. Valor pendiente de aprobación. | pendiente |

## Relaciones

| Origen | Relación | Destino |
|---|---|---|
| BAN-03 | se_concreta_en | LIN-BAN-03 |
| LIN-BAN-03 | orienta_proceso | PROCESO-BAN-03 |
| LIN-BAN-03 | define_control | CONTROL-BAN-03 |
| PROCESO-BAN-03 | tiene_procedimiento | PROCEDIMIENTO-BAN-03 |
| PROCEDIMIENTO-BAN-03 | aplica_control | CONTROL-BAN-03 |
| CONTROL-BAN-03 | define_parametro | PARAM-BAN-03-IDEMPOTENCIA |
| CONTROL-BAN-03 | define_parametro | PARAM-BAN-03-CONCILIACION |
| CONTROL-BAN-03 | propone_prueba | VB-03 |

VB-03 y su evidencia esperada se mantienen en la [validación bancaria](Validacion-Bancaria.md). Citar la revisión y el estado al reutilizar este recorrido.
