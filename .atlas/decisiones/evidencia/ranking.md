# Ranking de brechas de rigor de los 93 patrones restantes

Medido el 2026-12-21 sobre la rama `rigor-resto-ola-0` (base: `api-rest-brechas-evidencia`, 8e500e8). Solo lectura: no se editó contenido de patrones. Herramienta: `python3 .atlas/visual/medir_profundidad.py --brechas RUTA.json` (nueva, con prueba unitaria `test_medir_profundidad.py`). Datos crudos por patrón: [brechas.json](brechas.json).

## Cómo se mide

Cada dimensión es un conteo; 0 es sin brecha. El puntaje es una suma ponderada que ordena, no un juicio de calidad (los pesos son una propuesta ajustable en `PESOS`).

| Dimensión | Qué cuenta | Peso |
|---|---|---|
| Flujos sin STRIDE / filas sin caso | Filas STRIDE sin caso o con caso inexistente, más flujos sin ninguna fila STRIDE (el estándar pide que cada flujo tenga amenazas) | 3 |
| Parámetros sin fundamento | Sin cita y no declarados `hipotesis` | 3 |
| Incoherencias entre archivos | Referencias rotas entre parametros/casos/arquitectura/Validacion; archivos ausentes; `borrador` | 3 |
| Parámetros sin contrastar | Con cita, pero la cláusula no dice «contrastada» (incluye `revisada` sin contraste) | 2 |
| Citas sospechosas | Sin enlace; comillas sin contrastar; cita comodín repetida en ≥3 parámetros sin contrastar; OWASP API Security fuera de Seguridad de APIs | 1,5 |
| Fuentes no registradas | Enlace fuera de los prefijos de `sources.json`, o cita sin enlace | 1 |
| Hipótesis declaradas | Parámetros sin fundamento declarados hipótesis (legítimo; candidatos a buscar cláusula) | 1 |
| Casos manuales | Casos con `modo: manual` | 0,5 |

Límites de la medición: es estática (lee JSON). No contrasta una cita con el texto real (eso es trabajo de cada ola con `web_fetch` y revisión independiente); no sabe qué casos manuales son automatizables honestamente; «cita sospechosa» es una heurística que señala dónde mirar. La referencia (API REST) da 0 en fundamento, contraste, citas y fuentes, y 10,0 de puntaje, todo por 3 hipótesis declaradas y 14 casos manuales.

## Totales (93 patrones)

- Flujos: 640; filas STRIDE: 660. Filas STRIDE sin caso o con caso inexistente: 0. **Flujos sin ninguna fila STRIDE: 247** (es la brecha STRIDE real: los patrones solo analizan una parte de sus flujos).
- Parámetros: 477. Sin fundamento no declarado: 0. Hipótesis declaradas: 84. **Con cita pero sin «contrastada»: 373** (78 %).
- Casos: 458; manuales 438 (95 %); parciales o automatizados 20.
- Citas sospechosas (heurística): 17. Incoherencias entre archivos: 1. Citas fuera de `sources.json`: 15.
- Ningún patrón restante enlaza OSA; solo API REST lo hace (SP-030).

## Ranking por patrón (mayor puntaje = más brechas)

Columnas: FsE = flujos sin STRIDE (más filas sin caso); SF = parámetros sin fundamento no declarado; Hip = hipótesis; SC = sin contrastar; CS = citas sospechosas; Man = casos manuales/total; Inc = incoherencias; FNR = fuentes no registradas; Prox = marcos compartidos con API REST; Dep = dominios con relaciones transversales.

