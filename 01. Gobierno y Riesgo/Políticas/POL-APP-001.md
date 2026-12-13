# POL-APP-001 · Política de seguridad de aplicaciones y APIs

[Gobierno y Riesgo](../README.md) · [Seguridad de APIs](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/README.md) · [Lineamiento](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Lineamiento.md) · [Matriz de evidencia](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Trazabilidad.md)

> **Borrador bancario 0.2 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Objetivo y alcance

Proteger la información, la continuidad del servicio y la trazabilidad de las decisiones de acceso durante el diseño, desarrollo, operación y retiro de aplicaciones y APIs. Incluye interfaces internas, públicas y de socios, así como integraciones con terceros. Este piloto desarrolla los requisitos técnicos para APIs.

## Alcance bancario y autoridad

Incluye banca web y móvil, canales asistidos, servicios internos, integraciones con socios y proveedores que procesen datos u operaciones del banco. Se aplica desde el diseño hasta la baja, incluidos soporte, contingencia y entornos de prueba. Las obligaciones siguientes se proponen para adopción interna. No se ha validado su correspondencia con una jurisdicción específica.

| Función propuesta | Decisión y responsabilidad |
|---|---|
| Órgano de gobierno o autoridad delegada | Aprobar política, tolerancias de riesgo, facultades de aceptación y vigencia mediante acta. Revisar desvíos materiales. |
| Negocio y dueño del servicio | Responder por el impacto en clientes, clasificar operaciones y justificar la liberación con evidencia. |
| Tecnología y Operaciones | Implementar controles, preservar registros, conciliar y recuperar el servicio. Separar desarrollo, aprobación y despliegue. |
| Seguridad y Prevención de Fraude | Definir controles de identidad y transacción, validar escenarios y coordinar contención. |
| Riesgo y Cumplimiento | Cuestionar la evaluación de forma independiente, verificar obligaciones y escalar riesgos fuera de tolerancia. |
| Auditoría Interna | Evaluar de forma independiente diseño y eficacia, sin aprobar cambios ni operar controles. |

## Compromisos propuestos

| ID | Obligación propuesta |
|---|---|
| POL-01 | Registrar cada aplicación, API y versión con responsable y estado de ciclo de vida. |
| POL-02 | Evaluar riesgo, datos, dependencias y exposición antes de publicar y ante cambios relevantes. |
| POL-03 | Controlar la identidad y los permisos según el recurso y la operación. Justificar explícitamente el acceso anónimo. |
| POL-04 | Proteger los datos en tránsito, en uso y almacenados. Minimizar los datos expuestos y proteger las credenciales. |
| POL-05 | Limitar el consumo de recursos y el abuso de flujos según impacto y capacidad. |
| POL-06 | Registrar y monitorear decisiones relevantes con retención justificada y acceso restringido. |
| POL-07 | Verificar controles antes de producción y durante la operación con evidencia reproducible. |
| POL-08 | Someter desvíos a aceptación de riesgo documentada, temporal y revisable. |
| POL-09 | Planificar la migración y verificar el retiro de versiones obsoletas. |
| POL-10 | Evaluar las integraciones externas y controlar tanto las conexiones como los datos recibidos. |

## Autoridad y seguimiento

Se propone que Seguridad de la Información mantenga la política, que el dueño del servicio responda por su aplicación y que Riesgo evalúe los desvíos. La organización debe designar la autoridad aprobadora y registrar versión, acta y fecha de vigencia antes de exigir su cumplimiento.

Ante una brecha, registrar impacto, dueño y fecha de corrección. Escalar a Seguridad y al responsable del riesgo antes de promover la versión. Si se requiere continuar, aplicar el [proceso de excepciones](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Excepciones.md).

Revisar anualmente y ante incidentes, cambios regulatorios o modificaciones sustanciales de exposición. Informar por período la proporción de APIs inventariadas con dueño, controles aplicables con evidencia vigente y excepciones vencidas. Identificar el universo usado para cada indicador.

## Clasificación por operación

Aplicar el nivel más exigente de las funciones alcanzadas. Para reducir el alcance de un componente compartido, documentar su aislamiento y someterlo a revisión independiente. Ante una clasificación incierta, aplicar provisionalmente el nivel superior.

