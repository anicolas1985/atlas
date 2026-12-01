# Estructura y navegación de ATLAS

Propuesta de organización de carpetas, niveles de navegación y referencias cruzadas. Documento de decisión: no modifica rutas existentes.

## Diagnóstico de la estructura actual

| Aspecto | Situación verificada | Consecuencia |
|---|---|---|
| Dominios | 15, cada uno con carpetas `arquitecturas`, `controles`, `fundamentos`, `ingenierias`, `patrones` y `referencias` | La forma se repite, pero la entrada al dominio depende de README con enlaces largos. |
| Arquitecturas por dominio | Entre 0 y 4. *Inteligencia artificial* no tiene ninguna. *Cloud e infraestructura* tiene una. | La cobertura no es uniforme y no se ve desde la raíz. |
| Subcarpetas extra | `perfiles/` solo existe en 3 dominios. `preguntas-rectoras.md` está en la raíz de algunos dominios y no en otros. | Quien busca no sabe qué esperar en cada dominio. |
| Referencias cruzadas | Enlaces relativos escritos a mano, con hasta cinco niveles de `../`. | Se rompen al mover un archivo y no se validan de forma sistemática. |
| Dependencias | `_interno/catalogo.json` registra ruta, criterios, dependencias y fuentes de cada arquitectura. | Es la fuente natural para generar las referencias cruzadas. No está conectada con las fichas. |
| Entrada | La raíz lista 15 dominios y 4 accesos rápidos. No hay búsqueda por necesidad ni por capacidad OSA. | El usuario debe conocer el dominio antes de encontrar algo. |

## Principios

1. **Tres preguntas en la entrada.** Toda página de inicio responde: ¿qué necesito?, ¿dónde está?, ¿cómo lo verifico?
2. **Una forma para todos los dominios.** Cada dominio tiene las mismas secciones, en el mismo orden, aunque alguna esté vacía y diga que lo está.
3. **Una ficha, un identificador.** Cada arquitectura, patrón, control, ingeniería e ítem OSA tiene un ID estable. Los enlaces se escriben con el ID y la ruta se resuelve desde el índice.
4. **Las relaciones son datos, no prosa.** Las dependencias salen de `catalogo.json` y se muestran en un bloque fijo al pie de cada ficha.
5. **Pocas capas.** No más de tres niveles desde la raíz hasta una ficha.

## Propuesta de árbol

```text
ATLAS/
├── README.md                    Inicio: “¿Qué necesitás?” y buscador
├── buscar.md                    Índice alfabético y por capacidad OSA
├── recorridos/                  Guías por trabajo a realizar (p. ej. DevSecOps)
├── dominios/
│   ├── identidad-y-autenticacion/
│   │   ├── README.md            Portada del dominio con los mismos accesos en todos
│   │   ├── arquitecturas/
│   │   │   └── <arquitectura>/
│   │   │       ├── README.md    Ficha: propósito, alcance, criterios, relaciones
│   │   │       ├── vistas/
│   │   │       ├── decisiones/
│   │   │       ├── perfiles/
│   │   │       ├── ejemplos/
│   │   │       └── verificacion/
│   │   ├── patrones/
│   │   ├── controles/
│   │   ├── ingenierias/
│   │   ├── fundamentos/
│   │   └── referencias/
│   └── … (14 dominios más, misma forma)
├── osa/                         Fuente OSA importada (solo lectura para ATLAS)
├── _interno/                    Administración: catálogo, registros, scripts
└── .github/                     Validaciones automáticas
```

Cambios respecto de hoy:

- Los 15 dominios pasan a `dominios/`. La raíz queda con la entrada y dos índices.
- `preguntas-rectoras.md` deja de estar en la raíz del dominio y se mueve a `fundamentos/`.
- `perfiles/`, `ejemplos/`, `decisiones/` y `verificacion/` solo aparecen dentro de una arquitectura, nunca en el nivel del dominio.
- `inteligencia-artificial` y `cloud-e-infraestructura` quedan con sus carpetas vacías y una nota de estado, para que la cobertura se vea.

