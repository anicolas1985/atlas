# Validación de entradas y salidas

## ¿Dónde se valida cada entrada y cómo se construye la salida?

Aplica al ingreso al gateway, al servicio que ejecuta la operación y a las respuestas de proveedores. Para cada frontera, registrar formato, tamaño permitido, campos obligatorios, valores admisibles y tratamiento de errores.

| Frontera | Decisión | Prueba de aceptación |
|---|---|---|
| Gateway | Aplicar contrato de transporte, tamaño y tipo de contenido antes de derivar. Documentar qué validaciones soporta para cada ruta. | Un mensaje válido llega al servicio. Un tipo de contenido no admitido recibe el error definido y el servicio no lo procesa. |
| Servicio | Validar el significado de los datos con estado y permisos actuales. Asignar explícitamente los campos que el cliente puede modificar. | Un pedido con formato válido y transición de estado inválida se rechaza sin persistencia ni evento de negocio. Un campo reservado jamás modifica el registro. |
| Proveedor | Validar esquema y valores de la respuesta antes de usarlos para decidir. Definir qué ocurre ante respuesta incompleta, error o demora. | Ante un estado desconocido del proveedor, el servicio conserva la operación en el estado previsto y deja una referencia de diagnóstico. |
| Salida | Serializar con el tipo real de la respuesta. Seleccionar campos por contrato y permiso. Codificar para el contexto final si se inserta un valor en HTML. | El contrato de respuesta coincide con el cuerpo, omite campos internos y los errores permiten correlación sin exponer datos sensibles. |

**Evidencia.** Adjuntar la versión del contrato, la ruta, el resultado esperado y observado y una correlación entre gateway y servicio con datos sintéticos. Para GraphQL, documentar los límites por operación y la autorización en resolvers. Para WebSocket, identificar validación y autorización por mensaje durante la sesión.

**Trazabilidad.** [Anexo APIs §3.2](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/apis.md) y [Anexo Web §§3.2–3.3](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). OWASP ASVS v5.0.0-2.2.1 (reglas funcionales, L1), v5.0.0-2.2.2 (validación en servicio confiable, L1), v5.0.0-4.1.1 (tipo de respuesta, L1).

[ASVS 5.0.0, edición de referencia](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) · [Volver al dominio](../fundamentos/contexto-previo.md)

Estado: propuesta técnica para revisión.
