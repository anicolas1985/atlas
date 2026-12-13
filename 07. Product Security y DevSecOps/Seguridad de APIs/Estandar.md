# Estándar técnico de seguridad de APIs

[Seguridad de APIs](README.md) · [Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Excepciones](Excepciones.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Uso de los criterios

Cada criterio expresa una condición de aceptación propuesta para su ámbito. Registrar por operación si aplica y quién revisó la decisión. Una condición aplicable sin evidencia queda pendiente. Los valores de [config.yaml](Patrones/API%20REST/config.yaml) son hipótesis de laboratorio. El dueño del servicio debe documentar los valores elegidos, su fundamento y la fecha de revisión.

Las etiquetas API1 a API10 remiten a la [taxonomía OWASP API Security 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/). Identifican riesgos, sin atribuir a OWASP los umbrales o decisiones del piloto.

### STD-API-001

**Inventario y ciclo de vida** · LIN-01 · API9 · Responsable propuesto de la verificación — Producto

Conciliar rutas y métodos publicados con el catálogo, el contrato y el responsable. Registrar fecha de retiro y confirmar el cierre de cada versión vencida.

**Evidencia esperada** — Inventario fechado, diferencias resueltas y respuesta de la versión retirada.

### STD-API-002

**Clasificación** · LIN-02 · Gestión de riesgo · Responsable propuesto de la verificación — Dueño del servicio

Identificar consumidores, exposición, sensibilidad de datos, impacto y dependencias antes de publicar. Reevaluar al modificar cualquiera de ellos.

**Evidencia esperada** — Ficha de riesgo aprobada y patrones seleccionados.

### STD-API-003

**Identidad** · LIN-04 · API2 · Responsable propuesto de la verificación — Identidad

En REST interactiva usar código de autorización con PKCE S256 y redirección exacta. Validar firma, algoritmo permitido, emisor, audiencia y vigencia. Para servicios documentar la identidad de carga de trabajo.

**Evidencia esperada** — Decisiones del emisor y gateway sin credenciales, más revisión de la política de emisión.

### STD-API-004

**Datos mínimos** · LIN-05 · API3 · Responsable propuesto de la verificación — Backend

Definir campos legibles y modificables por operación y rol. Validar la respuesta completa contra el esquema y los permisos del solicitante.

**Evidencia esperada** — Resultado de validación de tipos, campos obligatorios, límites y atributos excluidos.

### STD-API-005

**Entradas y salidas** · LIN-06 · API8 · Responsable propuesto de la verificación — Backend

Validar ruta, método, tipo y esquema en cada interfaz. Usar consultas parametrizadas al acceder a datos. Activar límites de página solo para listados.

**Evidencia esperada** — Contrato, revisión de acceso a datos y resultados por operación aplicable.

### STD-API-006

**Transporte** · LIN-07 · API8 · Responsable propuesto de la verificación — Plataforma

Documentar cada conexión de red, exigir transporte cifrado y verificar la identidad del par. Registrar el perfil criptográfico aprobado.

**Evidencia esperada** — Configuración efectiva y evidencia de verificación por enlace.

### STD-API-007

**Secretos** · LIN-08 · API2 · Responsable propuesto de la verificación — Identidad

Asignar dueño, custodia, permisos, rotación y revocación a cada secreto. Excluir secretos de repositorios, registros y evidencias.

**Evidencia esperada** — Registro de rotación y revisión de accesos sin valores secretos.

### STD-API-008

**Recursos** · LIN-09 · API4 · Responsable propuesto de la verificación — Plataforma

Definir cuotas por sujeto, ventanas, límites de tamaño y tiempos de espera según capacidad. Comprobar el umbral y el aislamiento entre sujetos.

**Evidencia esperada** — Mediciones por ventana y sujeto, umbral aprobado y eventos correlacionados.

### STD-API-009

**Flujos sensibles** · LIN-10 · API5 y API6 · Responsable propuesto de la verificación — Producto

Identificar acciones sensibles y definir permisos, frecuencia y límites acumulados por flujo. Revisar el impacto en usuarios legítimos.

**Evidencia esperada** — Matriz de roles y resultados por operación y umbral.

### STD-API-010

**Configuración segura** · LIN-11 · API8 · Responsable propuesto de la verificación — Plataforma

Publicar únicamente métodos y orígenes aprobados, aislar el backend y limitar el detalle de errores. Revisar también la configuración de infraestructura.

**Evidencia esperada** — Rutas efectivas, reglas de acceso y revisión de plataforma.

### STD-API-011

**Observabilidad** · LIN-12 · Operación · Responsable propuesto de la verificación — Operaciones

Correlacionar las decisiones por petición. Definir plazo de alerta y retención. Verificar por separado continuidad de eventos y ausencia de secretos.

**Evidencia esperada** — Alerta fechada, política de retención y revisión de campos redactados.

### STD-API-012

**Autorización por objeto y función** · LIN-03 · API1, API3 y API5 · Responsable propuesto de la verificación — Backend

Verificar permiso de operación, objeto y propiedades en cada solicitud. Derivar el tenant de la identidad validada y denegar ante decisión indeterminada.

**Evidencia esperada** — Decisión correlacionada con recurso y rol, incluidos permiso insuficiente y objeto ajeno.

### STD-API-013

**Dependencias externas** · LIN-13 · API7 y API10 · Responsable propuesto de la verificación — Integraciones

Aprobar destinos, limitar tiempos y tamaño, validar la respuesta antes de usarla y definir el comportamiento ante indisponibilidad.

**Evidencia esperada** — Registro de destinos, contrato y resultado ante fallo.

### STD-API-014

**Aseguramiento** · LIN-14 · Aseguramiento · Responsable propuesto de la verificación — Calidad

Vincular cada requisito aplicable con una prueba o revisión, resultado esperado, resultado observado y evidencia versionada. Repetir al cambiar el control.

**Evidencia esperada** — Informe por versión con brechas, responsables y decisión.

### STD-API-015

**Excepciones** · LIN-15 · Gobierno · Responsable propuesto de la verificación — Riesgo

Registrar requisito, alcance, riesgo residual, compensación verificada, responsables y vencimiento. Reabrir la decisión ante cambios de riesgo.

**Evidencia esperada** — Resolución fechada, seguimiento y prueba de cierre.

### STD-API-016

**Retiro de versiones** · LIN-16 · API9 · Responsable propuesto de la verificación — Producto

Acordar la migración con consumidores, comunicar el plazo, retirar rutas y credenciales específicas y conciliar el inventario final.

**Evidencia esperada** — Aviso de retiro, confirmación de migración y catálogo reconciliado.
