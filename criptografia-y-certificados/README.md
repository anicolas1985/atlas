# Criptografía y certificados

Proteger datos y comunicaciones mediante claves custodiadas y certificados con ciclo de vida.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Consumidor"]
    N1["Servicio criptográfico"]
    N2["Custodia de claves"]
    N3["Verificador"]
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

- [Custodia y uso de claves criptográficas](arquitecturas/custodia-y-uso-de-claves-criptograficas/README.md)
- [Emisión renovación y revocación de certificados](arquitecturas/emision-renovacion-y-revocacion-de-certificados/README.md)

## Dominios relacionados

- [Identidad y autenticación](../identidad-y-autenticacion/README.md)
- [Autorización y accesos](../autorizacion-y-accesos/README.md)
- [Secretos y variables](../secretos-y-variables/README.md)
- [Protección de datos](../proteccion-de-datos/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-04 · Identidad y accesos](../osa/capacidades/CA-04/README.md)
- [CA-08 · Datos e información](../osa/capacidades/CA-08/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
