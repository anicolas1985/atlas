# Secretos y variables

Separar configuración no sensible de credenciales y entregar secretos por identidad y ambiente.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Carga autorizada"]
    N1["Identidad de workload"]
    N2["Gestor de secretos"]
    N3["Servicio destino"]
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

- [Gestión de configuración y variables](arquitecturas/gestion-de-configuracion-y-variables/README.md)
- [Gestión de secretos para aplicaciones](arquitecturas/gestion-de-secretos-para-aplicaciones/README.md)

## Dominios relacionados

- [Identidad y autenticación](../identidad-y-autenticacion/README.md)
- [Autorización y accesos](../autorizacion-y-accesos/README.md)
- [Criptografía y certificados](../criptografia-y-certificados/README.md)
- [Contenedores y Kubernetes](../contenedores-y-kubernetes/README.md)
- [Cloud e infraestructura](../cloud-e-infraestructura/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-04 · Identidad y accesos](../osa/capacidades/CA-04/README.md)
- [CA-07 · Aplicaciones y APIs](../osa/capacidades/CA-07/README.md)
- [CA-09 · Cloud y plataformas](../osa/capacidades/CA-09/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