| Nivel | Ejemplo y criterio | Condición adicional de liberación |
|---|---|---|
| Público | Información general sin datos de clientes ni acciones sobre cuentas | Verificar integridad de la publicación, disponibilidad y separación de interfaces privadas. |
| Restringido | Consulta de saldo, movimientos o documentación de clientes | Demostrar identidad, titularidad o mandato vigente, minimización y registro de acceso. |
| Crítico | Movimiento de fondos, alta de destinatarios, recuperación de acceso, cambio de factores, privilegios o servicios cuya caída exceda la tolerancia aprobada | Revisión independiente, validación de fraude cuando corresponda, plan de contingencia probado y autorización registrada del responsable de negocio y de Tecnología. |

## Condiciones bancarias de aceptación

Estas condiciones amplían las cláusulas POL anteriores. El dueño del servicio registra por versión la operación, la condición aplicable, el resultado observado, la referencia protegida a la evidencia, el revisor y la fecha. Toda exclusión requiere justificación revisada. El ejemplo REST de lectura solo cubre parte de estas condiciones.

| ID y vínculo | Decisión exigida | Evidencia mínima |
|---|---|---|
| BAN-01 · POL-03 | Verificar identidad, representación, límites y vigencia del mandato. Exigir autenticación reforzada para acciones críticas de clientes. La recuperación de acceso debe ofrecer garantías equivalentes. | Matriz de facultades, pruebas de revocación y recuperación, registros de decisión. |
| BAN-02 · POL-03/05 | Vincular la autorización al importe, moneda, cuenta de origen y destinatario presentados al cliente. Un cambio material invalida la autorización. Aplicar las firmas conjuntas cuando el mandato lo exija. | Constancia protegida de los datos autorizados y prueba de modificación y doble firma. |
| BAN-03 · POL-05/06 | Evitar efectos financieros duplicados, conservar una referencia única de extremo a extremo y conciliar estado del canal, procesador y registro contable. | Pruebas de reintento y corte de comunicación, conciliación y cierre de diferencias. |
| BAN-04 · POL-02/05 | Prevención de Fraude define por canal límites acumulados, señales de riesgo y decisiones de permitir, reforzar, retener o rechazar. Ante indisponibilidad del control crítico, aplicar contingencia aprobada o suspender la operación. | Reglas versionadas, aprobación de límites, simulación de contingencia y seguimiento de alertas. |
| BAN-05 · POL-03/07 | Separar iniciación y aprobación en operaciones internas sensibles. Limitar privilegios de emergencia por tiempo y alcance, con revisión independiente posterior. | Revisión de incompatibilidades, concesión, actividad y retiro de privilegios. |
| BAN-06 · POL-04 | Clasificar datos sujetos a secreto bancario y privacidad. Restringir finalidad, acceso, ubicación, conservación y eliminación. Usar datos sintéticos por defecto en pruebas. Proteger claves con custodia segregada y rotación verificable. | Mapa de datos, permisos, ciclo de claves y constancias de eliminación o preservación legal. |
| BAN-07 · POL-06 | Permitir reconstruir quién autorizó, qué se ejecutó y cuándo. Proteger integridad, sincronización horaria y acceso a registros. Mantener secretos y datos innecesarios fuera de la telemetría. | Reconstrucción de una operación disputada, controles de integridad y revisión de accesos. |
| BAN-08 · POL-02/07 | Negocio aprueba tolerancia de interrupción, tiempo objetivo de recuperación y pérdida admisible de datos por servicio. Probar restauración, continuidad y conciliación antes de reabrir. | Análisis de impacto, mediciones frente a objetivos y acta de recuperación. |
| BAN-09 · POL-06/07 | Ante incidentes, contener, preservar evidencia y evaluar afectación de clientes y fondos. Cumplimiento determina destinatarios, plazos y responsables de notificación según la obligación aplicable. | Cronología, decisión de notificar, acuses, acciones de protección al cliente y revisión posterior. |
| BAN-10 · POL-10 | Evaluar concentración, subcontratación, ubicación de datos y continuidad de terceros. Acordar derechos de auditoría, avisos de incidentes, devolución o eliminación de datos y salida probada. | Evaluación previa, contrato revisado, prueba de salida y baja de accesos. |
| BAN-11 · POL-07/09 | Revisar cambios, dependencias, hallazgos y plan de reversión antes de liberar. Retirar accesos, rutas y secretos al dar de baja una versión sin perder la evidencia exigible. | Aprobaciones independientes, resultados de pruebas, ensayo de reversión e inventario conciliado. |

