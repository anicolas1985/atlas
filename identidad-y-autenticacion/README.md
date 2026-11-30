# Identidad y autenticación

Establecer identidades de personas y cargas, sesiones y recuperación de autenticadores.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Persona o carga"]
    N1["Proveedor de identidad"]
    N2["Validación de token"]
    N3["Aplicación"]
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

- [Autenticación de personas y gestión de sesión](arquitecturas/autenticacion-de-personas-y-gestion-de-sesion/README.md)
- [Enrolamiento y recuperación de autenticadores](arquitecturas/enrolamiento-y-recuperacion-de-autenticadores/README.md)
- [Identidad de cargas de trabajo](arquitecturas/identidad-de-cargas-de-trabajo/README.md)

## Dominios relacionados

- [Autorización y accesos](../autorizacion-y-accesos/README.md)
- [Secretos y variables](../secretos-y-variables/README.md)
- [Criptografía y certificados](../criptografia-y-certificados/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-04 · Identidad y accesos](../osa/capacidades/CA-04/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
