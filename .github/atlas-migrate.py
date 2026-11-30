import json, re, os, shutil, subprocess
from pathlib import Path, PurePosixPath
from collections import defaultdict

ROWS=json.loads("[[\"identidad-y-autenticacion\",\"Identidad y autenticación\",\"CA-04\",\"SP-010, SP-032, SP-033, SP-044\",\"Establecer identidades de personas y cargas, sesiones y recuperación de autenticadores.\",\"Persona o carga|Proveedor de identidad|Validación de token|Aplicación\",\"¿Quién se autentica y con qué identidad?|¿Qué nivel de autenticación exige la operación?|¿Cómo se recupera una cuenta sin degradar confianza?|¿Cómo se valida emisor, audiencia y vigencia?|¿Cómo se revocan sesiones y separan ambientes?\",\"Probar token alterado, expirado y de otro ambiente; recuperación y revocación.\",\"OIDC, SAML, WebAuthn e identidad de workloads: verificar claims, fronteras y revocación.\",\"No confiar en un token solo porque su firma es válida.\"],[\"autorizacion-y-accesos\",\"Autorización y accesos\",\"CA-04\",\"SP-037, SP-010, SP-044, SP-029\",\"Decidir y aplicar permisos sobre recursos, servicios y cuentas privilegiadas.\",\"Sujeto|Punto de aplicación|Motor de políticas|Recurso\",\"¿Quién decide el permiso y dónde se aplica?|¿El recurso pertenece al titular autorizado?|¿Qué permisos son permanentes y cuáles JIT?|¿Cómo se impide el escalamiento horizontal y vertical?|¿Cómo se revoca y audita un acceso?\",\"Probar acceso cruzado, permiso vencido y revocación.\",\"RBAC/ABAC, PAM/JIT y autorización por recurso: verificar permisos efectivos, duración y auditoría.\",\"No delegar la autorización exclusivamente al frontend o gateway.\"],[\"secretos-y-variables\",\"Secretos y variables\",\"CA-04, CA-09\",\"SP-037, SP-028, SP-011\",\"Separar configuración no sensible de credenciales y entregar secretos por identidad y ambiente.\",\"Carga autorizada|Identidad de workload|Gestor de secretos|Servicio destino\",\"¿Qué valor es secreto y quién lo consume?|¿Cómo se evita exponerlo en Git o logs?|¿Cómo se limita el acceso por ambiente?|¿Cómo se rota sin interrupción?|¿Qué ocurre si falla el gestor o se compromete una credencial?\",\"Probar consumidor permitido y denegado, rotación y ausencia de valores en logs.\",\"Gestor de secretos, referencias en pipeline y configuración separada; verificar acceso, rotación y recuperación.\",\"No guardar secretos en variables de configuración compartidas.\"],[\"criptografia-y-certificados\",\"Criptografía y certificados\",\"CA-04, CA-08\",\"SP-020, SP-039, SP-040\",\"Proteger datos y comunicaciones mediante claves custodiadas y certificados con ciclo de vida.\",\"Consumidor|Servicio criptográfico|Custodia de claves|Verificador\",\"¿Qué propiedad debe aportar la criptografía?|¿Quién puede usar o exportar claves?|¿Cómo se emiten, renuevan y revocan certificados?|¿Qué protocolos y algoritmos son admisibles?|¿Cómo se migra ante compromiso u obsolescencia?\",\"Verificar uso y exportación de claves, cadena de confianza, expiración y revocación.\",\"KMS/HSM, PKI, inventario y automatización de certificados; ensayar renovación.\",\"No diseñar algoritmos criptográficos propios ni omitir validación de certificados.\"],[\"aplicaciones-y-productos\",\"Aplicaciones y productos digitales\",\"CA-07\",\"SP-012, SP-008, SP-028\",\"Preservar intención, autorización, integridad y estado de las operaciones digitales.\",\"Cliente no confiable|Backend|Validación y autorización|Estado persistente\",\"¿Qué decide el servidor y qué presenta el cliente?|¿Cómo se vincula intención a operación?|¿Cómo se evita ejecutar dos veces?|¿Qué entradas y salidas se validan?|¿Cómo se recupera una operación interrumpida?\",\"Probar manipulación de entrada, concurrencia, reintentos y recursos ajenos.\",\"Validación server-side, idempotencia y pruebas negativas; elegir bibliotecas compatibles.\",\"No confiar en controles que solo existen en el cliente.\"],[\"apis-e-integraciones\",\"APIs e integraciones\",\"CA-07, CA-03\",\"SP-030, SP-004, SP-005, SP-019\",\"Exponer y consumir servicios y mensajes con fronteras explícitas de confianza.\",\"Consumidor|Gateway o broker|Servicio y autorización|Datos o tercero\",\"¿Quién puede invocar cada operación?|¿Qué se valida en gateway y qué en servicio?|¿Cómo se autentican terceros y mensajes?|¿Cómo se limita volumen y abuso?|¿Cómo se versionan contratos y gestionan errores?\",\"Probar contrato inválido, acceso a otro objeto, rate limit y mensaje duplicado.\",\"Gateway, OpenAPI y mensajería autenticada; verificar controles de backend.\",\"No asumir que autenticar al consumidor autoriza todos los objetos.\"],[\"devsecops-y-git\",\"DevSecOps y Git\",\"CA-03, CA-07\",\"SP-028, SP-012, SP-042\",\"Preservar integridad del cambio y del artefacto desplegado.\",\"Repositorio Git|Pipeline y pruebas|Registro de artefactos|Despliegue verificado\",\"¿Quién modifica código y pipeline?|¿Qué gates son exigibles?|¿Cómo se inventarían dependencias y vulnerabilidades?|¿Cómo se acredita procedencia y firma?|¿Coincide el digest evaluado con el desplegado?\",\"Probar cambio no autorizado, gate fallido y artefacto sustituido.\",\"SAST, SCA, detección de secretos, SBOM y firma; versionar reglas y promoción.\",\"No reconstruir un artefacto distinto después de aprobarlo.\"],[\"contenedores-y-kubernetes\",\"Contenedores y Kubernetes\",\"CA-09\",\"SP-011, SP-002, SP-028\",\"Aislar cargas, minimizar privilegios y proteger plano de control.\",\"Imagen verificada|Admisión y políticas|Pod aislado|Recurso autorizado\",\"¿Qué imagen y digest se ejecutan?|¿Qué privilegios necesita la carga?|¿Cómo se aíslan namespaces y redes?|¿Quién administra el plano de control?|¿Cómo se contienen cargas comprometidas?\",\"Probar rechazo de imagen no admitida, pod privilegiado y flujo no autorizado.\",\"Admisión, RBAC, NetworkPolicy y seguridad de imágenes; comprobar soporte del CNI.\",\"No asumir que namespace equivale a frontera de seguridad completa.\"],[\"cloud-e-infraestructura\",\"Cloud e infraestructura\",\"CA-09, CA-06\",\"SP-011, SP-002, SP-029\",\"Separar cuentas y ambientes mediante guardrails y auditoría.\",\"Identidad operativa|Plano de gobierno|Cuenta o ambiente|Carga y telemetría\",\"¿Qué fronteras de cuenta existen?|¿Quién modifica guardrails?|¿Qué recursos pueden exponerse?|¿Cómo se registra administración?|¿Cómo se detecta y corrige drift?\",\"Probar acción denegada por guardrail, aislamiento y disponibilidad de auditoría.\",\"IaC, políticas organizacionales y logging centralizado; verificar alcance de guardrails.\",\"No confundir configuración declarada con protección efectiva.\"],[\"redes-y-comunicaciones\",\"Redes y comunicaciones\",\"CA-06\",\"SP-016, SP-017, SP-029, SP-015\",\"Autorizar flujos entre zonas y controlar exposición y egreso.\",\"Origen|Control de red|Zona destino|Telemetría\",\"¿Qué flujos se necesitan y quién los autoriza?|¿Dónde se aplica segmentación?|¿Cómo se controla salida a terceros?|¿Qué tráfico requiere cifrado?|¿Hay caminos alternativos?\",\"Probar caminos permitidos y denegados desde orígenes representativos.\",\"Segmentación, firewall, conectividad privada y egreso; verificar rutas efectivas.\",\"No confiar en una red interna por su ubicación.\"],[\"proteccion-de-datos\",\"Protección de datos\",\"CA-08\",\"SP-013, SP-019, SP-039\",\"Minimizar exposición y controlar intercambio, retención y eliminación.\",\"Origen|Clasificación y minimización|Destino autorizado|Retención o eliminación\",\"¿Qué datos se tratan y para qué?|¿Cuál es su clasificación?|¿Quién accede o exporta?|¿Qué datos se usan fuera de producción?|¿Cómo se prueba retención y eliminación?\",\"Probar acceso indebido, exportación no autorizada y eliminación.\",\"Enmascaramiento, cifrado, DLP y control de exportación; comprobar resultados.\",\"No copiar información productiva a pruebas sin tratamiento y autorización.\"],[\"fraude-digital\",\"Fraude digital\",\"CA-04, CA-05, CA-07\",\"SP-032, SP-033, SP-050 (borrador), SP-048 (borrador)\",\"Vincular señales, autenticación e intención para prevenir abuso.\",\"Operación|Señales de riesgo|Decisión permitir desafiar bloquear|Ejecución condicionada\",\"¿Qué operación se evalúa?|¿Qué señales son confiables o manipulables?|¿Cuándo corresponde un challenge?|¿Cómo se liga aprobación a operación?|¿Cómo se mide fraude residual y fricción?\",\"Probar señal ausente, decisión vencida y cambio de operación.\",\"Motor de riesgo, señales de dispositivo y challenges; probar degradación segura.\",\"No tratar una señal de dispositivo como prueba absoluta de identidad.\"],[\"inteligencia-artificial\",\"Inteligencia artificial\",\"CA-10\",\"SP-027, SP-045, SP-047, SP-048 (borrador)\",\"Acotar datos, herramientas y acciones de modelos y agentes.\",\"Usuario|Orquestador con políticas|Modelo y herramientas acotadas|Salida y auditoría\",\"¿Qué datos pueden llegar al modelo?|¿Qué instrucciones provienen de contenido no confiable?|¿Qué permisos tienen las herramientas?|¿Qué acciones requieren aprobación humana?|¿Cómo se evalúan fuga, abuso y cambios del modelo?\",\"Probar inyección de instrucciones, acceso fuera de alcance y acción no autorizada.\",\"Gateway de IA, herramientas aisladas y autorización por operación; evaluar adversarialmente.\",\"No usar instrucciones del modelo como única frontera de autorización.\"],[\"monitoreo-y-deteccion\",\"Monitoreo y detección\",\"CA-11\",\"SP-025, SP-031, SP-038, SP-046\",\"Recolectar y correlacionar eventos con cobertura e integridad.\",\"Fuente de eventos|Transporte autenticado|SIEM y correlación|Analista y respuesta\",\"¿Qué eventos permiten detectar la amenaza?|¿Qué fuentes y relojes son confiables?|¿Cómo se detecta pérdida de telemetría?|¿Qué retención y acceso corresponden?|¿Cómo se prueba una detección?\",\"Generar evento, interrumpir fuente, comprobar alerta y reconstrucción temporal.\",\"Ingesta central, reglas versionadas y pruebas de detección.\",\"No confundir fuente conectada con detección comprobada.\"],[\"contencion-y-recuperacion\",\"Contención y recuperación\",\"CA-12, CA-13\",\"SP-034, SP-036\",\"Limitar propagación y restaurar desde un estado confiable.\",\"Incidente|Contención selectiva|Restauración verificada|Reingreso controlado\",\"¿Qué se aísla y con qué impacto?|¿Qué evidencia se preserva?|¿Cómo se identifica estado confiable?|¿Cómo se verifica integridad y reconciliación?|¿Quién autoriza retorno?\",\"Ejercitar aislamiento, restauración, reconciliación y reingreso.\",\"Playbooks, backups y recuperación aislada; ensayar RTO/RPO acordados.\",\"No reincorporar una carga solo porque vuelve a responder.\"]]")

