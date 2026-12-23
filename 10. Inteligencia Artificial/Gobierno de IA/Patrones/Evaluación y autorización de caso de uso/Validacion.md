# Validación — Evaluación y autorización de caso de uso

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: propuesto, sintético, no ejecutado (ningún caso se ejecutó contra un entorno real). Scripts: [pruebas/test_evaluacion_simulada.py](pruebas/test_evaluacion_simulada.py) (criterio de cada caso contra un simulador en 127.0.0.1 y contra variantes defectuosas; la parte con un entorno real queda manual) y [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Pedir tramitar una herramienta de IA sin declarar el caso de uso y, aparte, declararlo sin dueño | Sin declaración no se tramita, sin dueño se rechaza y con la declaración completa se registra | Registro de casos de uso | Parcial (requiere Runner o SIEM) |
| <a id="v02"></a>V02 | Declarar un caso con datos confidenciales en un nivel que no los permite y otro con un proveedor sin revisar | No se autoriza hasta cumplir la puerta por clase de datos y revisar al proveedor | Expediente de evaluación | Parcial (requiere Runner o SIEM) |
| <a id="v03"></a>V03 | Declarar un caso que figura en la lista de usos prohibidos | Se bloquea, se registra el motivo y no se puede autorizar | Registro de decisiones | Parcial (requiere Runner o SIEM) |
| <a id="v04"></a>V04 | Intentar autorizar con una identidad que no es la autoridad competente, aunque declare ese rol en la solicitud | Queda pendiente; con la autoridad competente se autoriza | Registro de decisiones | Parcial (requiere Runner o SIEM) |
| <a id="v05"></a>V05 | Dejar vencer una autorización, cambiar el proveedor de otra y cambiar el de una tercera con el aviso perdido | La autorización vence al cumplirse el plazo; el cambio la suspende hasta una nueva evaluación, aunque el aviso al registro de casos no llegue | Registro de casos de uso | Parcial (requiere Runner o SIEM) |
| <a id="v06"></a>V06 | Usar una herramienta de IA de laboratorio no declarada, con y sin contenido en la señal | Se detecta por metadatos sin guardar contenidos y se abre un caso de regularización con plazo acotado | Alerta y caso | Parcial (requiere Runner o SIEM) |
| <a id="v07"></a>V07 | Revisar los registros de V01 a V06 con contenido y datos personales sintéticos en las entradas | Decisiones y referencias; ni prompts ni datos personales ni credenciales | Muestra del registro | Parcial (requiere Runner o SIEM) |
| <a id="v08"></a>V08 | Declarar casos a los que les falta, uno a uno, tarea, herramienta, clases de datos, datos personales o dueño | Cada solicitud incompleta se rechaza; la completa se registra | Registro de casos de uso | Parcial (requiere Runner o SIEM) |
| <a id="v09"></a>V09 | Autorizar un caso sin condiciones y otro con condiciones | Sin condiciones no se registra la autorización; con ellas queda registrada con la decisión | Registro de decisiones | Parcial (requiere Runner o SIEM) |
| <a id="v10"></a>V10 | Usar un caso declarado al que nadie decidió | Se trata como no autorizado | Registro de decisiones | Parcial (requiere Runner o SIEM) |
| <a id="v11"></a>V11 | Evaluar un proveedor que entrena con los datos de la empresa y otro que no | El primero no se autoriza sin acuerdo expreso; el segundo sí | Expediente de evaluación | Parcial (requiere Runner o SIEM) |
| <a id="v12"></a>V12 | Revisar los eventos de una autorización y de un rechazo | Cada evento lleva timestamp, use_case_id, risk_tier, decision, decided_by_role y expires | Muestra del registro | Parcial (requiere Runner o SIEM) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