| # | Patrón | Dom. | Pts | FsE | SF | Hip | SC | CS | Man | Inc | FNR | Prox | Dep |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Acceso contextual por recurso | 04 | 36.5 | 8 | 0 | 7 | 1 | 0 | 7/7 | 0 | 0 | 1 | 05,10 |
| 2 | Federación OIDC por emisor y cliente | 04 | 30 | 4 | 0 | 0 | 6 | 2 | 6/6 | 0 | 0 | 1 | — |
| 3 | Servidor MCP con herramientas de lectura acotadas | 10 | 29.5 | 3 | 0 | 6 | 4 | 0 | 7/10 | 0 | 3 | 1 | 04 |
| 4 | Despliegue controlado y retest | 05 | 26 | 4 | 0 | 0 | 5 | 1 | 5/5 | 0 | 0 | 1 | — |
| 5 | Sesión administrativa intermediada por PAM | 04 | 26 | 4 | 0 | 1 | 5 | 0 | 6/6 | 0 | 0 | 1 | — |
| 6 | Identidad de workload con SVID | 04 | 25.5 | 3 | 0 | 6 | 2 | 0 | 7/7 | 1 | 0 | 1 | 07 |
| 7 | Concesión de rol con revocación efectiva | 04 | 24.5 | 4 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 8 | Dynamic Secrets | 04 | 24.5 | 4 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 9 | Gobernanza de IA y IA responsable | 10 | 24.5 | 0 | 0 | 4 | 6 | 0 | 9/9 | 0 | 4 | 0 | — |
| 10 | Plan revisado y aplicación por identidad separada | 09 | 24.5 | 4 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 11 | RAG con separación de instrucciones y datos | 10 | 24.5 | 4 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 12 | ZTNA hacia aplicación privada | 06 | 24.5 | 4 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 13 | NetworkPolicy default-deny y RBAC por namespace | 09 | 23.5 | 2 | 0 | 9 | 2 | 0 | 9/9 | 0 | 0 | 1 | 06 |
| 14 | Acceso móvil condicionado por postura e integridad | 05 | 23 | 3 | 0 | 0 | 5 | 1 | 5/5 | 0 | 0 | 1 | 04 |
| 15 | Passkeys WebAuthn resistentes a phishing | 04 | 23 | 3 | 0 | 0 | 5 | 1 | 5/5 | 0 | 0 | 1 | — |
| 16 | Restauración ordenada por dependencias | 13 | 23 | 2 | 0 | 3 | 5 | 0 | 8/8 | 0 | 0 | 1 | — |
| 17 | Validación en servidor y consultas parametrizadas | 07 | 23 | 3 | 0 | 0 | 5 | 1 | 5/5 | 0 | 0 | 1 | — |
| 18 | Baseline de sistema operativo con verificación de drift | 05 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 19 | Búsqueda reproducible de actividad anómala | 11 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 20 | Cuotas de costo en borde y aplicación | 06 | 22 | 3 | 0 | 0 | 4 | 2 | 4/4 | 0 | 0 | 1 | — |
| 21 | Laboratorio de hardening con rúbrica | 02 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 22 | Priorización por exposición y explotación | 11 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 23 | SBOM y evaluación de dependencia transitiva | 07 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 24 | Tratamiento y aceptación de riesgo residual | 01 | 22 | 4 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 25 | API servicio a servicio | 07 | 21.5 | 0 | 0 | 5 | 5 | 1 | 6/10 | 0 | 2 | 4 | 04 |
| 26 | Acceso a aplicación mediante contenedor administrado | 05 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 27 | Aprovisionamiento y baja SCIM | 04 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 28 | Envelope encryption con clave administrada | 08 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 29 | Resolver administrado y validación DNSSEC | 06 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 30 | Runner aislado e identidad efímera de despliegue | 07 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 31 | Separación de configuración y secretos | 07 | 21.5 | 3 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 32 | Autorización por objeto y tenant | 04 | 20.5 | 2 | 0 | 1 | 4 | 2 | 5/5 | 0 | 0 | 1 | 07,08 |
| 33 | Contención con aprobación e idempotencia | 11 | 20.5 | 3 | 0 | 0 | 4 | 1 | 4/4 | 0 | 0 | 1 | — |
| 34 | Evaluación basada en resultados observables | 01 | 20.5 | 3 | 0 | 0 | 4 | 1 | 4/4 | 0 | 0 | 1 | — |
| 35 | Función por evento con permisos acotados | 09 | 20 | 2 | 0 | 0 | 5 | 1 | 5/5 | 0 | 0 | 1 | — |
| 36 | Admisión de pod con perfil restringido | 09 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 37 | Broker de herramientas con autorización por acción | 10 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 38 | Cobertura de telemetría con denominador verificable | 01 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 39 | DFD y amenazas por límite de confianza | 07 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 40 | DLP por clasificación en canal de salida | 08 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 41 | Dataset versionado con control de integridad | 10 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 42 | Decisión delegada y registro de autoridad | 01 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 43 | Descubrimiento pasivo y asignación de propietario | 11 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 44 | Detección de drift y verificación de cierre | 09 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 45 | Detección de fallos repetidos con contexto | 11 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 46 | Due diligence de SaaS crítico | 03 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 07 |
| 47 | Eliminación por propósito y retención | 08 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 48 | Emisión y renovación ACME | 08 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 49 | Escalamiento de hallazgo de producto | 02 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 11 |
| 50 | Etiquetado y control de transferencia | 08 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 51 | Firma y verificación por digest | 07 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 52 | Gestión de incidente de proveedor | 03 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 12 |
| 53 | IOC con procedencia y expiración | 11 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 54 | Ingesta normalizada y detección de pérdida de fuente | 11 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 55 | Intervención proporcional con revisión humana | 02 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 56 | Mapa de dependencia y concentración | 03 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 13 |
| 57 | Promoción de release por evidencia | 07 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 58 | Publicación de servicio mediante proxy de borde | 06 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 59 | Requisitos de seguridad en contratación | 03 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 60 | Revisión de diseño mediante ADR | 01 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 61 | Revisión de nuevo flujo de datos sensibles | 07 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 62 | Separación de roles de administración y uso | 08 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 63 | Simulación autorizada y reporte seguro | 02 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 64 | TLS 1.3 con validación de nombre | 06 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 07 |
| 65 | Verificación de modelo antes de carga | 10 | 19 | 3 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 66 | Cadena de custodia con hash y acceso registrado | 12 | 18.5 | 2 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 67 | Evaluación y autorización de caso de uso | 10 | 18.5 | 0 | 0 | 7 | 3 | 0 | 7/7 | 0 | 2 | 0 | 01 |
| 68 | Firewall entre zona de aplicación y datos | 06 | 18.5 | 2 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 69 | Plano de administración segregado | 09 | 18.5 | 2 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | 13 |
| 70 | Pull request protegido y revisión independiente | 07 | 18.5 | 2 | 0 | 0 | 5 | 0 | 5/5 | 0 | 0 | 1 | — |
| 71 | Aislamiento reversible y verificación | 12 | 17.5 | 2 | 0 | 0 | 4 | 1 | 4/4 | 0 | 0 | 1 | 13 |
| 72 | Ejercicio de falla de dependencia con criterios medibles | 13 | 17.5 | 2 | 0 | 0 | 4 | 1 | 4/4 | 0 | 0 | 1 | 03 |
| 73 | Prueba reproducible de autorización de objeto | 07 | 17.5 | 2 | 0 | 0 | 4 | 1 | 4/4 | 0 | 0 | 1 | — |
| 74 | Adquisición y análisis de copia verificada | 12 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 75 | Bóveda reversible con permiso de destokenización | 08 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 76 | Comité de crisis y comunicaciones alternativas | 12 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 77 | Copia segregada y prueba de restauración | 13 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 78 | Declaración y coordinación de incidente | 12 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 03,11 |
| 79 | Detección y aislamiento autorizado | 05 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 80 | Evaluación de política con excepciones acotadas | 07 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 81 | Guardrail organizacional de creación de recursos | 09 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 82 | Operación degradada derivada de BIA | 13 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 83 | Política declarativa de admisión | 09 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 84 | Política este-oeste por identidad de workload | 06 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 09 |
| 85 | Recuperación limpia con credenciales independientes | 13 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 09,12 |
| 86 | Roles separados y consultas parametrizadas | 08 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | 04,07 |
| 87 | Verificación de provenance de build | 07 | 16 | 2 | 0 | 0 | 4 | 0 | 4/4 | 0 | 0 | 1 | — |
| 88 | Responsabilidad compartida en almacenamiento | 09 | 14.5 | 1 | 0 | 5 | 1 | 0 | 7/7 | 0 | 1 | 1 | — |
| 89 | Ejercicio defensivo con reglas de alcance | 11 | 14 | 0 | 0 | 8 | 1 | 0 | 8/8 | 0 | 0 | 1 | — |
| 90 | Registro de aplicabilidad y evidencia | 01 | 12.5 | 0 | 0 | 6 | 1 | 0 | 7/7 | 0 | 1 | 1 | 10 |
| 91 | Consumo seguro de APIs externas | 07 | 12 | 0 | 0 | 7 | 1 | 0 | 4/10 | 0 | 1 | 2 | 03 |
| 92 | Triage y escalamiento de alerta | 11 | 12 | 0 | 0 | 6 | 1 | 0 | 8/8 | 0 | 0 | 1 | 02,12 |
| 93 | Autorización por función | 07 | 7.5 | 0 | 0 | 3 | 1 | 0 | 3/10 | 0 | 1 | 2 | — |