ROOT=Path.cwd()
OLD={
'autorizacion-y-acceso-privilegiado':'autorizacion-y-accesos',
'contencion-y-recuperacion':'contencion-y-recuperacion',
'criptografia-claves-y-secretos':'criptografia-y-certificados',
'deteccion-y-trazabilidad':'monitoreo-y-deteccion',
'exposicion-segura-de-apis-e-integraciones':'apis-e-integraciones',
'identidad-y-autenticacion':'identidad-y-autenticacion',
'integridad-del-software-y-cadena-de-suministro':'devsecops-y-git',
'proteccion-de-datos':'proteccion-de-datos',
'proteccion-de-plataformas-y-cargas-de-trabajo':'cloud-e-infraestructura',
'proteccion-frente-al-abuso-y-fraude-digital':'fraude-digital',
'segmentacion-y-comunicaciones-seguras':'redes-y-comunicaciones',
'seguridad-de-productos-digitales':'aplicaciones-y-productos'}
def dest(p):
    a=p.split('/')
    if p in ('README.md','.gitignore') or p.startswith('.github/'): return p
    if a[0]!='dominios': return '_interno/'+p
    d=OLD[a[1]]; s=a[2:]
    if a[1]=='criptografia-claves-y-secretos' and ((len(s)>1 and 'gestion-de-secretos' in s[1]) or s[0] in ('patrones','criterios-compartidos')): d='secretos-y-variables'
    if a[1]=='proteccion-de-plataformas-y-cargas-de-trabajo':
        if (len(s)>1 and 'configuracion-y-variables' in s[1]) or s[0] in ('patrones','criterios-compartidos'): d='secretos-y-variables'
        elif len(s)>1 and re.search('contenedores|kubernetes',s[1]): d='contenedores-y-kubernetes'
    if s==['README.md']: return d+'/fundamentos/contexto-previo.md'
    if s[0]=='arquitecturas-de-referencia': s[0]='arquitecturas'
    if s[0]=='criterios-compartidos': s[0]='controles'
    return '/'.join([d]+s)
