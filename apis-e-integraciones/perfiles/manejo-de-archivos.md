# Manejo de archivos

## ¿Cuándo se puede procesar o entregar un archivo recibido?

Aplica a adjuntos de productos digitales y archivos recibidos por integraciones. Registrar quién puede cargar, consultar y descargar, qué formatos requiere el negocio, y qué componente puede liberar el contenido.

| Etapa | Decisión de arquitectura | Prueba de aceptación |
|---|---|---|
| Recepción | Asignar un identificador interno. Verificar tamaño, extensión y contenido esperado. Para comprimidos, limitar también el tamaño expandido y el número de entradas. | Un archivo permitido dentro de los límites ingresa en cuarentena. Una discrepancia de tipo o un exceso de límite genera rechazo trazable. |
| Inspección | Mantener la cuarentena privada, sin ejecución y separada del almacenamiento disponible para consumo. Vincular el dictamen antimalware a la versión exacta del objeto. | Con el analizador indisponible, el archivo sigue pendiente y no admite descarga. Un dictamen de otra versión no libera el objeto. |
| Entrega | Verificar en cada solicitud el permiso sobre el objeto. Usar nombre de descarga controlado, tipo correcto y disposición como adjunto cuando corresponda. | El titular autorizado descarga la versión liberada. Una segunda identidad de prueba sin relación con el objeto recibe una denegación. |
| Fin de vida | Definir retención por clase de dato y eliminar las copias temporales según esa regla. Registrar las decisiones por identificador, evitando volcar el contenido. | Una muestra vencida deja de estar disponible. El registro permite reconstruir recepción, decisión y eliminación. |

**Evidencia.** Conservar transiciones de estado, versión del objeto, identidad del proceso que lo liberó y resultados de descarga permitida y denegada. Para intercambios entre organizaciones, verificar además origen, integridad y completitud en la arquitectura de intercambio.

**Trazabilidad.** [Anexo Web §3.2](../../_interno/marcos-y-fuentes/normativa-interna/si-nor-09/web.md). OWASP ASVS v5.0.0-5.2.1 y v5.0.0-5.2.2 (tamaño y tipo, L1), v5.0.0-5.2.3 (comprimidos, L2), v5.0.0-5.3.2 (rutas, L1) y v5.0.0-5.4.1 (nombre de descarga, L2). Cuarentena, liberación por versión y trazabilidad son decisiones propuestas para ATLAS.

[ASVS 5.0.0, edición de referencia](https://github.com/OWASP/ASVS/releases/tag/v5.0.0) · [Volver al dominio](../fundamentos/contexto-previo.md)

Estado: propuesta técnica para revisión.