El [plan de validación bancaria](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Validacion-Bancaria.md) identifica casos y responsables propuestos para estas condiciones.

## Decisión ante una transferencia de resultado incierto

```mermaid
flowchart TD
    A([El canal pierde la confirmación]) --> B["Conservar el identificador y mostrar<br/>Pendiente de confirmación"]
    B --> C["Operaciones consulta la fuente autorizada<br/>y concilia el movimiento"]
    C --> D{"¿Qué confirma la conciliación?"}
    D -->|"Débito registrado"| E["Confirmar el resultado al cliente<br/>sin generar otro débito"]
    D -->|"Sin débito y reintento autorizado"| F["Reintentar con el mismo identificador<br/>y conciliar el resultado"]
    D -->|"Diferencia o estado incierto"| G["Abrir incidente, asignar responsable y plazo,<br/>e informar el estado al cliente"]
    G --> H["Conciliar hasta resolver. Si requiere corrección<br/>manual, obtener aprobación independiente."]
    F --> C
    H --> C
```

Si el canal pierde la respuesta luego del envío, conservar el identificador y mostrar un estado pendiente de confirmación. Evitar un segundo débito. Operaciones consulta la fuente de registro autorizada y concilia el movimiento antes de reintentar, confirmar o compensar. Si persiste una diferencia, abrir un incidente con dueño y plazo según criticidad, comunicar el estado al cliente y mantener trazabilidad hasta su resolución. Toda corrección manual requiere autorización independiente.

Para aceptar BAN-03, simular en laboratorio una interrupción después del registro contable y antes de responder al canal. Verificar que el reintento represente la misma operación, que exista un único efecto financiero y que los registros y el estado comunicado coincidan. **Prueba pendiente.**

## Liberación y excepciones

Bloquear la liberación afectada si falta determinar una obligación vinculante, si se incumple una obligación aplicable, si queda un riesgo fuera de las facultades delegadas o si falta evidencia de autorización, integridad financiera o recuperación en una operación crítica. Escalar al responsable de negocio y a Riesgo. La aprobación de una excepción interna no dispensa requisitos legales ni habilita omitir estas condiciones de bloqueo.

Para otros desvíos internos, documentar exposición residual, control compensatorio probado, plan, vencimiento y autoridad con facultades suficientes. El solicitante no puede aprobar su propia excepción. Al vencer, suspender la autorización excepcional y reevaluar antes de continuar. Para servicios ya operativos, activar el plan de continuidad y protección al cliente según impacto.

## Anexo de aplicabilidad regulatoria pendiente

[Cumplimiento Regulatorio](../Cumplimiento%20Regulatorio/README.md) debe mantener el registro por entidad legal, país, producto, canal y tercero. Antes de la aprobación, validar cada instrumento en su fuente oficial vigente, registrar la interpretación de Cumplimiento y completar una fila por obligación. Identificar también las obligaciones contractuales de redes de pago cuando correspondan.

| Entidad y alcance | Autoridad, fuente, cláusula y vigencia | Obligación y plazo | Control y evidencia | Responsable, decisión y fecha |
|---|---|---|---|---|
| Por confirmar | Pendiente | Pendiente | Sin verificar | Cumplimiento · pendiente |

Registrar por separado requisitos de seguridad tecnológica, protección del usuario financiero, secreto y privacidad, pagos, tercerización, continuidad y reporte de incidentes. Para cada aviso registrar el hecho que inicia el cómputo, destinatario, plazo, canal y suplente. Revisar cambios regulatorios antes de su entrada en vigor.

## Supervisión

En cada revisión de riesgo, informar operaciones críticas sin evidencia vigente sobre el total de operaciones críticas, diferencias de conciliación abiertas por antigüedad e importe, incidentes con avisos vencidos, recuperaciones fuera de objetivo y excepciones vencidas. Adjuntar responsable, acción y fecha de resolución para cada desvío material. Escalar de inmediato los eventos que excedan la tolerancia aprobada.
