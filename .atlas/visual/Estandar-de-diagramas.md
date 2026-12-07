# Estándar de páginas de patrón y de diagramas

> **Propuesta de estándar, pendiente de aprobación del dueño de ATLAS.** Resume lo acordado y aprendido al construir el patrón API REST. No es normativo: ver `.atlas/Master-Specification.md` para las reglas del repositorio.

## 1. Principios

1. **Diagrama como código, visible en GitHub.** Mermaid nativo; nada de imágenes como fuente (las imágenes, si existen, son derivadas).
2. **Nombres legibles, no códigos.** Los códigos de control (AC-3, SI-10) van como apoyo, nunca como único texto de un nodo.
3. **Enlaces a la documentación interna del repositorio**, no a sitios externos. Todo enlace de un diagrama tiene su equivalente en una tabla con enlace relativo, porque `click` puede estar bloqueado según el visor.
4. **Fuente única de datos (JSON) y generación.** Diagramas, tablas y colecciones salen de archivos JSON; `--check` detecta si el README quedó desalineado. Nadie edita a mano un bloque generado.
5. **Una idea por diagrama.** Si un diagrama necesita más de unos 12–15 nodos o 6 flechas rotuladas, se parte en vistas.
6. **Legible en tema claro y oscuro.** Colores fijados de forma explícita (texto oscuro sobre fondos claros, líneas de tono medio).
7. **Honestidad de estado.** Todo es propuesta hasta que haya evidencia: nada "probado", "cumple" ni "equivale" sin soporte. Valores sin fundamento se rotulan como hipótesis o criterio a resolver.
8. **Cuenta una historia.** La página arranca con el problema y la idea, no con una arquitectura llena de códigos.

## 2. Anatomía de la página de un patrón (orden de lectura)

| # | Sección | Contenido | Fuente |
|---|---|---|---|
| 0 | Ficha | Estado, autoridad, versión, última revisión, dueño, revisores, alcance | manual (`atlas-id.json` + README) |
| 1 | El problema y la idea | Situación concreta, qué sale mal, principio de diseño | `diagrama.json` → `historia` |
| 2 | Recorrido por etapas | Diagrama de columnas (etapa → controles), paso a paso (pregunta y "si falla"), amenazas y fundamentos | `diagrama.json` |
| 3 | Arquitectura en vistas | Una vista por idea (petición, identidad, telemetría…) con zonas de confianza y qué viaja en cada flujo | `arquitectura.json` |
| 4 | Secuencia de extremo a extremo | Diagrama de secuencia con alternativas de rechazo | manual (Mermaid) |
| 5 | Modelo de amenazas | STRIDE por flujo: amenaza, mitigación, parámetro, caso de prueba | `arquitectura.json` → `stride` |
| 6 | Parametría fundamentada | Valor, rango recomendado, marco y cláusula, carácter, estado de revisión | `parametros.json` |
| 7 | Riesgos de la parametría | Qué se rompe si el valor es demasiado laxo y si es demasiado estricto | `parametros.json` |
| 8 | Ingeniería | Componentes, artefactos y pruebas que los verifican | `parametros.json` |
| 9 | Trazabilidad | Amenaza → mitigación → parámetro → caso, dentro de la tabla STRIDE (sección 5); no hay tabla aparte | derivada de `arquitectura.json` |
| 10 | Pruebas | Casos, política como código, laboratorio, Postman | `casos.json` |
| 11 | Operación y fallos | Qué pasa si falla una dependencia; telemetría | manual |
| 12 | Riesgo residual y límites | Qué no cubre el patrón y supuestos | manual |
| 13 | Aplicabilidad y adopción | Cuándo usarlo, cuándo no, cómo adoptarlo | manual |
| 14 | Referencias | Marcos y cláusulas, con estado de revisión | manual |

Un patrón puede omitir secciones solo si lo declara y explica en la ficha. Las secciones 2, 3, 6, 7 y 10 son las que distinguen un patrón de ingeniería de una descripción.

## 3. Catálogo de tipos de diagrama

