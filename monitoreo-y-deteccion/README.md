# Monitoreo y detección

Recolectar y correlacionar eventos con cobertura e integridad.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Fuente de eventos"]
    N1["Transporte autenticado"]
    N2["SIEM y correlación"]
    N3["Analista y respuesta"]
    N0 --> N1 --> N2 --> N3
```

## Encontrá lo que necesitás

| Necesidad | Acceso |
|---|---|
| Diseñar o revisar | [Arquitecturas](arquitecturas/README.md) |
| Elegir una solución recurrente | [Patrones](patrones/README.md) |
| Implementar o integrar | [Ingenierías](ingenierias/README.md) |
| Verificar y aportar evidencia | [Controles y validaciones](controles/README.md) |
| Entender el alcance | [Fundamentos](fundamentos/README.md) |
| Consultar fuentes y normativa | [Referencias](referencias/README.md) |
| Evaluar una solución | [Preguntas rectoras](preguntas-rectoras.md) |

## Profundización técnica

- [Amenazas, controles y pruebas](controles/amenazas-y-pruebas.md)
- [Guía de ingeniería e implementación](ingenierias/guia-tecnica.md)

## Arquitecturas disponibles

- [Detección de pérdida de telemetría](arquitecturas/deteccion-de-perdida-de-telemetria/README.md)
- [Recolección e integridad de eventos de seguridad](arquitecturas/recoleccion-e-integridad-de-eventos-de-seguridad/README.md)
- [Trazabilidad de operaciones distribuidas](arquitecturas/trazabilidad-de-operaciones-distribuidas/README.md)

## Dominios relacionados

- [Todos los dominios](../README.md)

## Conocimiento de referencia OSA

- [CA-11 · Detección y operaciones de seguridad](../osa/capacidades/CA-11/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
