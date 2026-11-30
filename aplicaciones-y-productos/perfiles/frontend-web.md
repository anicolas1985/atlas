# Frontend web

## ¿Qué puede ejecutar el navegador y qué debe decidir el servidor?

Aplica a páginas renderizadas en servidor y aplicaciones web que ejecutan JavaScript. En el diseño, identificá los orígenes de scripts, los destinos de conexión y las operaciones que usan credenciales de sesión.

| Decisión de diseño | Prueba de aceptación | Evidencia para revisión |
|---|---|---|
| Renderizar datos variables con codificación adecuada al contexto. Para texto en el DOM, usar una API de texto. Reservar HTML enriquecido a campos con sanitización explícita. | Un texto de prueba con signos de marcado se muestra literalmente en la pantalla y conserva su valor al recargar. | Test del componente y captura del DOM resultante. |
| Publicar una CSP en modo de aplicación efectiva, con orígenes y directivas justificados. Registrar los terceros que reciben datos o ejecutan código. | Un recurso permitido carga. Un recurso de prueba fuera de la política queda bloqueado. | Cabecera observada en el navegador, inventario de terceros y resultado de ambas pruebas. |
| Validar permisos y datos definitivos en el servicio. En operaciones con cookies, documentar protección frente a solicitudes entre sitios. | El servicio deniega una operación fuera del permiso del usuario y una solicitud de cambio sin la prueba de origen exigida. El estado de negocio se conserva. | Prueba de integración con identidad sintética y registro del resultado. |

Una excepción para un tercero debe identificar origen, directiva, datos accesibles, responsable y vencimiento. El modo de reporte sirve para ajustar la política antes de habilitar el bloqueo.

**Trazabilidad.** [Anexo Web §§3.2–3.5](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). OWASP ASVS v5.0.0-1.2.1 (codificación, L1), v5.0.0-3.4.3 (CSP, L2) y v5.0.0-3.5.1 (solicitudes entre orígenes, L1, según mecanismo aplicable).

[ASVS 5.0.0, edición de referencia](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) · [Volver al dominio](../fundamentos/contexto-previo.md)

Estado: propuesta técnica para revisión.