| Tipo | Pregunta que responde | Mermaid | Dato | Marcador | Obligatorio |
|---|---|---|---|---|---|
| Recorrido por etapas | ¿Qué pasos y qué controles hay? | `flowchart LR` (columnas) | `diagrama.json` | `atlas:diagrama` | Sí |
| Arquitectura (vistas) | ¿Quién habla con quién y qué zona de confianza cruza? | `flowchart LR` por vista | `arquitectura.json` | `atlas:arquitectura` | Sí |
| Qué viaja (payload) | ¿Qué datos cruzan cada flujo y cuán sensibles son? | tabla | `arquitectura.json` | dentro de cada vista | Sí |
| Secuencia | ¿En qué orden ocurre y dónde se rechaza? | `sequenceDiagram` | manual | — | Recomendado |
| Amenazas (STRIDE) | ¿Qué puede fallar en cada flujo? | tabla | `arquitectura.json` | `atlas:stride` | Sí |
| Parametría fundamentada | ¿Qué valor, con qué base y con qué carácter? | tabla | `parametros.json` | `atlas:parametros` | Sí |
| Riesgos de la parametría | ¿Qué ocurre si el valor es laxo o estricto? | tabla | `parametros.json` | `atlas:riesgos` | Sí |
| Ingeniería | ¿Qué artefactos implementan y qué prueba los verifica? | tabla | `parametros.json` | `atlas:ingenieria` | Sí |
| Trazabilidad | ¿Cada amenaza llega a una prueba? | columnas de la tabla STRIDE (se valida al generar) | `arquitectura.json` | `atlas:stride` | Sí |
| Validación | ¿Cómo se prueba y con qué evidencia? | tabla + scripts | `casos.json` | `atlas:casos` | Sí |
| Operación | ¿Qué pasa ante fallos y cómo se escala? | `flowchart` | manual | — | Recomendado |

## 4. Reglas de maquetación Mermaid (aprendidas)

- Etapas en columnas: se conectan los **subgrafos** entre sí, no sus nodos internos; los controles se apilan con enlaces invisibles `~~~` y un nodo separador invisible deja aire bajo el título.
- No dibujar flechas de retorno del ciclo de mejora: rompen el orden de lectura. Se explican en la leyenda.
- Arquitectura: un diagrama por vista; zonas de confianza con color y forma por tipo de componente; flechas numeradas; 🔒 en flujos con datos confidenciales.
- Tema fijo (`theme: base` con variables) para que no dependa del modo claro/oscuro; colores de línea de tono medio.
- Probar siempre el render local (`mmdc`) en fondo claro y oscuro antes de publicar.

## 5. Parametría y marcos de referencia

- Cada parámetro tiene: valor del laboratorio, **regla o rango recomendado**, fundamento (marco y cláusula), carácter (`advisory`, `descriptive`, `formally_binding`), revisión (`identificada`, `revisada`, `hipotesis`) y caso de prueba.
- `revisada` exige edición y cláusula contrastadas con el texto fuente: que la cláusula exista, tenga ese título y trate el tema. No dice que el valor numérico salga de ella; el valor sigue siendo criterio o hipótesis. Mientras no, el parámetro es "identificada, sin contrastar". Contrastadas hasta ahora (2026-12-03): OWASP API Security 2023 contra su texto fuente en GitHub, y NIST SP 800-53 Rev.5 contra el catálogo OSCAL 5.2.0 de NIST.
- **Distinguir la fuerza de la fuente:** una cláusula con MUST en un RFC o un requisito legal no es lo mismo que una recomendación; la columna Carácter lo dice. Solo un instrumento formal aplicable vuelve obligatorio un valor.
- Sin fundamento: "criterio a resolver" o "hipótesis de laboratorio"; nunca se presenta como norma.
- Riesgos en ambos sentidos: toda fila de parametría dice qué se abre si queda laxo y qué se rompe si queda estricto. Es razonamiento de ingeniería, no cita normativa.
- Los mapeos entre marcos son orientativos: no implican equivalencia ni cumplimiento.

## 6. Pruebas

- Fuente única: `casos.json`. De ahí salen la tabla de `Validacion.md` y la colección de Postman.
- Política como código (`pruebas/test_politica_config.py`): verifica la configuración contra el rango recomendado, sin infraestructura. Debe fallar al relajar un valor (comprobarlo).
- Laboratorio (`pruebas/lab/`): casos contra un endpoint autorizado, por variables de entorno; sin variables, se omiten.
- Postman: colección generada y entorno de ejemplo con variables vacías; los tokens reales nunca se guardan en el repositorio.
- Los casos manuales (dependen de la infraestructura) se documentan como pasos, no se simulan.
- Patrones de proceso (gobernanza, SOC, cumplimiento): sin endpoint HTTP; `lab` queda en falso, todos los casos son manuales (guía paso a paso) y no se genera colección de Postman. La política como código sigue aplicando sobre `config.yaml`.
- `casos.json` con peticiones genera `pruebas/lab/test_casos.py` y Postman; sin peticiones solo se genera `Validacion.md` y `pruebas/test_politica.py`.
- Estado de ejecución siempre explícito: "escrito, no ejecutado" hasta que exista evidencia.

