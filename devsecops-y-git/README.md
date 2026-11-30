# DevSecOps y Git

Preservar integridad del cambio y del artefacto desplegado.

[Volver a ATLAS](../README.md)

```mermaid
flowchart LR
    N0["Repositorio Git"]
    N1["Pipeline y pruebas"]
    N2["Registro de artefactos"]
    N3["Despliegue verificado"]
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

- [Entrega segura desde el cambio hasta producción](arquitecturas/entrega-segura-desde-el-cambio-hasta-produccion/README.md)
- [Incorporación y actualización de dependencias](arquitecturas/incorporacion-y-actualizacion-de-dependencias/README.md)
- [Integridad de repositorios y cambios en Git](arquitecturas/integridad-de-repositorios-y-cambios-en-git/README.md)
- [Procedencia y promoción de artefactos](arquitecturas/procedencia-y-promocion-de-artefactos/README.md)

## Dominios relacionados

- [Aplicaciones y productos digitales](../aplicaciones-y-productos/README.md)
- [APIs e integraciones](../apis-e-integraciones/README.md)
- [Fraude digital](../fraude-digital/README.md)

## Conocimiento de referencia OSA

- [CA-03 · Cadena de suministro y terceros](../osa/capacidades/CA-03/README.md)
- [CA-07 · Aplicaciones y APIs](../osa/capacidades/CA-07/README.md)
- [CA-09 · Cloud y plataformas](../osa/capacidades/CA-09/README.md)
- [Catálogo completo de patrones](../osa/patrones/README.md)
