![Product Security y DevSecOps](../../.atlas/visual/domain-07.svg)

[Inicio](../../README.md) · [Product Security y DevSecOps](../README.md) · [Patrones](../../Patrones/README.md)

# Seguridad de APIs

> **Arquitectura de referencia propuesta · no normativa · no probada.** No representa la arquitectura corporativa actual.

## Gobierno y adopción del piloto

[Capas de gobierno y ejecución de BAN-03](Capas-BAN-03.md)

[Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Validación bancaria](Validacion-Bancaria.md) · [Excepciones](Excepciones.md)

Los documentos de gobierno están en revisión. Para evaluar una API, seleccioná los patrones aplicables y registrá los resultados en la matriz de trazabilidad.

## Propósito y riesgo
Reducir el riesgo de abuso de identidad, objetos y recursos. Aplicar cuando el proceso o recurso esté dentro del alcance de esta capacidad. Dimensionar controles por impacto, exposición, datos y dependencias; no asumir adopción universal.

## La historia en una página

Una API es la puerta por la que otros sistemas y personas piden cosas a tu organización. Casi todos los incidentes tienen la misma forma: la puerta abre cuando no debía (autenticación o autorización rotas), deja pasar demasiado (consumo sin límite, flujos abusados) o el servidor sale a lugares que no debía (SSRF y terceros). Esta capacidad cuenta ese recorrido con cuatro patrones, cada uno con arquitectura en vistas, amenazas STRIDE por flujo, parametría con riesgos en ambos sentidos y casos de prueba ejecutables en laboratorio.

| Patrón | Pregunta que responde | Cubre (OWASP API 2023) |
|---|---|---|
| [API REST con OAuth y JWT](Patrones/API%20REST/README.md) | ¿Quién llama y con qué derecho sobre qué objeto? | API1, API2, API3, API4, API9; parcial API8 |
| [API servicio a servicio](Patrones/API%20servicio%20a%20servicio/README.md) | ¿Cómo se identifica un servicio sin usuario y con qué alcance? | API2; refuerza API4 y API8 en servicios |
| [Autorización por función](Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md) | ¿Esta función y este flujo de negocio están permitidos para este rol? | API5, API6 |
| [Consumo seguro de APIs externas](Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md) | ¿A dónde sale el servidor y qué acepta de vuelta? | API7, API10 |

## Cobertura frente a OWASP API Security Top 10 (2023)

| Riesgo | Estado | Dónde |
|---|---|---|
| API1 · Autorización a nivel de objeto | Cubierto a nivel de patrón | [API REST](Patrones/API%20REST/README.md); prueba en [Security Testing](../Security%20Testing/README.md) |
| API2 · Autenticación rota | Cubierto | API REST y servicio a servicio |
| API3 · Autorización a nivel de propiedad | Cubierto a nivel de patrón | API REST |
| API4 · Consumo de recursos sin límite | Cubierto a nivel de patrón | Cuota, timeout, tamaño de cuerpo y de página en API REST; cuotas en los demás patrones |
| API5 · Autorización por función | Cubierto a nivel de patrón | Autorización por función |
| API6 · Flujos de negocio sensibles | Cubierto a nivel de patrón | Autorización por función (límite por flujo) |
| API7 · SSRF | Cubierto a nivel de patrón | Consumo seguro de APIs externas |
| API8 · Configuración insegura | Parcial | Métodos, cabeceras, errores y CORS en API REST; falta endurecimiento de plataforma y de infraestructura |
| API9 · Gestión inadecuada del inventario | Cubierto a nivel de patrón | Catálogo de rutas, inventario, especificación publicada y retiro de versiones en API REST; falta descubrimiento continuo automatizado |
| API10 · Consumo inseguro de APIs | Cubierto a nivel de patrón | Consumo seguro de APIs externas |

«Cubierto a nivel de patrón» significa que existe diseño, parametría y casos de prueba escritos; **ninguna prueba se ha ejecutado contra un entorno real** y las cláusulas de OWASP API Security 2023 y NIST SP 800-53 Rev.5 están contrastadas con su texto fuente (el valor numérico de cada parámetro sigue siendo criterio); las demás referencias (RFC, OpenID Connect) siguen sin contrastar.

