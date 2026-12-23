# Contraste del NIST AI RMF 1.0 con airc.nist.gov (FEAT-002)

Propuesto, sintético, no ejecutado. Lectura hecha el 2026-12-23 con `curl`/`web_fetch` sobre https://airc.nist.gov/airmf-resources/airmf/5-sec-core/ (HTTP 200, 33 980 caracteres de texto extraído). La fuente `NIST-AI-RMF` (prefijo `https://airc.nist.gov/`) quedó registrada en `sources.json` en FEAT-001 (enabled false). Las anclas usadas (`#ssec:govern`, `#ssec:map`, `#ssec:measure`, `#ssec:manage`) existen como `id` de las secciones 5.1 a 5.4 de esa página. El Playbook (`/airmf-resources/playbook/`) se carga por JavaScript y su texto extraído no contiene las subcategorías, por eso no se enlaza.

Criterio: la cláusula se marca «contrastada» solo si se leyó el texto de la subcategoría en la URL enlazada y la paráfrasis corresponde. Cuando la paráfrasis anterior no era fiel, se corrigió antes de marcarla.

| Patrón | Parámetro | Cita | URL leída | Fecha | Resultado | Motivo |
|---|---|---|---|---|---|---|
| Gobernanza | Registro obligatorio | NIST AI RMF 1.0 · Govern 1.6 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Registro obligatorio | NIST AI RMF 1.0 · Govern 2.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Registro obligatorio | NIST AI RMF 1.0 · Map 1.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (la anterior omitía usos beneficiosos, leyes, normas y entornos de despliegue). Cobertura parcial declarada: no pide un registro obligatorio ni dueño o caso de uso por sistema |
| Gobernanza | Nivel de riesgo y evaluación de impacto | NIST AI RMF 1.0 · Govern 1.3 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Nivel de riesgo y evaluación de impacto | NIST AI RMF 1.0 · Map 5.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (el Core dice «identificados y documentados» y lista las fuentes: uso previsto, usos pasados, informes públicos de incidentes, retroalimentación externa) |
| Gobernanza | Nivel de riesgo y evaluación de impacto | Reglamento (UE) 2024/1689 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: Reglamento (UE) 2024/1689, eur-lex.europa.eu no devuelve contenido |
| Gobernanza | Nivel de riesgo y evaluación de impacto | ISO/IEC 42001:2023 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: ISO/IEC 42001 es una norma de pago |
| Gobernanza | Procedencia de los datos | NIST AI RMF 1.0 · Map 2.3 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis completada con TEVV, diseño experimental, confiabilidad del sistema y validación de constructo; cobertura parcial declarada: solo la parte de datos importa al patrón |
| Gobernanza | Procedencia de los datos | NIST AI RMF 1.0 · Map 4.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (el Core pide enfoques que se siguen y documentan, con datos o software de terceros y riesgos de propiedad intelectual) |
| Gobernanza | Procedencia de los datos | Reglamento (UE) 2024/1689 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: Reglamento (UE) 2024/1689, eur-lex.europa.eu no devuelve contenido |
| Gobernanza | Pruebas de sesgo | NIST AI RMF 1.0 · Measure 2.11 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Puerta de aprobación | NIST AI RMF 1.0 · Manage 1.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:manage | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Puerta de aprobación | NIST AI RMF 1.0 · Govern 2.3 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Umbral de deriva | NIST AI RMF 1.0 · Measure 2.4 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Umbral de deriva | NIST AI RMF 1.0 · Measure 3.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis completada con los factores (desempeño previsto y real) |
| Gobernanza | Supervisión humana | NIST AI RMF 1.0 · Map 3.5 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Supervisión humana | NIST AI RMF 1.0 · Manage 2.4 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:manage | 2026-12-23 | contrastada | paráfrasis corregida (los mecanismos se aplican y las responsabilidades se asignan y comprenden) |
| Gobernanza | Supervisión humana | Reglamento (UE) 2024/1689 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: Reglamento (UE) 2024/1689, eur-lex.europa.eu no devuelve contenido |
| Gobernanza | Pruebas de robustez | NIST AI RMF 1.0 · Measure 2.5 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Gobernanza | Pruebas de robustez | NIST AI RMF 1.0 · Measure 2.6 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis y cobertura corregidas (es seguridad operacional, safety; el Core sí menciona robustez en las métricas) |
| Gobernanza | Base de uso y minimización de datos personales | NIST AI RMF 1.0 · Measure 2.10 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:measure | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Declaración obligatoria | NIST AI RMF 1.0 · Govern 1.6 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Declaración obligatoria | NIST AI RMF 1.0 · Map 1.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (la anterior omitía usos beneficiosos, leyes, normas y entornos de despliegue). Cobertura parcial declarada: no pide declarar cada uso ni un dueño |
| Evaluación y autorización | Campos mínimos de la solicitud | NIST AI RMF 1.0 · Map 2.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Campos mínimos de la solicitud | NIST AI RMF 1.0 · Map 1.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (la anterior omitía usos beneficiosos, leyes, normas y entornos de despliegue). Cobertura parcial declarada: no define campos mínimos de solicitud; la cláusula respalda solo el contexto de uso, no la lista de campos |
| Evaluación y autorización | Puerta por clase de datos | NIST AI RMF 1.0 · Govern 1.3 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Usos prohibidos bloqueados | Reglamento (UE) 2024/1689 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: Reglamento (UE) 2024/1689, eur-lex.europa.eu no devuelve contenido |
| Evaluación y autorización | Usos prohibidos bloqueados | NIST AI RMF 1.0 · Govern 1.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Revisión del proveedor | NIST AI RMF 1.0 · Govern 6.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Revisión del proveedor | NIST AI RMF 1.0 · Map 4.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (el Core pide enfoques que se siguen y documentan, con datos o software de terceros y riesgos de propiedad intelectual) |
| Evaluación y autorización | Sin entrenamiento con datos de la empresa | NIST AI RMF 1.0 · Map 4.1 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:map | 2026-12-23 | contrastada | paráfrasis corregida (el Core pide enfoques que se siguen y documentan, con datos o software de terceros y riesgos de propiedad intelectual) |
| Evaluación y autorización | Autoridad competente | NIST AI RMF 1.0 · Govern 2.3 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |
| Evaluación y autorización | Autoridad competente | ISO/IEC 42001:2023 | n/d | 2026-12-23 | declarada (sin contrastar) | fuente no legible: ISO/IEC 42001 es una norma de pago |
| Evaluación y autorización | Caducidad de la autorización | NIST AI RMF 1.0 · Govern 1.5 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis corregida (roles y responsabilidades definidos, incluida la frecuencia) |
| Evaluación y autorización | Monitoreo de uso no declarado | NIST AI RMF 1.0 · Govern 1.6 | https://airc.nist.gov/airmf-resources/airmf/5-sec-core/#ssec:govern | 2026-12-23 | contrastada | paráfrasis fiel al texto de la subcategoría |

## Efecto en la medición

`python3 .atlas/visual/medir_profundidad.py --brechas /projects/sandbox/atlas-wt/_fo/brechas-f2.json`

| Patrón | param_sin_contrastar antes | después | Puntaje antes | Puntaje después |
|---|---|---|---|---|
| Gobernanza de IA y IA responsable | 9 | 3 | 18,0 | 6,0 |
| Evaluación y autorización de caso de uso | 9 | 2 | 19,0 | 5,0 |

Los parámetros que siguen sin contrastar tienen al menos una cita al Reglamento (UE) 2024/1689 o a ISO/IEC 42001, que no se pudieron leer; no se marcan contrastadas.

## Límites de los enlaces y correcciones de la segunda revisión

- AI RMF: la página del Core (`5-sec-core`) solo tiene anclas por función (`#ssec:govern|map|measure|manage`), no por subcategoría. Se deja el enlace a la función y la subcategoría se identifica en el texto de la cita.
- Fecha de lectura de las citas de Passkeys y SCIM unificada en 2026-12-23. Las citas de otros patrones con «leído el 2026-12-22» vienen de lecturas anteriores a esta rama y no se tocan.
