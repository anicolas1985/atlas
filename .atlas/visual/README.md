# ATLAS Visual Experience

Identidad visual nativa de GitHub, transversal a F01 y F02. Los SVG son declarativos, locales, sin JavaScript ni dependencias externas. El README usa tarjetas enlazadas y una alternativa textual. Los IDs DOM-01 a DOM-13 son independientes de las rutas.

## Mantenimiento
- Conservar los nombres domain-01.svg a domain-13.svg como referencias visuales estables.
- Si cambia una carpeta, ejecutar el mantenimiento del Feature 02 y revisar manualmente los enlaces de las tarjetas Markdown anidadas; el reparador actual no garantiza cubrir esa sintaxis.
- Si cambia el nombre visible de un dominio, actualizar su atlas-id.json y la tarjeta correspondiente.
- No inventar métricas de cobertura. La portada diferencia inventario de validación técnica.
- Verificar legibilidad y navegación en GitHub en modo claro y oscuro después de cambios.

El diseño no requiere GitHub Pages ni publicación externa. La generación automática de tarjetas desde metadatos queda pendiente de integración con F02.

## Diagramas de patrones como código
Los patrones con un `diagrama.json` junto a su README generan su diagrama Mermaid con `python3 .atlas/visual/build_diagramas.py`. El diagrama vive entre los marcadores `<!-- atlas:diagrama -->` y `<!-- /atlas:diagrama -->` del README; no se edita a mano.

- Cada etapa es un nodo con flechas hacia sus controles. Los nombres son legibles y cada clic abre documentación del repositorio (los `enlace` son rutas relativas a la carpeta del patrón).
- `python3 .atlas/visual/build_diagramas.py --check` falla si algún README está desactualizado respecto de su `diagrama.json`.
- Los enlaces usan la rama indicada en `BASE` dentro del script; actualizarla si cambia la rama de publicación.
- Mermaid decide la disposición: con muchas etapas el diagrama se extiende en diagonal. Mantener cada patrón en torno a cinco etapas y cuatro controles por etapa.

### Parametría fundamentada e ingeniería
Si el patrón tiene un `parametros.json`, el generador completa dos bloques del README: la tabla de parametría fundamentada (`<!-- atlas:parametros -->`) y el diagrama componente → artefacto → prueba (`<!-- atlas:ingenieria -->`). Reglas: un parámetro sin fundamento figura como "criterio a resolver"; "identificada" significa fuente citada pero no contrastada con la cláusula; solo es obligatorio si cita un instrumento formal aplicable; un mapeo entre marcos no implica equivalencia. Ejemplo: patrón API REST.

## Vista por etapas: una columna por etapa

El bloque `atlas:diagrama` genera, en este orden: relato opcional (`historia`), un diagrama con **una columna por etapa y sus controles adentro** (cada control enlaza a su documento), un segundo diagrama con los grupos (amenazas, fundamentos…) lado a lado, el paso a paso opcional (`pregunta`, `si_falla` por etapa) y, plegada, la misma información como tabla con enlaces relativos.

Reglas de maquetación que descubrimos con Mermaid (dagre):
- Se conectan las **etapas** (`S1 --> S2`), no los nodos internos: así la dirección vertical dentro de cada columna se respeta.
- Los controles de una columna se apilan con enlaces invisibles `~~~`; un nodo separador invisible deja aire bajo el título.
- No se dibuja flecha de retorno del ciclo de mejora: rompe el orden de lectura (la etapa 5 pasaba a la izquierda). Se dice en la leyenda.
- Los `click` pueden estar bloqueados según el visor (reportes de la comunidad de GitHub, sin confirmar por GitHub): por eso existe la tabla con enlaces relativos.

## Arquitectura en vistas (`arquitectura.json`)

Un diagrama con todos los flujos (11 flechas rotuladas, zonas cruzadas) es bonito pero difícil de entender. El generador produce **una vista por idea** a partir de `arquitectura.json`: cada flujo declara su `vista` y cada vista dibuja solo esos flujos y los nodos que tocan. Las vistas de API REST son: el camino de la petición, la identidad y la telemetría. Cada una lleva una frase que dice qué leer.

Convenciones: zonas de confianza con color (rojo no confiable, naranja borde, azul identidad, verde aplicación, gris observabilidad), forma por tipo de componente (actor, datos, decisión, documento), trazo continuo para la petición, punteado azul para identidad y punteado naranja para telemetría. Marcadores: `<!-- atlas:arquitectura -->`.
