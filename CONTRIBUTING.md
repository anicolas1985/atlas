# Cómo contribuir

1. Trabajá en una rama y abrí un PR contra `main`.
2. Antes de pedir revisión, ejecutá desde la raíz:
   ```bash
   python3 .atlas/feature-02/f02.py audit
   python3 .atlas/feature-02/f02.py refresh --apply   # regenera derivados
   ```
   Si tocás un patrón, corré también su `pruebas/test_politica.py`.
3. Tres niveles de afirmación, con distinto respaldo:
   - **Recomendación:** requiere fundamento y fuente aplicable.
   - **Requisito vinculante:** debe remitir a una política o baseline aprobado.
   - **Validación operativa:** debe referenciar evidencia del entorno y su criterio de aceptación; sin eso queda «propuesto / no ejecutada».
4. No edites a mano los derivados (`Explorar/Por-ID.md`, HTML, Parquet): se regeneran.
5. El CI (`ATLAS F02 - Integrity`) debe pasar. Ver el [manual de Feature 02](.atlas/feature-02/README.md).
