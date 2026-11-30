# Redes y comunicaciones

Autorizar flujos entre zonas y controlar exposición y egreso.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Origen"]
    N1["Control de red"]
    N2["Zona destino"]
    N3["Telemetría"]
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

- [Conectividad privada entre entornos](arquitecturas/conectividad-privada-entre-entornos/README.md)
- [Control de salidas hacia terceros](arquitecturas/control-de-salidas-hacia-terceros/README.md)
- [Segmentación entre zonas de confianza](arquitecturas/segmentacion-entre-zonas-de-confianza/README.md)

## Dominios relacionados

- [Cloud e infraestructura](../cloud-e-infraestructura/README.md)

## Conocimiento de referencia OSA

- [CA-06 · Redes e infraestructura](../osa/capacidades/CA-06/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
