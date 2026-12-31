# Profundidad medida por patrón

Generado el 2026-12-31 con `python3 .atlas/visual/medir_profundidad.py --md`. Umbrales y criterios: `Estandar-de-profundidad.md`. API REST es la referencia; el nivel A es el umbral, no la paridad con esa referencia.

| Patrón | Nivel | Zonas | Nodos | Flujos | Param. | Casos | % autom. | Brechas |
|---|---|---|---|---|---|---|---|---|
| API REST | A | 5 | 9 | 11 | 31 | 24 | 54% | — |
| Acceso contextual por recurso | A | 6 | 11 | 13 | 15 | 13 | 100% | — |
| Admisión de pod con perfil restringido | A | 4 | 8 | 9 | 12 | 17 | 100% | — |
| Adquisición y análisis de copia verificada | A | 6 | 9 | 9 | 12 | 12 | 100% | — |
| Aislamiento reversible y verificación | A | 6 | 10 | 11 | 12 | 12 | 100% | — |
| Baseline de sistema operativo con verificación de drift | A | 4 | 8 | 9 | 16 | 16 | 100% | — |
| Bóveda reversible con permiso de destokenización | A | 6 | 9 | 9 | 15 | 15 | 100% | — |
| Búsqueda reproducible de actividad anómala | A | 5 | 10 | 10 | 13 | 13 | 100% | — |
| Cadena de custodia con hash y acceso registrado | A | 6 | 9 | 9 | 13 | 13 | 100% | — |
| Cobertura de telemetría con denominador verificable | A | 6 | 12 | 12 | 21 | 21 | 100% | — |
| Contención con aprobación e idempotencia | A | 5 | 9 | 10 | 18 | 18 | 100% | — |
| Copia segregada y prueba de restauración | A | 7 | 11 | 11 | 13 | 13 | 100% | — |
| Cuotas de costo en borde y aplicación | A | 5 | 8 | 9 | 17 | 17 | 100% | — |
| Decisión delegada y registro de autoridad | A | 4 | 9 | 11 | 19 | 19 | 100% | — |
| Descubrimiento pasivo y asignación de propietario | A | 5 | 9 | 10 | 14 | 14 | 100% | — |
| Despliegue controlado y retest | A | 4 | 8 | 9 | 18 | 18 | 100% | — |
| Detección de fallos repetidos con contexto | A | 5 | 9 | 10 | 14 | 14 | 100% | — |
| Due diligence de SaaS crítico | A | 4 | 9 | 10 | 15 | 15 | 100% | — |
| Ejercicio de falla de dependencia con criterios medibles | A | 7 | 9 | 10 | 13 | 13 | 100% | — |
| Ejercicio defensivo con reglas de alcance | A | 5 | 8 | 10 | 16 | 13 | 100% | — |
| Emisión y renovación ACME | A | 5 | 8 | 9 | 17 | 17 | 100% | — |
| Envelope encryption con clave administrada | A | 4 | 8 | 9 | 15 | 15 | 100% | — |
| Escalamiento de hallazgo de producto | A | 4 | 8 | 9 | 15 | 15 | 100% | — |
| Evaluación y autorización de caso de uso | A | 5 | 8 | 9 | 15 | 12 | 100% | — |
| Gestión de incidente de proveedor | A | 4 | 8 | 10 | 15 | 15 | 100% | — |
| IOC con procedencia y expiración | A | 5 | 9 | 9 | 14 | 14 | 100% | — |
| Identidad de workload con SVID | A | 4 | 8 | 9 | 13 | 12 | 100% | — |
| Ingesta normalizada y detección de pérdida de fuente | A | 4 | 11 | 11 | 16 | 15 | 100% | — |
| Intervención proporcional con revisión humana | A | 4 | 9 | 9 | 15 | 15 | 100% | — |
| Laboratorio de hardening con rúbrica | A | 5 | 9 | 9 | 16 | 16 | 100% | — |
| Mapa de dependencia y concentración | A | 6 | 10 | 11 | 16 | 16 | 100% | — |
| NetworkPolicy default-deny y RBAC por namespace | A | 5 | 9 | 9 | 19 | 17 | 100% | — |
| Operación degradada derivada de BIA | A | 6 | 10 | 11 | 12 | 12 | 100% | — |
| Plan revisado y aplicación por identidad separada | A | 4 | 10 | 13 | 16 | 16 | 100% | — |
| Priorización por exposición y explotación | A | 5 | 11 | 10 | 14 | 14 | 100% | — |
| Publicación de servicio mediante proxy de borde | A | 5 | 8 | 9 | 17 | 17 | 100% | — |
| Recuperación limpia con credenciales independientes | A | 7 | 11 | 12 | 12 | 12 | 100% | — |
| Registro de aplicabilidad y evidencia | A | 5 | 9 | 13 | 20 | 19 | 100% | — |
| Requisitos de seguridad en contratación | A | 6 | 13 | 12 | 20 | 20 | 100% | — |
| Resolver administrado y validación DNSSEC | A | 5 | 9 | 9 | 19 | 19 | 100% | — |
| Restauración ordenada por dependencias | A | 7 | 9 | 10 | 13 | 13 | 92% | — |
| Revisión de diseño mediante ADR | A | 4 | 9 | 13 | 16 | 16 | 100% | — |
| Sesión administrativa intermediada por PAM | A | 4 | 8 | 9 | 14 | 14 | 100% | — |
| Simulación autorizada y reporte seguro | A | 7 | 13 | 13 | 17 | 17 | 100% | — |
| TLS 1.3 con validación de nombre | A | 6 | 9 | 9 | 17 | 17 | 100% | — |
| Triage y escalamiento de alerta | A | 6 | 9 | 10 | 15 | 14 | 100% | — |
| ZTNA hacia aplicación privada | A | 4 | 8 | 9 | 15 | 15 | 100% | — |
| DFD y amenazas por límite de confianza | B | 3 | 7 | 7 | 6 | 6 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Evaluación de política con excepciones acotadas | B | 3 | 6 | 6 | 8 | 8 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Firma y verificación por digest | B | 3 | 7 | 7 | 8 | 8 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Promoción de release por evidencia | B | 3 | 7 | 7 | 7 | 7 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Prueba reproducible de autorización de objeto | B | 3 | 6 | 6 | 8 | 8 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Pull request protegido y revisión independiente | B | 3 | 6 | 6 | 9 | 9 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Revisión de nuevo flujo de datos sensibles | B | 3 | 7 | 7 | 8 | 8 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Runner aislado e identidad efímera de despliegue | B | 3 | 7 | 7 | 8 | 8 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Separación de configuración y secretos | B | 3 | 6 | 7 | 9 | 9 | 0% | zonas, nodos, flujos, parametros, casos, automatizado |
| Passkeys WebAuthn resistentes a phishing | B | 3 | 7 | 8 | 11 | 11 | 100% | zonas, nodos, flujos, parametros, casos |
| SBOM y evaluación de dependencia transitiva | B | 3 | 8 | 8 | 9 | 9 | 0% | zonas, flujos, parametros, casos, automatizado |
| Validación en servidor y consultas parametrizadas | B | 4 | 7 | 7 | 8 | 8 | 0% | nodos, flujos, parametros, casos, automatizado |
| Verificación de modelo antes de carga | B | 3 | 7 | 7 | 11 | 11 | 100% | zonas, nodos, flujos, parametros, casos |
| Autorización por objeto y tenant | B | 4 | 6 | 6 | 11 | 11 | 100% | nodos, flujos, parametros, casos |
| Roles separados y consultas parametrizadas | B | 4 | 7 | 7 | 11 | 11 | 100% | nodos, flujos, parametros, casos |
| Verificación de provenance de build | B | 3 | 6 | 6 | 12 | 12 | 0% | zonas, nodos, flujos, automatizado |
| Autorización por función | B | 5 | 6 | 6 | 11 | 13 | 69% | nodos, flujos, parametros |
| Comité de crisis y comunicaciones alternativas | B | 5 | 8 | 8 | 10 | 10 | 100% | flujos, parametros, casos |
| Dataset versionado con control de integridad | B | 3 | 7 | 7 | 12 | 12 | 100% | zonas, nodos, flujos |
| Detección y aislamiento autorizado | B | 3 | 6 | 7 | 14 | 14 | 100% | zonas, nodos, flujos |
| Dynamic Secrets | B | 4 | 7 | 10 | 10 | 10 | 100% | nodos, parametros, casos |
| Federación OIDC por emisor y cliente | B | 3 | 7 | 8 | 13 | 12 | 100% | zonas, nodos, flujos |
| Política declarativa de admisión | B | 3 | 7 | 7 | 15 | 15 | 100% | zonas, nodos, flujos |
| RAG con separación de instrucciones y datos | B | 3 | 9 | 11 | 11 | 11 | 100% | zonas, parametros, casos |
| API servicio a servicio | B | 6 | 7 | 8 | 16 | 13 | 54% | nodos, flujos |
| Acceso a aplicación mediante contenedor administrado | B | 4 | 7 | 8 | 15 | 15 | 100% | nodos, flujos |
| Acceso móvil condicionado por postura e integridad | B | 4 | 7 | 8 | 15 | 15 | 100% | nodos, flujos |
| Aprovisionamiento y baja SCIM | B | 4 | 7 | 7 | 12 | 12 | 100% | nodos, flujos |
| Broker de herramientas con autorización por acción | B | 4 | 7 | 8 | 13 | 13 | 100% | nodos, flujos |
| Consumo seguro de APIs externas | B | 6 | 7 | 6 | 12 | 12 | 50% | nodos, flujos |
| Declaración y coordinación de incidente | B | 6 | 9 | 9 | 11 | 11 | 100% | parametros, casos |
| Firewall entre zona de aplicación y datos | B | 5 | 7 | 8 | 16 | 16 | 100% | nodos, flujos |
| Función por evento con permisos acotados | B | 4 | 7 | 7 | 13 | 13 | 100% | nodos, flujos |
| Guardrail organizacional de creación de recursos | B | 4 | 7 | 7 | 13 | 13 | 100% | nodos, flujos |
| Plano de administración segregado | B | 4 | 7 | 7 | 17 | 17 | 100% | nodos, flujos |
| Separación de roles de administración y uso | B | 3 | 8 | 8 | 12 | 12 | 100% | zonas, flujos |
| Concesión de rol con revocación efectiva | B | 4 | 8 | 8 | 13 | 13 | 100% | flujos |
| DLP por clasificación en canal de salida | B | 5 | 8 | 8 | 13 | 13 | 100% | flujos |
| Detección de drift y verificación de cierre | B | 3 | 8 | 9 | 16 | 16 | 100% | zonas |
| Eliminación por propósito y retención | B | 4 | 8 | 8 | 13 | 13 | 100% | flujos |
| Etiquetado y control de transferencia | B | 4 | 8 | 8 | 13 | 13 | 100% | flujos |
| Evaluación basada en resultados observables | B | 3 | 10 | 11 | 21 | 21 | 100% | zonas |
| Gobernanza de IA y IA responsable | B | 6 | 8 | 8 | 13 | 12 | 100% | flujos |
| Política este-oeste por identidad de workload | B | 6 | 8 | 8 | 17 | 17 | 100% | flujos |
| Responsabilidad compartida en almacenamiento | B | 4 | 8 | 8 | 15 | 13 | 100% | flujos |
| Servidor MCP con herramientas de lectura acotadas | B | 4 | 8 | 8 | 14 | 13 | 100% | flujos |
| Tratamiento y aceptación de riesgo residual | B | 3 | 10 | 10 | 19 | 19 | 100% | zonas |
