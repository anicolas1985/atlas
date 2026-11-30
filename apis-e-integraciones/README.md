# APIs e integraciones

Exponer y consumir servicios y mensajes con fronteras explícitas de confianza.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Consumidor"]
    N1["Gateway o broker"]
    N2["Servicio y autorización"]
    N3["Datos o tercero"]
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

- [Consumo de APIs de terceros](arquitecturas/consumo-de-apis-de-terceros/README.md)
- [Integración asíncrona por mensajes y eventos](arquitecturas/integracion-asincrona-por-mensajes-y-eventos/README.md)
- [Intercambio de archivos entre organizaciones](arquitecturas/intercambio-de-archivos-entre-organizaciones/README.md)
- [Publicación de APIs mediante gateway](arquitecturas/publicacion-de-apis-mediante-gateway/README.md)

## Perfiles

- [Manejo de archivos](perfiles/manejo-de-archivos.md)
- [Validación de entradas y salidas](perfiles/validacion-de-entradas-y-salidas.md)

## Dominios relacionados

- [Aplicaciones y productos digitales](../aplicaciones-y-productos/README.md)
- [DevSecOps y Git](../devsecops-y-git/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-07 · Aplicaciones y APIs](../osa/capacidades/CA-07/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
