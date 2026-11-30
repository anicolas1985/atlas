# Autorización y accesos

Decidir y aplicar permisos sobre recursos, servicios y cuentas privilegiadas.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Sujeto"]
    N1["Punto de aplicación"]
    N2["Motor de políticas"]
    N3["Recurso"]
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

- [Acceso privilegiado temporal](arquitecturas/acceso-privilegiado-temporal/README.md)
- [Autorización delegada por el usuario](arquitecturas/autorizacion-delegada-por-el-usuario/README.md)
- [Autorización entre servicios](arquitecturas/autorizacion-entre-servicios/README.md)
- [Autorización sobre recursos de negocio](arquitecturas/autorizacion-sobre-recursos-de-negocio/README.md)

## Dominios relacionados

- [Identidad y autenticación](../identidad-y-autenticacion/README.md)
- [Secretos y variables](../secretos-y-variables/README.md)
- [Criptografía y certificados](../criptografia-y-certificados/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-04 · Identidad y accesos](../osa/capacidades/CA-04/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
