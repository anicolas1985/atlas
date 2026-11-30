# Fundamentos: Contenedores y Kubernetes

Aislar cargas, minimizar privilegios y proteger plano de control.

Vista conceptual de referencia, no inventario de producción.

```mermaid
flowchart LR
    N0["Imagen verificada"]
    N1["Admisión y políticas"]
    N2["Pod aislado"]
    N3["Recurso autorizado"]
    N0 --> N1 --> N2 --> N3
```

[Preguntas rectoras](../preguntas-rectoras.md) · [Referencias](../referencias/README.md)