def rel(a,b): return os.path.relpath(b, os.path.dirname(a) or '.')
def norm(a,b): return os.path.normpath(os.path.join(os.path.dirname(a),b))
files=subprocess.check_output(['git','ls-files','-z']).decode().strip('\0').split('\0')
mapping={p:dest(p) for p in files}
assert len(set(mapping.values()))==len(mapping),'Colisión de rutas'
original={p:Path(p).read_bytes() for p in files}
out={}
def rewrite(c,old,new):
    def sub(m):
        raw=m[2]
        if raw.startswith(('http://','https://','#','mailto:')): return m[0]
        path,sep,anchor=raw.partition('#')
        t=norm(old,path)
        target=mapping.get(t) or mapping.get(t+'/README.md')
        return m[1]+rel(new,target)+sep+anchor+m[3] if target else m[0]
    return re.sub(r'(\[[^\]]*\]\()([^)\n]+)(\))',sub,c)
for p,c in original.items():
    n=mapping[p]
    out[n]=rewrite(c.decode(),p,n).encode() if p.endswith('.md') else c
def put(p,c): out[p]=c.encode()
def get(p): return out[p].decode()
def title(p): return next((l[2:] for l in get(p).splitlines() if l.startswith('# ')),p)
def links(ps,frompath): return '\n'.join(f'- [{title(p)}]({rel(frompath,p)})' for p in sorted(ps))
cat=json.loads(original['catalogo.json'])
for e in cat.values():
    e['ruta']=dest(e['ruta']); e['fuentes']=[dest(p) for p in e['fuentes']]