## Dominios (para ordenar las olas)

| Dominio | Patrones | Puntaje medio | Puntaje total | Riesgo (Estandar-de-profundidad.md) |
|---|---|---|---|---|
| 07. Product Security y DevSecOps | 15 | 18.2 | 273 | mayor superficie |
| 04. Identidades y Accesos | 9 | 25.8 | 232 | mayor superficie |
| 10. Inteligencia Artificial | 7 | 22.0 | 154 | mayor superficie |
| 05. Dispositivos y Endpoints | 5 | 21.7 | 108.5 | — |
| 06. Redes e Infraestructura | 7 | 20.1 | 140.5 | — |
| 02. Personas y Concientización | 4 | 19.8 | 79 | — |
| 03. Seguridad de Terceros | 4 | 19.0 | 76 | — |
| 09. Cloud y Plataformas | 9 | 19.0 | 171 | mayor superficie |
| 01. Gobierno y Riesgo | 6 | 18.7 | 112 | — |
| 08. Protección de Datos | 8 | 18.6 | 148.5 | — |
| 11. Operaciones de Seguridad | 9 | 18.5 | 166.5 | — |
| 13. Resiliencia y Recuperación | 5 | 17.7 | 88.5 | — |
| 12. Respuesta a Incidentes | 5 | 16.8 | 84 | — |

