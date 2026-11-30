# Cloud e infraestructura

Separar cuentas y ambientes mediante guardrails y auditoría.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Identidad operativa"]
    N1["Plano de gobierno"]
    N2["Cuenta o ambiente"]
    N3["Carga y telemetría"]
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

- [Aislamiento de cuentas y ambientes cloud](arquitecturas/aislamiento-de-cuentas-y-ambientes-cloud/README.md)

## Dominios relacionados

- [Secretos y variables](../secretos-y-variables/README.md)
- [Contenedores y Kubernetes](../contenedores-y-kubernetes/README.md)
- [Redes y comunicaciones](../redes-y-comunicaciones/README.md)

## Conocimiento de referencia OSA

- [CA-09 · Cloud y plataformas](../osa/capacidades/CA-09/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