## 7. Verificación antes de publicar

1. `python3 .atlas/visual/build_diagramas.py --check` y `build_pruebas.py --check`.
2. `python3 -m unittest discover -s .atlas/visual` y las pruebas del patrón.
3. `python3 .atlas/feature-02/f02.py audit`: sin errores estructurales (el contrato `contrato.json` exige `flows`, `tests` y `configuration`).
4. El CI de F02 en verde (si falla, no se sigue publicando encima).
5. Render local de los diagramas en claro y oscuro.

## 8. Decisiones abiertas

- **Decidido:** los marcos obligatorios son OWASP y NIST. Las demás referencias (RFC, ISO, EU AI Act, CIS, SPIFFE) se mantienen como apoyo "por tema", sin cláusula contrastada, y no definen columnas obligatorias.
- Contrastar las cláusulas con el texto fuente (hoy son "identificadas").
- Si se publica un sitio (Pages o MkDocs) para mejorar navegación y clics.
- Si las pruebas estáticas pasan a ejecutarse en el CI.
- Si se emite OSCAL (la especificación lo menciona; no está construido).

## Borrador estructural (estado de los patrones sin análisis experto)

Los patrones que aún no pasaron por análisis experto se convirtieron automáticamente al formato del estándar usando **solo** lo que ya traía su `contrato.json` (flujos, parámetros, casos) y su `README.md`/`Baseline.md`/`Validacion.md`. Se reconocen por `"borrador": true` en `parametros.json` y por el aviso al inicio del README.

- **Derivado:** zonas y flechas (heurística por nombre; revisar), payload por flujo, parámetros con su valor propuesto, casos manuales, regla de política que replica el valor propuesto.
- **Pendiente de análisis:** relato del problema, modelo STRIDE, valor recomendado, riesgo laxo/estricto, marcos (OWASP, NIST) y caso por parámetro. No se inventa nada de esto.
- Los tests de rango/riesgo y de caso por parámetro se omiten (`skip`) mientras exista el flag; al completar el análisis se elimina `borrador` y pasan a ser obligatorios.
- Todos los patrones tienen ya análisis experto propio (sin borradores pendientes); `Dynamic Secrets` se reconstruyó a partir de su README previo.

## Rama de los enlaces

Los enlaces `click` de los diagramas apuntan a `blob/main/` (constante `BASE` en `build_diagramas.py`). Si cambia la rama de publicación, se actualiza ahí y se regenera con el generador.

## Pendiente de diseño

Los diagramas de arquitectura de 81 patrones comparten el mismo esqueleto (4 nodos, 4 zonas, 4 flujos). Está propuesto darle a cada patrón sus componentes, zonas y vistas propias, como en `Seguridad de APIs/API REST`.

## Criterio de calidad del propietario: arquitectura real, como Open Security Architecture

Indicación del propietario (2026-12-07): las páginas con tira de etapas y esqueleto genérico (por ejemplo `04. Identidades y Accesos/Zero Trust`) **no** son lo que busca. Busca páginas parecidas a las de Open Security Architecture, con diagramas reales de la arquitectura del patrón:

- **Flujos reales y detallados** (por ejemplo OAuth/OIDC con PKCE, validación de token con JWKS, consulta al punto de decisión) y no etapas abstractas.
- **Varias capas y zonas con nombre propio** (zona no confiable, identidad, plano de control, señales, recursos, observabilidad), con los componentes concretos del patrón.
- **Una vista por idea** (identidad, decisión, acceso, registro), con el payload de cada flecha.
- Referencia interna ya existente: `07. Product Security y DevSecOps/Seguridad de APIs/Patrones/API REST` (9 nodos, 3 vistas). Prototipo de Zero Trust con 12 nodos, 6 zonas, 13 flujos y 4 vistas aprobado para evaluación, pendiente de aplicar.
- Una tira de etapas puede quedar como apoyo (lista de controles), nunca como diagrama principal.

Alcance pendiente: 81 de los 94 patrones usan hoy el esqueleto genérico y hay que rehacerlos según este criterio.