El puntaje medio de los dominios es casi plano (las plantillas generaron patrones muy parecidos), así que el orden entre dominios depende de diferencias pequeñas. Se propone 07 primero por decisión del usuario y el resto por puntaje medio descendente; desempata el criterio de riesgo del estándar (04, 07, 09 y 10).

## Propuesta de olas (una por dominio, decisión del usuario)

Un PR por dominio, con pausa de aprobación entre olas. El detalle por ola está en [olas.md](olas.md). Dentro de cada ola, los patrones se atacan por puntaje descendente.

| Ola | Dominio | Patrones | Dependencias a registrar (dominios) |
|---|---|---|---|
| 1 | 07. Product Security y DevSecOps | 15 | 03, 04 |
| 2 | 04. Identidades y Accesos | 9 | 05, 07, 08, 10 |
| 3 | 10. Inteligencia Artificial | 7 | 01, 04 |
| 4 | 05. Dispositivos y Endpoints | 5 | 04 |
| 5 | 06. Redes e Infraestructura | 7 | 07, 09 |
| 6 | 02. Personas y Concientización | 4 | 11 |
| 7 | 03. Seguridad de Terceros | 4 | 07, 12, 13 |
| 8 | 09. Cloud y Plataformas | 9 | 06, 13 |
| 9 | 01. Gobierno y Riesgo | 6 | 10 |
| 10 | 08. Protección de Datos | 8 | 04, 07 |
| 11 | 11. Operaciones de Seguridad | 9 | 02, 12 |
| 12 | 13. Resiliencia y Recuperación | 5 | 03, 09, 12 |
| 13 | 12. Respuesta a Incidentes | 5 | 03, 11, 13 |

La ola 1 (07) incluye los 3 hermanos de Seguridad de APIs. El patrón MCP (`10. Inteligencia Artificial/Seguridad de MCP`) cae en la ola del dominio 10, no en la 1: el pedido original lo sugería junto a los hermanos de APIs, pero la decisión por dominio lo separa. Se lista como punto abierto.

Cuando un patrón dependa de otro dominio (columna Dep), se registra la dependencia en el informe de la ola y no se edita el otro dominio. `relaciones-transversales.json` se verifica en cada ola.

## Decisiones abiertas por patrón

Se listan solo las que la medición detecta. Las decisiones del patrón de referencia (token 300 s, caché JWKS 300 s, reloj 30 s, `typ`, token ligado al remitente, Cheat Sheet Series, 431 vs 400 en V12) siguen abiertas y no se tocan.

**Decisión común a todos los patrones con hipótesis:** para cada parámetro hipótesis, ¿se busca cláusula en una fuente ya registrada, o queda como hipótesis declarada? Cuántas hay por patrón está en la columna Hip.

