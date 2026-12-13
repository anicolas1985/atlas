# Validación bancaria de APIs

[Seguridad de APIs](README.md) · [Política bancaria](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Trazabilidad](Trazabilidad.md)

**Protocolo propuesto.** Los casos son criterios de aceptación pendientes de ejecución. El responsable del servicio determina alcance y entorno. Cumplimiento registra la jurisdicción, la entidad y las obligaciones vigentes en el anexo de la política.

| Requisito | Caso | Criterio de aceptación | Evidencia esperada | Responsable propuesto |
|---|---|---|---|---|
| BAN-01 | VB-01 | Verificar que la operación crítica requiere autenticación reforzada y que un mandato revocado deja de habilitarla. Comprobar que la recuperación conserva garantías equivalentes. | Matriz de facultades y decisiones de autenticación, revocación y recuperación. | Identidad |
| BAN-02 | VB-02 | Confirmar que una modificación material de importe, moneda, origen o destinatario requiere una nueva autorización. Verificar firma conjunta donde el mandato la exige. | Constancia de datos autorizados y resultados de los escenarios de cambio y doble firma. | Negocio y Prevención de Fraude |
| BAN-03 | VB-03 | Simular pérdida de confirmación después del registro contable. Reintentar con el mismo identificador. Debe existir un único débito y coincidir el resultado del canal, procesador y registro contable. | Conciliación por identificador, registros del corte y reintento, contabilización única y estado final comunicado. | Operaciones y Pagos |
| BAN-04 | VB-04 | Comprobar límites acumulados y decisiones de fraude por canal. Ante indisponibilidad, verificar contingencia aprobada o suspensión. | Reglas versionadas, aprobación de límites y registro de decisiones durante contingencia. | Prevención de Fraude |
| BAN-05 | VB-05 | Demostrar que iniciación y aprobación son funciones separadas. Comprobar vencimiento y revisión independiente del acceso de emergencia. | Matriz de incompatibilidades, registros de concesión, actividad y retiro. | Identidad y Operaciones |
| BAN-06 | VB-06 | Verificar finalidad, acceso, ubicación y plazos aprobados de los datos. Comprobar custodia segregada y rotación de claves. | Mapa de datos, permisos revisados, evidencia de rotación y eliminación o preservación autorizada. | Datos y Plataforma |
| BAN-07 | VB-07 | Reconstruir una operación disputada desde su aprobación hasta su ejecución. Comprobar sincronización, integridad y exclusión de datos innecesarios. | Reconstrucción con identificador de correlación y revisión de campos y accesos. | Operaciones y Seguridad |
| BAN-08 | VB-08 | Restaurar y reconciliar un servicio crítico. Comparar el tiempo, la pérdida de datos y la interrupción observados con los objetivos aprobados. | Acta del ejercicio, tiempos medidos, diferencias de conciliación y decisión de reapertura. | Continuidad |
| BAN-09 | VB-09 | Simular un incidente con afectación de clientes y fondos. Evaluar obligación, plazo, destinatario y escalamiento conforme a la matriz aplicable. | Cronología, decisión fundada, constancias simuladas y acciones de protección al cliente. | Respuesta a Incidentes y Cumplimiento |
| BAN-10 | VB-10 | Comprobar que se puede ejecutar la estrategia de salida del tercero y recuperar o eliminar datos según el contrato. | Evaluación de dependencia, cláusulas revisadas y resultado del ejercicio de salida. | Gestión de Terceros |
| BAN-11 | VB-11 | Ensayar reversión y retiro. Comprobar baja de rutas y accesos, preservación de evidencia e inventario actualizado. | Aprobaciones, resultado del ensayo y conciliación del inventario. | Tecnología y Calidad |

Registrar versión, entorno, fecha, responsable, revisor, resultado observado y referencia a evidencia protegida. Una ausencia de evidencia conserva el estado pendiente. El caso VB-03 corresponde a un servicio transaccional. El ejemplo OpenAPI de lectura individual no cubre ese escenario.
