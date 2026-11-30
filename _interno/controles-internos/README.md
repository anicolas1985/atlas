# Controles internos y evidencia de cumplimiento
## ¿Qué se comprueba y qué evidencia permite cerrar el control?
| ID | Control y alcance | Método | Evidencia y condición de aceptación |
|---|---|---|---|
| CAT-01 | Integridad de referencias | Automático, por PR | El validador resuelve las rutas, los criterios y las versiones; conservar resultado y commit. |
| CAT-02 | Navegación inversa | Automático | Índice regenerado coincide con los metadatos fuente. |
| CAT-03 | Impacto del cambio | Automático + revisión humana | Revisar arquitecturas y registros señalados; documentar si cambia la garantía y el fundamento. |
| CAT-04 | Trazabilidad del requisito | Revisión técnica | Decisión vinculada a cláusula vigente y alcance cuando se atribuye carácter normativo. Registrar discrepancias pendientes. |
| CAT-05 | Conformidad de implementación | Evaluación por criterio | Registrar muestra, fecha, alcance, prueba y limitaciones. Distinguir sin evaluar, revalidación y gap comprobado. |
| CAT-06 | Excepciones | Revisión humana y consistencia documental | El expediente identifica desvío, decisor, decisión formal, condiciones y vigencia. El merge solo publica el registro. |
| CAT-07 | Integridad editorial y vistas | Revisión técnica | Comprobar alcance, supuestos, fronteras, causas de falla y legibilidad de diagramas en GitHub. |
Un resultado satisfactorio de CAT-01 acredita integridad documental dentro de su alcance. La efectividad de un control en producción requiere su propia evaluación. [Ejecutar validaciones](../scripts-internos/README.md).
