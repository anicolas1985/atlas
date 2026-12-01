# ATLAS Visual Experience

Identidad visual nativa de GitHub, transversal a F01 y F02. Los SVG son declarativos, locales, sin JavaScript ni dependencias externas. El README usa tarjetas enlazadas y una alternativa textual. Los IDs DOM-01 a DOM-13 son independientes de las rutas.

## Mantenimiento
- Conservar los nombres domain-01.svg a domain-13.svg como referencias visuales estables.
- Si cambia una carpeta, ejecutar el mantenimiento del Feature 02 y revisar manualmente los enlaces de las tarjetas Markdown anidadas; el reparador actual no garantiza cubrir esa sintaxis.
- Si cambia el nombre visible de un dominio, actualizar su atlas-id.json y la tarjeta correspondiente.
- No inventar métricas de cobertura. La portada diferencia inventario de validación técnica.
- Verificar legibilidad y navegación en GitHub en modo claro y oscuro después de cambios.

El diseño no requiere GitHub Pages ni publicación externa. La generación automática de tarjetas desde metadatos queda pendiente de integración con F02.
