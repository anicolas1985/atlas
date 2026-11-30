# Aplicaciones y productos digitales

Preservar intención, autorización, integridad y estado de las operaciones digitales.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Cliente no confiable"]
    N1["Backend"]
    N2["Validación y autorización"]
    N3["Estado persistente"]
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

- [Confirmación e integridad de operaciones](arquitecturas/confirmacion-e-integridad-de-operaciones/README.md)
- [Continuidad segura de operaciones entre canales](arquitecturas/continuidad-segura-de-operaciones-entre-canales/README.md)
- [Ejecución única ante reintentos y concurrencia](arquitecturas/ejecucion-unica-ante-reintentos-y-concurrencia/README.md)

## Perfiles

- [Frontend web](perfiles/frontend-web.md)

## Dominios relacionados

- [APIs e integraciones](../apis-e-integraciones/README.md)
- [DevSecOps y Git](../devsecops-y-git/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-07 · Aplicaciones y APIs](../osa/capacidades/CA-07/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
