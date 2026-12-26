# Tanda 3 de la ola 10, dominio 08 Protección de Datos: Separación de roles de administración y uso, Bóveda reversible con permiso de destokenización y Roles separados y consultas parametrizadas (v2)

El commit 9f168a1 responde a los cinco hallazgos de la v1: devuelve el registro «should» a las cláusulas de PCI y de OWASP, redacta PCI 2.2 como nota condicional, quita la fila duplicada de F02 en Bases de Datos, declara el límite de V07 y reescribe la mitigación de F06. Releí el suplemento PCI (PDF completo) y las hojas de OWASP Database Security, Cryptographic Storage y Query Parameterization, y comparé cada «debería» con el «should» de la fuente. Con Python 3.11 las pruebas pasan (63, 76 y 60), `f02.py audit` da `gap_count` 97 sin errores estructurales ni enlaces sin resolver, y `build_oscal.py`, `build_diagramas.py` y `build_pruebas.py --check` dan 0 desactualizados. README, `arquitectura.json` y `parametros.json` coinciden entre sí en los tres patrones.

Watch for: (1) el README de Bases de Datos conserva en la tabla de parámetros la frase «la credencial de administración solo la usa el servicio de migraciones», más fuerte que la mitigación de F06 ya corregida (confirmado, no bloquea); (2) la fila de F04 que absorbió a la de F02 nombra «credenciales o tokens» en la amenaza pero la mitigación y el caso V04 cubren también «valores sensibles» (confirmado, no bloquea).

**Verdict**: APPROVED

## High-level view

Los cinco hallazgos de la v1 quedaron resueltos o justificados. Las cláusulas de PCI 2.1.2, 2.3.3 y la segunda frase de 2.1.1, y las dos de OWASP Database Security, pasan a «debería», y coinciden con «should» en el texto de las fuentes. «No debe ser computacionalmente factible» de 2.1.1 se conserva porque la fuente dice «must not».

El README de Tokenización presenta PCI 2.2 como nota condicional, igual que `parametros.json`. En Bases de Datos queda una sola fila de datos sensibles en el registro, en F04, con el parámetro y el caso V04 intactos. V07 no cambió: el límite se declaró en el README y en `parametros.json`, y la mitigación de F06 ya no promete lo que V07 no prueba.

Quedan dos desajustes menores de redacción que no alteran el rigor ni las decisiones aceptadas: la tabla de parámetros y el texto de la amenaza de F04, descritos abajo.

<details>
<summary>Issues (2)</summary>

1. **Frase de F06 sin ajustar en la tabla de parámetros (confirmado, no bloquea)** - el README de Bases de Datos (línea 434) sigue diciendo «la credencial de administración solo la usa el servicio de migraciones» para «Credencial propia por servicio y rol». Alinearla con la mitigación nueva («la presenta solo desde el servicio de migraciones; dónde se guarda y quién puede leerla queda manual»).
2. **Amenaza de F04 más angosta que su mitigación (confirmado, no bloquea)** - la amenaza dice «El registro guarda credenciales o tokens» y la mitigación «Excluir credenciales, tokens y valores sensibles». Ampliar la amenaza a «o valores sensibles» para que la fila absorbida de F02 siga visible.

</details>

<details>
<summary>Details</summary>

## Resolución de los cinco hallazgos de la v1

Modales. Contra el PDF del suplemento: 2.1.2 dice «should be restricted», 2.3.3 «should be sufficient to detect and alert», y 2.1.1 «must not be computationally feasible» seguido de «should not allow the ability to predict». Las cláusulas quedaron como «debería quedar restringido», «debería ser suficiente» y, para la segunda frase de 2.1.1, «como recomendación, ... no debería permitir», con la primera frase en «no debe». OWASP Database Security dice «should be: protected with strong and unique passwords» y «should not be the owner of the database»; ambas pasan a «deberían» y «no debería». Las dos cláusulas de OWASP que siguen en «deben» son imperativos de la fuente: la hoja de parametrización dice «ensure that query parameterization is done server-side» y la de almacenamiento criptográfico dice «important that these are generated securely», así que no hay degradación. No quedan «debe/deben» sobre un «should» en los tres patrones. Resuelto, y ATLAS.html regenerado no contiene ya las frases antiguas.

PCI 2.2. El texto de la fuente es una nota condicional («in order to minimize the presence of cardholder data ... the merchant would not need or have the ability to retrieve the PAN»). El README de Tokenización ahora dice «como nota condicional, que para minimizar la presencia del dato el comerciante no necesitaría ni tendría la capacidad». Resuelto.

Fila duplicada. Se quitó la de F02 en `arquitectura.json` y en el README (12 filas en ambos, 4+1+1+1+2+1+2 por flujo en el JSON). El README explica la baja, la etiqueta STRIDE de F02 quedó solo con el servidor falso y ninguna cifra de «13 filas» sobrevive en el patrón. V04 sigue cubierto por la fila de F04. Resuelto.

V07 y F06. El límite se declaró en la viñeta «Ejecución» del README y en la nota de `parametros.json` («una credencial de base real es portadora ... esta prueba no cubre la credencial robada»), que es la primera opción que ofrecía la v1. La mitigación de F06 pasó a describir una credencial de administración distinta que el rol presenta solo desde el servicio de migraciones, con el almacenamiento como práctica manual. Justificado y resuelto en la fila.

## Desajustes de redacción que quedan en Bases de Datos

La tabla de parámetros del README conserva, para «Credencial propia por servicio y rol», la frase «la credencial de administración solo la usa el servicio de migraciones». Es la formulación que la v1 señaló como más fuerte de lo que V07 prueba; en la mitigación de F06 ya se corrigió, pero aquí no. No cambia el contrato ni los casos, y el límite está declarado en la viñeta de ejecución.

La amenaza de F04 dice «credenciales o tokens», mientras la mitigación y el parámetro «Datos excluidos del registro» incluyen valores sensibles. Al fusionar la fila de F02 la amenaza quedó angosta. La cobertura de V04 no cambia.

</details>

<details>
<summary>Archivos cambiados</summary>

Diff completo: `git diff 8552564` en la rama `ola-08-datos`. El commit 9f168a1 toca siete archivos.

- `Seguridad de Bases de Datos/Patrones/Roles separados y consultas parametrizadas/`: README (fila F02 fuera, mitigación de F06, nota de V07, etiquetas), `arquitectura.json` (fila F02 fuera, mitigación de F06), `casos.json` (límite de V07), `parametros.json` (dos cláusulas de OWASP en «debería»).
- `Tokenización/Patrones/Bóveda reversible con permiso de destokenización/`: README (PCI 2.1.1, 2.1.2, 2.2 y 2.3.3), `parametros.json` (mismas cláusulas).
- `Explorar/ATLAS.html`: regenerado.

</details>
