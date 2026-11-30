# Fundamentos: APIs e integraciones

Exponer y consumir servicios y mensajes con fronteras explícitas de confianza.

Vista conceptual de referencia, no inventario de producción.

```mermaid
flowchart LR
    N0["Consumidor"]
    N1["Gateway o broker"]
    N2["Servicio y autorización"]
    N3["Datos o tercero"]
    N0 --> N1 --> N2 --> N3
```

[Contexto anterior](contexto-previo.md)

[Preguntas rectoras](../preguntas-rectoras.md) · [Referencias](../referencias/README.md)
