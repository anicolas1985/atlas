# Contenedores y Kubernetes

Aislar cargas, minimizar privilegios y proteger plano de control.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Imagen verificada"]
    N1["Admisión y políticas"]
    N2["Pod aislado"]
    N3["Recurso autorizado"]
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

- [Aislamiento y ejecución de contenedores](arquitecturas/aislamiento-y-ejecucion-de-contenedores/README.md)
- [Protección del plano de control de Kubernetes](arquitecturas/proteccion-del-plano-de-control-de-kubernetes/README.md)

## Dominios relacionados

- [Secretos y variables](../secretos-y-variables/README.md)
- [Cloud e infraestructura](../cloud-e-infraestructura/README.md)

## Conocimiento de referencia OSA

- [CA-09 · Cloud y plataformas](../osa/capacidades/CA-09/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
