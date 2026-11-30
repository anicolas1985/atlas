# Contención y recuperación

Limitar propagación y restaurar desde un estado confiable.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Incidente"]
    N1["Contención selectiva"]
    N2["Restauración verificada"]
    N3["Reingreso controlado"]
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

- [Aislamiento selectivo de cargas comprometidas](arquitecturas/aislamiento-selectivo-de-cargas-comprometidas/README.md)
- [Reingreso controlado a producción](arquitecturas/reingreso-controlado-a-produccion/README.md)
- [Restauración desde un estado confiable](arquitecturas/restauracion-desde-un-estado-confiable/README.md)

## Dominios relacionados

- [Todos los dominios](../README.md)

## Conocimiento de referencia OSA

- [CA-12 · Respuesta a incidentes y continuidad](../osa/capacidades/CA-12/README.md)
- [CA-13 · Continuidad y recuperación de TI](../osa/capacidades/CA-13/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
