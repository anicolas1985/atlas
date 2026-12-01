# ADR-001: Organizar ATLAS por tema dentro de cada dominio

**Estado:** Propuesta
**Fecha:** 2026-12-01
**Decidores:** Responsable de ATLAS y SAE (pendiente de designar)
**Documentos relacionados:** [Estructura y navegación](estructura-y-navegacion.md) · [Guía de redacción](estilo-de-redaccion.md) · PR #5

## Contexto

ATLAS organiza hoy el contenido por tipo dentro de cada dominio: `arquitecturas/`, `patrones/`, `controles/`, `ingenierias/`, `fundamentos/` y `referencias/`. Para leer un tema completo hay que saltar entre seis carpetas.

Se verificó lo siguiente:

- 15 dominios, 40 arquitecturas, 12 patrones específicos, 12 controles específicos, 15 guías de ingeniería y 15 documentos de amenazas y pruebas.
- Los patrones, controles e ingenierías no están asignados a ningún tema concreto. Son del dominio.
- Ningún tema tiene enlaces explícitos a otros temas (`relacionados`).
- Las preguntas rectoras están en lugares distintos según el dominio.
- Los dominios y los temas no tienen orden de lectura. Se listan alfabéticamente.
- El contenido OSA está en una carpeta cuyo nombre expone la fuente. Se pidió un nombre más discreto.

Fuerzas en juego:

- La búsqueda debe ser ágil, desde la raíz y sin conocer la estructura interna.
- Un tema debe ser autocontenido para quien lo consulta.
- Lo compartido no debe duplicarse ni desalinearse entre versiones.
- El orden de lectura tiene que ser explícito y estable.
- Cualquier cambio de ruta rompe enlaces existentes y la validación automática.

## Decisión

Se propone organizar cada dominio **por tema**, con una carpeta por arquitectura que contenga sus propios espacios, y numerar los niveles para fijar el orden de lectura:

- `00-fundamentos/` reúne contexto previo y preguntas rectoras.
- Cada tema `NN-<nombre>/` contiene `README.md` (arquitectura), `ingenieria/`, `patrones/`, `controles/`, `referencias/` y `relacionados.md`.
- `compartidos/` aloja los ítems que aplican a varios temas, una sola vez.
- Los dominios se agrupan en `dominios/` con numeración de recorrido.
- Los identificadores estables (`ARQ-`, `PAT-`, `CTL-`, `ING-`, `FND-`, `REF-`, `PRE-`) se asignan por dominio. Los prefijos numéricos solo ordenan.

## Opciones consideradas

### Opción A: Mantener la organización por tipo

| Dimensión | Evaluación |
|---|---|
| Complejidad | Baja: no requiere cambios de ruta |
| Costo | Bajo a corto plazo |
| Escalabilidad | Baja: el costo de búsqueda crece con cada tipo y cada dominio |
| Familiaridad del equipo | Alta |

**Pros:** no rompe enlaces, no exige reasignar contenido.
**Cons:** no resuelve la búsqueda ágil, deja los relacionados sin lugar natural, mantiene los ítems compartidos sin dueño.

### Opción B: Organizar por tema dentro de cada dominio (propuesta)

| Dimensión | Evaluación |
|---|---|
| Complejidad | Media: reasignación de contenido y validación de enlaces |
| Costo | Medio: lectura del contenido existente y escritura de los temas sin contenido |
| Escalabilidad | Alta: agregar un tema no afecta a los demás |
| Familiaridad del equipo | Media: cambia cómo se navega |

**Pros:** un tema se lee completo en una carpeta, el orden es explícito, lo compartido vive en un solo lugar, los relacionados tienen destino.
**Cons:** rompe rutas actuales, obliga a decidir la asignación de cada patrón y control, deja espacios vacíos hasta completar contenido.

### Opción C: Organización global por tipo, con dominio como atributo

Carpetas `arquitecturas/`, `patrones/`, `controles/` e `ingenierias/` en la raíz, y el dominio como metadato.

| Dimensión | Evaluación |
|---|---|
| Complejidad | Media |
| Costo | Medio |
| Escalabilidad | Media: las carpetas raíz crecen sin límite |
| Familiaridad del equipo | Baja: rompe la lectura por dominio que ya existe |

**Pros:** búsqueda por tipo directa, coincide con OSA.
**Cons:** pierde la lectura por dominio y por recorrido, que es lo que se pidió.

## Análisis de compensaciones

- **Opción B frente a A:** se paga una migración única a cambio de navegación estable. La migración es reversible mediante una tabla de equivalencias de rutas.
- **Opción B frente a C:** la lectura por tema y por dominio prevalece sobre la búsqueda por tipo. La búsqueda por tipo se resuelve con `buscar.md`, sin cambiar la estructura.
- **Riesgo principal de B:** asignar mal un patrón o control a un tema. Se mitiga con revisión por tema antes de mover archivos.
- **Supuesto que cambiaría la decisión:** si el uso real muestra que la mayoría de las consultas son por tipo y no por tema, conviene C.

## Consecuencias

- **Se vuelve más fácil:** leer un tema completo, enlazar temas relacionados, ordenar el recorrido, agregar temas nuevos.
- **Se vuelve más difícil:** mantener rutas estables, agregar un tipo de contenido nuevo que no encaje en los espacios del tema.
- **Hay que revisar:** la asignación de cada patrón, control e ingeniería a un tema, y el alcance de `compartidos/`.

## Acciones

1. [ ] Designar los decidores.
2. [ ] Resolver los stubs de dominios y `_interno` (10 en dominios, 11 en `_interno`) antes de mover archivos.
3. [ ] Reasignar patrones, controles e ingenierías a temas, empezando por identidad y autenticación.
4. [ ] Definir el nombre discreto de la carpeta OSA y actualizar importador, validador y workflows.
5. [ ] Generar `relacionados.md` desde `catalogo.json`, con `depende_de` y `fuentes` completados.
6. [ ] Mover los dominios a `dominios/` con tabla de equivalencias de rutas.
7. [ ] Validar enlaces en CI antes de cerrar el ADR.