| Patrón | Decisión abierta |
|---|---|
| Acceso contextual por recurso (04) | 7 parámetro(s) hipótesis: buscar cláusula o mantener · 8 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Federación OIDC por emisor y cliente (04) | 2 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Servidor MCP con herramientas de lectura acotadas (10) | 6 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (genai.owasp.org, www.rfc-editor.org): registrar en sources.json si ya está citada, o proponer como nueva · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Despliegue controlado y retest (05) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Sesión administrativa intermediada por PAM (04) | 1 parámetro(s) hipótesis: buscar cláusula o mantener · 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Identidad de workload con SVID (04) | 6 parámetro(s) hipótesis: buscar cláusula o mantener · incoherencia: caso V04 cita parámetro inexistente: Dominio de confianza explícito · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Concesión de rol con revocación efectiva (04) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Dynamic Secrets (04) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Gobernanza de IA y IA responsable (10) | 4 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (eur-lex.europa.eu, www.iso.org): registrar en sources.json si ya está citada, o proponer como nueva |
| Plan revisado y aplicación por identidad separada (09) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| RAG con separación de instrucciones y datos (10) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| ZTNA hacia aplicación privada (06) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| NetworkPolicy default-deny y RBAC por namespace (09) | 9 parámetro(s) hipótesis: buscar cláusula o mantener · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Acceso móvil condicionado por postura e integridad (05) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Passkeys WebAuthn resistentes a phishing (04) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Restauración ordenada por dependencias (13) | 3 parámetro(s) hipótesis: buscar cláusula o mantener · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Validación en servidor y consultas parametrizadas (07) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Baseline de sistema operativo con verificación de drift (05) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Búsqueda reproducible de actividad anómala (11) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Cuotas de costo en borde y aplicación (06) | 2 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Laboratorio de hardening con rúbrica (02) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Priorización por exposición y explotación (11) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| SBOM y evaluación de dependencia transitiva (07) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Tratamiento y aceptación de riesgo residual (01) | 4 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| API servicio a servicio (07) | 5 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada ((sin enlace) OpenID Connect Core 1.0, www.rfc-editor.org): registrar en sources.json si ya está citada, o proponer como nueva · 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis |
| Acceso a aplicación mediante contenedor administrado (05) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Aprovisionamiento y baja SCIM (04) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Envelope encryption con clave administrada (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Resolver administrado y validación DNSSEC (06) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Runner aislado e identidad efímera de despliegue (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Separación de configuración y secretos (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Autorización por objeto y tenant (04) | 1 parámetro(s) hipótesis: buscar cláusula o mantener · 2 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Contención con aprobación e idempotencia (11) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Evaluación basada en resultados observables (01) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Función por evento con permisos acotados (09) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Admisión de pod con perfil restringido (09) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Broker de herramientas con autorización por acción (10) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Cobertura de telemetría con denominador verificable (01) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| DFD y amenazas por límite de confianza (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| DLP por clasificación en canal de salida (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Dataset versionado con control de integridad (10) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Decisión delegada y registro de autoridad (01) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Descubrimiento pasivo y asignación de propietario (11) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Detección de drift y verificación de cierre (09) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Detección de fallos repetidos con contexto (11) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Due diligence de SaaS crítico (03) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Eliminación por propósito y retención (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Emisión y renovación ACME (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Escalamiento de hallazgo de producto (02) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Etiquetado y control de transferencia (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Firma y verificación por digest (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Gestión de incidente de proveedor (03) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| IOC con procedencia y expiración (11) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Ingesta normalizada y detección de pérdida de fuente (11) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Intervención proporcional con revisión humana (02) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Mapa de dependencia y concentración (03) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Promoción de release por evidencia (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Publicación de servicio mediante proxy de borde (06) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Requisitos de seguridad en contratación (03) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Revisión de diseño mediante ADR (01) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Revisión de nuevo flujo de datos sensibles (07) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Separación de roles de administración y uso (08) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Simulación autorizada y reporte seguro (02) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| TLS 1.3 con validación de nombre (06) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Verificación de modelo antes de carga (10) | 3 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Cadena de custodia con hash y acceso registrado (12) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Evaluación y autorización de caso de uso (10) | 7 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (eur-lex.europa.eu, www.iso.org): registrar en sources.json si ya está citada, o proponer como nueva |
| Firewall entre zona de aplicación y datos (06) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Plano de administración segregado (09) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Pull request protegido y revisión independiente (07) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Aislamiento reversible y verificación (12) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Ejercicio de falla de dependencia con criterios medibles (13) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Prueba reproducible de autorización de objeto (07) | 1 cita(s) sospechosa(s): decidir si se corrige la cita o se baja a hipótesis · 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Adquisición y análisis de copia verificada (12) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Bóveda reversible con permiso de destokenización (08) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Comité de crisis y comunicaciones alternativas (12) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Copia segregada y prueba de restauración (13) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Declaración y coordinación de incidente (12) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Detección y aislamiento autorizado (05) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Evaluación de política con excepciones acotadas (07) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Guardrail organizacional de creación de recursos (09) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Operación degradada derivada de BIA (13) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Política declarativa de admisión (09) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Política este-oeste por identidad de workload (06) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Recuperación limpia con credenciales independientes (13) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Roles separados y consultas parametrizadas (08) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Verificación de provenance de build (07) | 2 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Responsabilidad compartida en almacenamiento (09) | 5 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (cloudsecurityalliance.org): registrar en sources.json si ya está citada, o proponer como nueva · 1 flujo(s) sin STRIDE: ¿se amplía el análisis o se declara fuera de alcance? |
| Ejercicio defensivo con reglas de alcance (11) | 8 parámetro(s) hipótesis: buscar cláusula o mantener |
| Registro de aplicabilidad y evidencia (01) | 6 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (www.iso.org): registrar en sources.json si ya está citada, o proponer como nueva |
| Consumo seguro de APIs externas (07) | 7 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (www.rfc-editor.org): registrar en sources.json si ya está citada, o proponer como nueva |
| Triage y escalamiento de alerta (11) | 6 parámetro(s) hipótesis: buscar cláusula o mantener |
| Autorización por función (07) | 3 parámetro(s) hipótesis: buscar cláusula o mantener · fuente no registrada (www.rfc-editor.org): registrar en sources.json si ya está citada, o proponer como nueva |

## Puntos abiertos del brief (no resueltos)

1. **Alcance de ejecución de pruebas.** Hoy los patrones tienen 30 casos automatizados o parciales de 458 y ninguna prueba ejecutada contra un laboratorio. Opciones: (a) solo escribir pruebas y declararlas «no ejecutadas», como en API REST; (b) ejecutar las pruebas de política offline (`pruebas/test_politica.py`) y registrar la cifra real; (c) ejecutar contra un laboratorio autorizado, que hoy no existe. La propuesta es (a) más (b) en cada ola; (c) requiere que el usuario provea un laboratorio.
2. **Fuentes nuevas propuestas** (no se agregan sin aprobación). Citadas pero ausentes de `sources.json`: ver FNR; los hosts detectados son:
   - `www.rfc-editor.org`: 4 patrón(es): API servicio a servicio, Autorización por función, Consumo seguro de APIs externas, Servidor MCP con herramientas de lectura acotadas
   - `www.iso.org`: 3 patrón(es): Registro de aplicabilidad y evidencia, Evaluación y autorización de caso de uso, Gobernanza de IA y IA responsable
   - `eur-lex.europa.eu`: 2 patrón(es): Evaluación y autorización de caso de uso, Gobernanza de IA y IA responsable
   - `(sin enlace) OpenID Connect Core 1.0`: 1 patrón(es): API servicio a servicio
   - `cloudsecurityalliance.org`: 1 patrón(es): Responsabilidad compartida en almacenamiento
   - `genai.owasp.org`: 1 patrón(es): Servidor MCP con herramientas de lectura acotadas
   Las ya citadas se registran en `sources.json` con el esquema existente; las propuestas nuevas del brief (RFC 7519 y RFC 9068) quedan como propuesta y se confirmarán al contrastar la ola que las necesite.
3. **Orden final de las olas.** Propuesto arriba; ajustable. Pregunta concreta: ¿el patrón MCP va con la ola 07 (como sugería el brief) o con el dominio 10?
4. **Contraste con OSA.** El catálogo OSA solo mapea por dominio (ver `pattern-catalog.json`): hay equivalentes plausibles para 07 (SP-012, SP-028, SP-030), 04 (SP-010, SP-029, SP-032, SP-033, SP-037, SP-044), 10 (SP-027, SP-045, SP-047) y otros. No hay mapeo por patrón; hay que decidir caso a caso cuándo un patrón ATLAS «tiene equivalente» y comparar solo entonces.
5. **Peso de los casos manuales.** La medición cuenta los manuales (438 de 458) pero no sabe cuáles son verificables de forma honesta. Decidir el criterio: en API REST pasaron a prueba escrita solo los que se verifican con una respuesta HTTP observable.