## Siguiente en la hoja de ruta
Descubrimiento continuo de APIs (API9) y endurecimiento de plataforma (API8), GraphQL y gRPC como variantes de superficie, y webhooks entrantes.

## Arquitectura e ingeniería detallada

[Flujos, datos, configuración y validación](Ingenier%C3%ADa.md) · [OpenAPI de referencia](Patrones/API%20REST/openapi.yaml) · [Estándar de diagramas y páginas](../../.atlas/visual/Estandar-de-diagramas.md)

## Arquitectura funcional

```mermaid
flowchart LR
  A["Consumidor"] -->|"Entrada y contexto"| B["Gateway y servicio"]
  B -->|"Resultado o decisión controlada"| C["Datos"]
  B -->|"Evidencia sin secretos"| D["Registro autorizado"]
```

Flujo lógico de referencia, no topología de despliegue. Identificar límites organizativos y de confianza reales antes de implementar; no confundir el paso de información con autorización.

## Ingeniería de seguridad
| Elemento | Propuesta contextual |
|---|---|
| Riesgo principal | Abuso de identidad, objetos y recursos |
| Controles | Autenticar, autorizar por objeto y tenant, validar esquema y cuotas, inventariar endpoints |
| Parametría | TTL, tamaño, timeout y rate limit por riesgo y capacidad; ver patrón de referencia |
| Dependencias | Identidad, dueño del recurso, fuente de datos confiable y registro de decisiones según aplicabilidad. |
| Fallo | Si la decisión, configuración o evidencia no es verificable, no asumir éxito; escalar, aplicar estrategia de fallo aprobada y documentar impacto. |

## Preguntas regentes
- ¿Qué activos, actores y procesos intervienen en seguridad de apis?
- ¿Qué evidencia demuestra que se controla abuso de identidad, objetos y recursos?
- ¿Quién define y autoriza la parametría, las excepciones y la respuesta ante una dependencia indisponible?
- ¿Qué alternativa reduce mejor el riesgo y qué efectos operativos introduce?

## Implementación y operación
1. Inventariar alcance, asignar dueño, identificar entradas y dependencias.
2. Diseñar el control: Autenticar, autorizar por objeto y tenant, validar esquema y cuotas, inventariar endpoints.
3. Establecer configuración y criterios de fallo: TTL, tamaño, timeout y rate limit por riesgo y capacidad; ver patrón de referencia.
4. Implementar en entorno autorizado; registrar versión y cambios, monitorear desvíos y definir escalamiento y recuperación.
5. Ejecutar pruebas antes de declarar efectividad. Las excepciones requieren autoridad formal cuando afectan requisitos vinculantes.

## Validación propuesta
| Caso | Criterio |
|---|---|
| Positivo | Flujo autorizado y válido produce resultado esperado, con evidencia trazable. |
| Negativo | Token válido de otro tenant intenta acceso a objeto; rechazo sin datos |
| Falla de dependencia | Indisponibilidad o datos inválidos: observar estrategia prevista y evitar éxito silencioso. |
| Evidencia | Resultado, fecha, alcance, versión, ejecutor y artefactos de prueba sin secretos. |

Indicador sugerido: **APIs inventariadas con pruebas de autorización y límites**. Definir población, ventana y fuente antes de medir. Sin datos reales ni resultados de pruebas.

## Referencias y relación transversal
- [Marco de referencia del dominio](https://csrc.nist.gov/pubs/sp/800/218/final) (referencia primaria; mapeo exacto por cláusula pendiente).
- [Criterios transversales de arquitectura e ingeniería](../../.atlas/feature-01/README.md).
- [Patrones del dominio](../README.md#patrones-de-referencia).

## Estado
Reference: propuesta inicial. Current/Target/GAP/ADR corporativos: no establecidos sin evidencia autorizada. Patrones especializados, contratos, configuración por tecnología y pruebas ejecutadas requieren desarrollo y revisión según aplicabilidad.