## Niveles de navegación

| Nivel | Página | Responde |
|---|---|---|
| 0 · Inicio | `README.md` | ¿Qué necesito hacer? Tabla de intenciones con un destino por fila. |
| 1 · Búsqueda | `buscar.md` | ¿Dónde está un término, un ID OSA o un control concreto? |
| 1 · Recorrido | `recorridos/*.md` | Qué leer, en qué orden, para un trabajo completo. |
| 2 · Dominio | `dominios/<dominio>/README.md` | Qué hay en el dominio y cuál es su cobertura. |
| 3 · Ficha | `…/<arquitectura>/README.md` | Qué diseñar, por qué, y cómo verificarlo. |
| 4 · Detalle | vistas, decisiones, perfiles, ejemplos | Profundidad para quien ya eligió. |

Cada dominio muestra siempre el mismo bloque de accesos:

| Necesidad | Acceso |
|---|---|
| Diseñar o revisar | Arquitecturas |
| Elegir una solución recurrente | Patrones |
| Implementar o integrar | Ingenierías |
| Verificar y aportar evidencia | Controles |
| Entender el alcance | Fundamentos |
| Consultar fuentes | Referencias |

## Referencias cruzadas

Cada ficha de arquitectura termina con un bloque **Relaciones** con cinco líneas fijas:

| Relación | Origen de los datos |
|---|---|
| Depende de | `depende_de` en `catalogo.json` |
| Se implementa con | Ingenierías del mismo dominio o de otro dominio |
| Usa patrones | Patrones que la ficha referencia |
| Se verifica con | Controles y criterios de aceptación (`criterios`) |
| Fuentes y referencia OSA | `fuentes` en `catalogo.json` y capacidades OSA |

Reglas:

- Los enlaces se escriben desde la raíz del repositorio o con una ruta relativa de una sola carpeta cuando sea posible.
- Un vínculo debe poder validarse por script. Si el destino no existe, el control de calidad falla.
- Un control o patrón compartido por varias arquitecturas vive en un solo lugar. Las demás fichas lo citan.
- La relación inversa (“qué arquitecturas usan este patrón”) se genera en el índice, no se escribe a mano.

## Índice de búsqueda (`buscar.md`)

Contiene tres listas generadas a partir de los metadatos:

1. **Alfabética**: arquitecturas, patrones, controles e ingenierías por nombre en español.
2. **Por capacidad OSA**: CA-01 a CA-13, con subcapacidades L2 y arquitecturas ATLAS asociadas.
3. **Por identificador**: `ARQ-…`, `SP-…`, `CTL-…`, `ING-…`, con la ruta actual.

El portal local (`osa/portal/index.html`) ya tiene buscador sobre los patrones OSA. La propuesta es extenderlo a todo ATLAS con los mismos datos.

## Plan de implementación propuesto

Cada etapa se aprueba y se valida antes de la siguiente.

1. **Aprobar esta propuesta** y la guía de redacción (`estilo-de-redaccion.md`).
2. **Normalizar la plantilla de dominio y de ficha** sin mover archivos. Se agregan secciones faltantes y se marcan vacíos.
3. **Generar el índice de referencias cruzadas** desde `catalogo.json` y las fichas. Se agrega validación de enlaces al flujo de CI.
4. **Mover los dominios a `dominios/`** con un script que actualice los enlaces y deje una tabla de equivalencias de rutas viejas y nuevas.
5. **Crear `buscar.md`** y extender el portal local.

## Decisiones que necesito

- ¿Aprobás mover los dominios a `dominios/` (paso 4)? Es el cambio con más impacto: rompe cualquier enlace externo a rutas actuales.
- ¿Querés que `inteligencia-artificial` y `cloud-e-infraestructura` queden visibles como “en construcción” o que se oculten hasta tener contenido?
- ¿`catalogo.json` es la fuente de verdad de las relaciones, o se prefiere que cada ficha declare sus relaciones en su propio encabezado?
