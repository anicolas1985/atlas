# ATLAS

*Advanced Technical Library for Architecture and Security*

Catálogo interno de Ingeniería y Arquitectura de Seguridad. Una célula puede consultar qué diseño aplica, por qué se eligió y cómo verificarlo. Las referencias publicadas indican su estado de revisión.

| ¿Qué necesitás? | Por dónde empezar |
|---|---|
| Diseñar o revisar una solución | **[Arquitecturas](arquitecturas/README.md)** · Explorá por capacidad OSA o por nombre. Cada ficha identifica el diseño objetivo y sus criterios de aceptación. |
| Obtener un artefacto | **[Ingenierías](ingenierias/README.md)** · Índice de distribución por plataforma y versión. La primera ficha de artefacto está pendiente de publicación. |

## Cómo se relacionan diseño, artefacto y evidencia

El diagrama muestra el recorrido previsto para una ingeniería publicada.

```mermaid
flowchart TD
    A[Arquitectura de referencia] -->|Define qué comprobar| B[Criterios de aceptación]
    A -->|Se implementa mediante| C[Ingeniería versionada]
    C -->|Entrega| D[Artefacto y pruebas reutilizables]
    D --> E[Integración en la solución]
    B --> E
    E -->|Registra versión y resultado| F[Evidencia de la implementación]
```

Antes de adoptar un artefacto, comprobá la compatibilidad de la versión y el alcance de su validación. La célula registra qué versión usa y prueba los controles que dependen de su integración. SAE revisa esas declaraciones y evalúa con el responsable el impacto de los cambios de arquitectura.

## Estructura de carpetas

```text
ATLAS/
├── arquitecturas/       Índice por capacidad y nombre
├── ingenierias/         Fichas de distribución de artefactos
├── dominios/            Fichas técnicas, perfiles y vistas de arquitectura
├── recorridos/          Guías de lectura por trabajo a realizar
├── marcos-y-fuentes/    Normativa y referencias de diseño
├── registros/           Implementaciones, brechas, transiciones y excepciones
├── fundamentos/         Criterios editoriales y relaciones entre diseños
├── controles-internos/  Controles de calidad y trazabilidad de ATLAS
├── scripts-internos/    Validaciones, índices y análisis de impacto
└── .github/             Automatización del repositorio
```

**Recorridos:** [DevSecOps](recorridos/devsecops.md) · [Seguridad de productos](recorridos/seguridad-de-productos.md).

**Para revisar un diseño:** [Fuentes](marcos-y-fuentes/README.md) · [Dependencias entre arquitecturas](fundamentos/relaciones.md) · [Implementaciones y excepciones](registros/README.md).

**Para mantener el catálogo:** [Criterios editoriales](fundamentos/README.md) · [Controles internos](controles-internos/README.md) · [Scripts internos](scripts-internos/README.md).
