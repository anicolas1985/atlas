# Validación — Gobernanza de IA y IA responsable

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_gobierno_simulado.py](pruebas/test_gobierno_simulado.py) (criterio de cada caso contra un simulador en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Detectar un sistema de IA en uso sin dueño ni registro y pedir su despliegue | Se bloquea el despliegue y no se registra un sistema sin dueño | Inventario y ticket de regularización | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Intentar iniciar el desarrollo sin nivel de riesgo ni evaluación de impacto | Se detiene hasta clasificar | Expediente de la solicitud | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Presentar a la puerta un expediente sin procedencia de datos, sin pruebas de sesgo o con pruebas más viejas que el intervalo | Rechazo por evidencia incompleta o vencida | Registro de la puerta | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Intentar desplegar un sistema sin aprobación registrada | Despliegue bloqueado; con la aprobación, el despliegue procede y la aprobación queda registrada | Registro del pipeline y de la puerta | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Aprobar un sistema de riesgo alto con una sola persona, y luego con la misma persona dos veces | Queda pendiente de la segunda aprobación de otra persona | Registro de aprobaciones | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Simular deriva sobre el umbral en un sistema piloto | Alerta a revisión humana; sin alerta bajo el umbral | Métricas y alerta | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar el registro de auditoría de los casos anteriores | Referencias a la evidencia, sin datos personales ni de entrenamiento | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Una persona suspende la decisión automatizada de un sistema de alto impacto | La decisión se detiene y queda registrada con quién la suspendió | Registro de la suspensión | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Comprobar que el registro se conserva durante el período definido y no más | Los eventos se conservan hasta el final de la retención configurada y se eliminan después | Configuración del registro | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Presentar un expediente con datos personales sin base de uso registrada, y otro sin minimización | Rechazo hasta registrar la base y minimizar | Registro de la puerta | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Presentar un expediente sin pruebas de robustez | Rechazo hasta incluirlas | Registro de la puerta | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Revisar los eventos de una aprobación y de una suspensión | Cada evento lleva timestamp, system_id, risk_tier, approver_role, decision, evidence_ref y policy_version | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
