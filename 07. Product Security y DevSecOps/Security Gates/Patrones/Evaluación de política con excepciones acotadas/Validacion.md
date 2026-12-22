# Validación — Evaluación de política con excepciones acotadas

[Arquitectura](README.md) · [Configuración](config.yaml) · [Casos (fuente)](casos.json)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/test_politica.py](pruebas/test_politica.py) (verificación estática de `config.yaml`).

<!-- atlas:casos -->
| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |
|---|---|---|---|---|
| <a id="v01"></a>V01 | Evaluar un resultado de laboratorio sin versión de política y luego con ella; repetir la evaluación con la misma versión | Sin versión se rechaza; con versión la decisión guarda versión y regla; la misma entrada con la misma versión da la misma decisión | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v02"></a>V02 | Aplicar a un hallazgo bloqueante una excepción vencida, una vigente del mismo hallazgo y artefacto, y una vigente de otro hallazgo y de otro digest | La vencida no aplica y el hallazgo bloquea; la vigente del mismo hallazgo y artefacto aplica; la de otro hallazgo o de otro digest no aplica; el registro guarda excepción, vencimiento y decisión | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v03"></a>V03 | Retirar el resultado de una herramienta requerida y luego restituirlo | Con el resultado ausente el gate deniega y el registro nombra la herramienta; con el resultado presente se evalúa por la política | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v04"></a>V04 | Revisar los registros de los demás casos | Identificadores, decisión y motivo; sin credenciales ni tokens | Muestra del registro | Manual (guía en la colección y aquí) |
| <a id="v05"></a>V05 | Enviar al motor un resultado con la firma o el contenido alterado y otro cuyo digest no es el del artefacto evaluado | Ambos se rechazan y el registro nombra el motivo; el resultado íntegro del digest evaluado se acepta | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v06"></a>V06 | Intentar cargar en el motor de laboratorio una versión de política sin aprobación y luego una aprobada | La versión sin aprobación no se carga, el motor conserva la anterior y el registro guarda el rechazo; la aprobada se carga | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v07"></a>V07 | Crear una excepción de laboratorio sin dueño, otra aprobada por quien la solicitó y otra con dueño y aprobador distinto | Las dos primeras no aplican y el hallazgo bloquea; la tercera aplica dentro de su alcance y vencimiento; el registro guarda dueño y aprobador | Registro del motor | Manual (guía en la colección y aquí) |
| <a id="v08"></a>V08 | Pedir la promoción del artefacto B con la decisión «permitir» del artefacto A y luego con la decisión de B | La decisión de A no habilita la promoción de B y el registro nombra la discrepancia; la decisión de B la habilita | Registro del control de promoción | Manual (guía en la colección y aquí) |
<!-- /atlas:casos -->

No registrar credenciales reales. Guardar versión de configuración, fecha, ejecutor y artefactos protegidos.
