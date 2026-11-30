# Fundamentos: Secretos y variables

Separar configuración no sensible de credenciales y entregar secretos por identidad y ambiente.

Vista conceptual de referencia, no inventario de producción.

```mermaid
flowchart LR
    N0["Carga autorizada"]
    N1["Identidad de workload"]
    N2["Gestor de secretos"]
    N3["Servicio destino"]
    N0 --> N1 --> N2 --> N3
```

[Preguntas rectoras](../preguntas-rectoras.md) · [Referencias](../referencias/README.md)
