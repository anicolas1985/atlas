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

## Vista por etapas: una fila y tabla de enlaces

El bloque `atlas:diagrama` ya no dibuja los controles como nodos. Se genera:

1. un diagrama `flowchart LR` de una sola fila, con solo las etapas y la cantidad de controles de cada una (cabe en pantalla y se lee sin hacer zoom);
2. una leyenda;
3. una tabla *Etapa → Control → Dónde se define o se prueba*, con enlaces **relativos** al README;
4. un bloque por grupo (amenazas, fundamentos, patrones relacionados) con enlaces relativos.

Motivo: GitHub renderiza Mermaid en un iframe aislado y los enlaces `click` pueden estar bloqueados (reportes de la comunidad; sin confirmar por GitHub). Los enlaces de la tabla funcionan en cualquier vista y en cualquier rama, así que ya no dependen de la rama fija `BASE`. `BASE` queda solo para los clics del diagrama de ingeniería.
