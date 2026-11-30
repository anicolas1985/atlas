# Fraude digital

Vincular señales, autenticación e intención para prevenir abuso.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Operación"]
    N1["Señales de riesgo"]
    N2["Decisión permitir desafiar bloquear"]
    N3["Ejecución condicionada"]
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

- [Confianza en dispositivos y señales](arquitecturas/confianza-en-dispositivos-y-senales/README.md)
- [Evaluación adaptativa de operaciones](arquitecturas/evaluacion-adaptativa-de-operaciones/README.md)
- [Protección frente a automatización abusiva](arquitecturas/proteccion-frente-a-automatizacion-abusiva/README.md)

## Dominios relacionados

- [Identidad y autenticación](../identidad-y-autenticacion/README.md)
- [Autorización y accesos](../autorizacion-y-accesos/README.md)
- [Secretos y variables](../secretos-y-variables/README.md)
- [Criptografía y certificados](../criptografia-y-certificados/README.md)
- [Aplicaciones y productos digitales](../aplicaciones-y-productos/README.md)
- [APIs e integraciones](../apis-e-integraciones/README.md)
- [DevSecOps y Git](../devsecops-y-git/README.md)

## Conocimiento de referencia OSA

- [CA-04 · Identidad y accesos](../osa/capacidades/CA-04/README.md)
- [CA-05 · Dispositivos y endpoints](../osa/capacidades/CA-05/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
