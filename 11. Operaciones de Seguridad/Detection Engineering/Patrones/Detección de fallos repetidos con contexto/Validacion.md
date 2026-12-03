# Validación — Detección de fallos repetidos con contexto

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas, no ejecutados. Usar exclusivamente ambiente, datos y alcance autorizados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`: refleja el valor propuesto, no una regla recomendada).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | F01 de ejemplo con datos, autoridad y contexto válidos | F02 válido; destino verifica rule_id, rule_version, count, window_seconds, severity y F04 queda correlacionado. | Registro protegido (ver evidencia mínima) | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Cuatro fallos sintéticos y cinco en prueba separada | Solo caso que cumple regla dispara alerta; ausencia de fuente invalida conclusión | Registro protegido (ver evidencia mínima) | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Indisponibilidad simulada de dependencia de decisión o evidencia | Se aplica estrategia aprobada de fallo y escalamiento; no declarar éxito sin evidencia. | Registro protegido (ver evidencia mínima) | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

Evidencia mínima: identidad del ejecutor autorizado, fecha, ambiente, versión de configuración, entrada sintética, resultado esperado y observado, referencia a registro protegido y limitaciones. Una prueba solo cambia a ejecutada cuando se adjunta evidencia real.
