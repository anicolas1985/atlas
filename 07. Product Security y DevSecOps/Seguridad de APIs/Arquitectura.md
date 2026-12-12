# Arquitectura de referencia de APIs

[Seguridad de APIs](README.md) · [Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Excepciones](Excepciones.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Selección de patrones

| Escenario | Patrón | Decisión que debe quedar documentada |
|---|---|---|
| REST · Persona que consulta recursos de un tenant | [API REST con OAuth y JWT](Patrones/API%20REST/README.md) | Identidad, permisos por objeto y propiedades visibles |
| S2S · Servicio sin usuario interactivo | [API servicio a servicio](Patrones/API%20servicio%20a%20servicio/README.md) | Identidad del servicio y alcance de sus permisos |
| Función · Acción privilegiada o flujo sensible | [Autorización por función](Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md) | Rol, operación y límites de negocio |
| Externas · Integración saliente | [Consumo seguro de APIs externas](Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md) | Destino permitido y validación de datos recibidos |

Los patrones se combinan. Una consulta interactiva que invoca otro servicio requiere decidir cómo se conserva la identidad del usuario y con qué permisos actúa el servicio intermediario.

## Límites de confianza en REST

```mermaid
flowchart LR
 A[Emisor] -->|Token| C[Cliente]
 A -->|Claves públicas| G[Gateway]
 C -->|Petición| G
 G -->|Identidad verificada| B[Servicio]
 B -->|Consulta acotada al tenant| D[(Datos)]
 G -->|Decisión| T[Telemetría]
 B -->|Decisión| T
```

El gateway comprueba credencial, ruta, alcance y cuota. El servicio valida la procedencia del contexto y decide sobre el objeto y sus propiedades. La capa de datos aplica el filtro de tenant y los permisos del rol. El servicio filtra la respuesta y correlaciona su decisión con el evento de entrada.

Si falta una decisión de autorización, denegar el acceso protegido. Si falta telemetría, activar el procedimiento de pérdida de cobertura y registrar qué evidencia quedó pendiente. Ver los [flujos de ingeniería](Ingenier%C3%ADa.md) y las [vistas detalladas](Patrones/API%20REST/README.md).