put('_interno/catalogo.json',json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
table='_interno/fundamentos/relaciones.md'
def link(k): 
    p=cat[k]['ruta']; return f'[{title(p)}]({rel(table,p)})'
lines=['# Relaciones entre arquitecturas','','| Arquitectura | Depende de | Utilizada por |','|---|---|---|']
for k,e in cat.items():
    upstream=[d['id'] for d in e['depende_de']]
    downstream=[x for x,o in cat.items() if any(d['id']==k for d in o['depende_de'])]
    lines.append('| '+link(k)+' | '+(', '.join(map(link,upstream)) or '—')+' | '+(', '.join(map(link,downstream)) or '—')+' |')
put(table,'\n'.join(lines)+'\n')
p='_interno/scripts-internos/control.py'
c=get(p).replace('parent.parent\n','parent.parent.parent\n').replace("ROOT/'registros'","ROOT/'_interno/registros'").replace("ROOT/'fundamentos'","ROOT/'_interno/fundamentos'").replace("ROOT/'catalogo.json'","ROOT/'_interno/catalogo.json'").replace("ROOT/'fundamentos/relaciones.md'","ROOT/'_interno/fundamentos/relaciones.md'").replace("base+':catalogo.json'","base+':_interno/catalogo.json'")
c=c.replace("previous=json.loads(git('show',base+':_interno/catalogo.json')) if exists else {}", "previous=json.loads(git('show',base+':_interno/catalogo.json')) if exists else (json.loads(git('show',base+':catalogo.json')) if subprocess.run(['git','cat-file','-e',base+':catalogo.json'],cwd=ROOT,capture_output=True).returncode==0 else {})")
put(p,c)
p='_interno/scripts-internos/expedientes.py'; put(p,get(p).replace("root/'registros'","root/'_interno/registros'"))
def diagram(st):
    nodes=st.split('|')
    return '~~~mermaid\nflowchart LR\n'+'\n'.join(f'    N{i}["{x}"]' for i,x in enumerate(nodes))+'\n    '+' --> '.join(f'N{i}' for i in range(len(nodes)))+'\n~~~\n'
for id,name,ca,sp,desc,steps,questions,checks,eng,anti in ROWS:
    root=id+'/README.md'
    arch=[e['ruta'] for e in cat.values() if e['ruta'].startswith(id+'/')]
    q=id+'/preguntas-rectoras.md'; f=id+'/fundamentos/README.md'; ctl=id+'/controles/README.md'; en=id+'/ingenierias/README.md'; refs=id+'/referencias/README.md'; pat=id+'/patrones/README.md'; ar=id+'/arquitecturas/README.md'
    dg=diagram(steps).replace('~~~','\x60\x60\x60')
    put(q,f'# Preguntas rectoras: {name}\n\nResponder por solución y ambiente; registrar decisión, responsable, evidencia y pendientes. Una respuesta desconocida no equivale a cumplimiento.\n\n'+'\n'.join('- '+x for x in questions.split('|'))+'\n- ¿Qué dependencia de otro dominio condiciona la decisión y quién mantiene el control?\n\n[Volver al dominio](README.md)\n')
    prior=id+'/fundamentos/contexto-previo.md'
    put(f,f'# Fundamentos: {name}\n\n{desc}\n\nVista conceptual de referencia, no inventario de producción.\n\n{dg}\n'+('[Contexto anterior](contexto-previo.md)\n\n' if prior in out else '')+'[Preguntas rectoras](../preguntas-rectoras.md) · [Referencias](../referencias/README.md)\n')
    put(ctl,f'# Controles y validaciones: {name}\n\n**Criterios de revisión propuestos, no normativa aprobada.** {checks}\n\nRegistrar alcance, versión, ambiente, entrada, resultado esperado y observado, evidencia y límites. Distinguir control heredado de implementación local.\n\n'+links([p for p in out if p.startswith(id+'/controles/')],ctl)+'\n\n[Arquitecturas](../arquitecturas/README.md) · [Registros de evidencia](../../_interno/registros/README.md)\n')
    put(en,f'# Ingenierías: {name}\n\n{eng}\n\n**Estado:** guía de implementación; no acredita un paquete corporativo distribuible. Cada artefacto que se publique debe identificar versión exacta, responsable, compatibilidad, instrucciones, pruebas y límites.\n\n[Diseño](../arquitecturas/README.md) · [Criterios de distribución](../../_interno/ingenierias/README.md)\n')
    put(refs,f'# Referencias: {name}\n\nCapacidades OSA relacionadas: {ca}. Patrones: {sp}. Correspondencia temática, no equivalencia ni cumplimiento certificado.\n\n- [Modelo de capacidades OSA](https://www.opensecurityarchitecture.org/foundations/capability-model/)\n- [Catálogo de patrones OSA](https://www.opensecurityarchitecture.org/patterns/)\n- [Catálogo de controles OSA](https://www.opensecurityarchitecture.org/controls/)\n- [Normativa y fuentes internas](../../_interno/marcos-y-fuentes/README.md)\n\nOSA publica bajo CC BY-SA 4.0. Estas síntesis y diagramas locales son originales; los patrones en borrador no son referencias consolidadas.\n')
    put(pat,f'# Patrones: {name}\n\n{desc}\n\n**Antipatrón:** {anti}\n\nReferencias OSA: {sp}. Consultar [catálogo original](https://www.opensecurityarchitecture.org/patterns/).\n\n'+links([p for p in out if p.startswith(id+'/patrones/')],pat)+'\n\n[Fundamentos](../fundamentos/README.md) · [Validación](../controles/README.md)\n')
    put(ar,f'# Arquitecturas: {name}\n\n'+(links(arch,ar) if arch else f'## Referencia conceptual propuesta\n\n{desc}\n\n{dg}\nNo existe aún ficha corporativa versionada en el catálogo; no equivale a aprobación.')+'\n\n[Preguntas rectoras](../preguntas-rectoras.md) · [Controles](../controles/README.md)\n')
    related=[r for r in ROWS if r[0]!=id and set(r[2].split(', '))&set(ca.split(', '))]
    extras=links([p for p in out if p.startswith(id+'/perfiles/')],root)
    sources=sorted({s for e in cat.values() if e['ruta'].startswith(id+'/') for s in e['fuentes'] if '/marcos-y-fuentes/' in s})
    if sources: put(refs,get(refs)+'\n## Fuentes vinculadas a las fichas existentes\n\n'+links(sources,refs)+'\n')
    put(root,f'# {name}\n\n{desc}\n\n[Volver a ATLAS](../README.md)\n\n{dg}\n## Encontrá lo que necesitás\n\n| Necesidad | Acceso |\n|---|---|\n| Diseñar o revisar | [Arquitecturas](arquitecturas/README.md) |\n| Elegir una solución recurrente | [Patrones](patrones/README.md) |\n| Implementar o integrar | [Ingenierías](ingenierias/README.md) |\n| Verificar y aportar evidencia | [Controles y validaciones](controles/README.md) |\n| Entender el alcance | [Fundamentos](fundamentos/README.md) |\n| Consultar fuentes y normativa | [Referencias](referencias/README.md) |\n| Evaluar una solución | [Preguntas rectoras](preguntas-rectoras.md) |\n\n## Arquitecturas disponibles\n\n'+(links(arch,root) if arch else '[Vista conceptual y estado](arquitecturas/README.md)')+'\n\n'+('## Perfiles\n\n'+extras+'\n\n' if extras else '')+'## Dominios relacionados\n\n'+('\n'.join(f'- [{r[1]}](../{r[0]}/README.md)' for r in related) if related else '- [Todos los dominios](../README.md)')+'\n')
put('README.md','# ATLAS\n\n*Advanced Technical Library for Architecture and Security*\n\nBiblioteca de arquitectura e ingeniería de seguridad. Elegí el tema; cada dominio contiene diseños, patrones, ingenierías, controles, fuentes y preguntas rectoras. Las propuestas no equivalen a aprobación ni implementación.\n\n## Explorá por tema\n\n| Dominio | Qué resuelve |\n|---|---|\n'+'\n'.join(f'| [{r[1]}]({r[0]}/README.md) | {r[4]} |' for r in ROWS)+'\n\n## Accesos rápidos\n\n- [¿Dónde guardo una API key?](secretos-y-variables/arquitecturas/gestion-de-secretos-para-aplicaciones/README.md)\n- [¿Cómo publico una API?](apis-e-integraciones/arquitecturas/publicacion-de-apis-mediante-gateway/README.md)\n- [¿Cómo obtengo acceso privilegiado temporal?](autorizacion-y-accesos/arquitecturas/acceso-privilegiado-temporal/README.md)\n- [¿Cómo protejo un pipeline?](devsecops-y-git/arquitecturas/entrega-segura-desde-el-cambio-hasta-produccion/README.md)\n\n[Administración y trazabilidad](_interno/README.md)\n')
put('_interno/README.md','# Administración de ATLAS\n\n- [Índice OSA](arquitecturas/README.md)\n- [Fuentes y normativa](marcos-y-fuentes/README.md)\n- [Registros](registros/README.md)\n- [Criterios y dependencias](fundamentos/README.md)\n- [Controles internos](controles-internos/README.md)\n- [Scripts](scripts-internos/README.md)\n- [Distribución de ingenierías](ingenierias/README.md)\n- [Volver a ATLAS](../README.md)\n')
# Preserve original root introduction in the internal area (with its original links rewritten).
put('_interno/portada-anterior.md',rewrite(original['README.md'].decode(),'README.md','_interno/portada-anterior.md'))
# Check that every original file has a mapped successor; retain original architecture IDs and criteria.
assert all(p in out for p in mapping.values())
assert len(cat)==len(json.loads(original['catalogo.json']))
for p in files:
    if mapping[p]!=p: Path(p).unlink()
for p,c in out.items():
    path=Path(p); path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(c)
for p in sorted(ROOT.rglob('*'),key=lambda x:len(x.parts),reverse=True):
    if '.git' not in p.parts and p.is_dir():
        try: p.rmdir()
        except OSError: pass
subprocess.run(['python3','_interno/scripts-internos/control.py','validar'],check=True)
assert all((Path(r[0])/'preguntas-rectoras.md').is_file() for r in ROWS)
print(f'MIGRACION VALIDADA: {len(ROWS)} dominios, {len(cat)} arquitecturas previas, {len(out)} archivos')
