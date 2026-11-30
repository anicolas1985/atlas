# Scripts internos de control
## ¿Cómo valido el catálogo antes de un PR?
Desde la raíz:
```bash
python3 scripts-internos/control.py indices
python3 scripts-internos/control.py validar
python3 scripts-internos/control.py impacto --base origin/main
```
El primer comando actualiza la navegación inversa. La validación comprueba enlaces locales, identificación, versión, criterios, dependencias y registros. Impacto compara los commits indicados y recorre dependencias transitivas; informa candidatos para revisión técnica. El workflow de GitHub ejecuta el control en push y PR con permisos de lectura y sin acciones JavaScript.
