"""Genera carpetas numeradas, tablas y el mini sitio desde _interno/osa-patrones.json.

Uso: python3 _interno/generar.py   (desde la raíz del repositorio)
"""
import json, os, glob, shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, '_interno', 'osa-patrones.json')
DOCS = os.path.join(RAIZ, 'docs')
ATRIB = 'https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md'
LICENCIA = 'Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](' + ATRIB + ').'

def mermaid(p):
    l = ['flowchart TD', f'  P["{p["id"]} · {p["titulo"]}"]']
    for i, a in enumerate(p['areas_clave']):
        l.append(f'  A{i}["{a["area"]}"]')
        l.append(f'  P --> A{i}')
        l.append(f'  A{i}_C["{"<br/>".join(a["controles"])}"]')
        l.append(f'  A{i} --> A{i}_C')
    return '\n'.join(l)

def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(texto)

def generar_carpetas(patrones):
    for p in patrones:
        base = os.path.join(RAIZ, p['carpeta'])
        for viejo in ['datos.json', 'arquitectura.md', 'ingenieria.md', 'diagrama.md']:
            ruta = os.path.join(base, viejo)
            if os.path.exists(ruta):
                os.remove(ruta)
        for sub in ['01-arquitectura', '02-ingenieria', '03-diagrama']:
            shutil.rmtree(os.path.join(base, sub), ignore_errors=True)
        ctrl = ', '.join(p['controles_nist'])
        arq = p['arquitectura']
        lineas = [
            f'# {p["id"]} · {p["titulo"]}', '', LICENCIA, '',
            f'**Estado OSA:** {p["estado_osa"]} · **Controles NIST únicos:** {p["controles_nist_unicos"]}', '',
            '## Diagrama de arquitectura', '', 'Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.', '',
            '```mermaid', arq['diagrama'], '```', '',
            '## Arquitectura', '', arq['resumen'], '',
            '### Componentes', ''] + [f'- {c}' for c in arq['componentes']] + [
            '', '### Decisiones de diseño', '', '| Decisión | Motivo |', '|---|---|'] + [
            f'| {d["decision"]} | {d["motivo"]} |' for d in arq['decisiones']] + [
            '', '### Alternativas evaluadas', ''] + sum([[
                f'#### {a["nombre"]} · {a["estado"]}', '',
                '**Pros:** ' + '; '.join(a['pros']) + '.', '',
                '**Contras:** ' + '; '.join(a['contras']) + '.', '',
                f'**Motivo:** {a["motivo"]}', ''] for a in arq['alternativas']], []) + [
            '## Ingeniería', '', 'Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.', '',
            '### Prerrequisitos', ''] + [f'- {x}' for x in p['ingenieria']['prerequisitos']] + [''] + sum([[
                f'### {i+1}. {st["titulo"]}', '', 'Pasos:', ''] + [f'- {d}' for d in st['detalle']] + [
                '', f'**Verificación:** {st["verificacion"]}', '', f'**Evidencia:** {st["evidencia"]}', ''] for i, st in enumerate(p['ingenieria']['pasos'])], []) + [
            '### Criterios de aceptación', ''] + [f'- {x}' for x in p['ingenieria']['criterios_aceptacion']] + ['',
            '', '## Mapa de áreas de control', '', 'Áreas clave del patrón en OSA y controles NIST asociados.', '',
            '```mermaid', mermaid(p), '```', '',
            f'Fuente: [sitio OSA]({p["fuentes"]["osa"]}) · [Atribución]({ATRIB})', '']
        escribir(os.path.join(base, 'README.md'), '\n'.join(lineas))

def generar_areas(patrones):
    nombres = {'CA-01': ('gobierno-riesgo-y-cumplimiento', 'Gobierno, riesgo y cumplimiento'),
               'CA-02': ('seguridad-humana-y-organizacional', 'Seguridad humana y organizacional'),
               'CA-03': ('cadena-de-suministro-y-terceros', 'Cadena de suministro y terceros'),
               'CA-09': ('cloud-y-plataformas', 'Cloud y plataformas'),
               'CA-10': ('ia-y-agentes', 'IA y agentes'),
               'CA-11': ('deteccion-y-operaciones-de-seguridad', 'Detección y operaciones de seguridad'),
               'CA-12': ('respuesta-a-incidentes-y-continuidad', 'Respuesta a incidentes y continuidad')}
    for ca, (slug, nombre) in nombres.items():
        grupo = [p for p in patrones if p['area'] == ca]
        carpeta = os.path.join(RAIZ, f'{ca}-{slug}')
        filas = [f'| [{p["id"]} · {p["titulo"]}]({os.path.basename(p["carpeta"])}/README.md) | {p["controles_nist_unicos"]} | {p["estado_osa"]} |' for p in grupo]
        lineas = [f'# {ca} · {nombre}', '', LICENCIA, '',
                  f'Área {ca} del catálogo OSA. Un documento por patrón, con diagrama de arquitectura, decisiones, alternativas, ingeniería y criterios.', '',
                  '| Patrón | Controles NIST únicos | Estado OSA |', '|---|---|---|'] + (filas or ['| Sin patrones en el repositorio | — | — |']) + ['']
        escribir(os.path.join(carpeta, 'README.md'), '\n'.join(lineas))

def generar_sitio(data):
    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(DOCS, 'patrones.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    html = '''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ATLAS · Patrones OSA</title>
<style>
:root{--bg:#f6f8fb;--fg:#0b1f33;--mut:#5b6b7c;--card:#fff;--acc:#0a6ebd;--line:#dde4ee}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]){--bg:#0d1620;--fg:#e6edf5;--mut:#9fb0c2;--card:#15222f;--acc:#4fb3ff;--line:#243444}}
:root[data-theme=dark]{--bg:#0d1620;--fg:#e6edf5;--mut:#9fb0c2;--card:#15222f;--acc:#4fb3ff;--line:#243444}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
header{padding:16px;border-bottom:1px solid var(--line);background:var(--card)}
header h1{margin:0;font-size:20px}header p{margin:4px 0 0;color:var(--mut);font-size:14px}
.wrap{display:grid;grid-template-columns:280px 1fr;min-height:calc(100vh - 80px)}
nav{border-right:1px solid var(--line);padding:12px;background:var(--card);overflow:auto}
nav input{width:100%;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);margin-bottom:8px}
nav h3{font-size:13px;color:var(--mut);margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em}
nav a{display:block;padding:6px 8px;border-radius:6px;color:var(--fg);text-decoration:none;font-size:14px}
nav a:hover,nav a.on{background:var(--bg);color:var(--acc)}
main{padding:24px;max-width:1280px;margin:0 auto;width:100%}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin-bottom:16px}
.tag{display:inline-block;font-size:12px;padding:2px 8px;border-radius:999px;background:var(--bg);color:var(--mut);border:1px solid var(--line);margin-right:6px}
h2{font-size:18px;margin:0 0 6px}h4{margin:14px 0 6px;font-size:14px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em}
ul,ol{margin:0;padding-left:20px}li{margin:4px 0}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid var(--line);padding:6px;text-align:left;vertical-align:top}
.mermaid{background:var(--bg);border-radius:8px;padding:12px;overflow:auto}
.mermaid svg{width:100%!important;max-width:none!important;height:auto!important;min-height:420px}
.paso{border-top:1px solid var(--line);padding-top:10px;margin-top:10px}
.hint{color:var(--mut);font-size:13px}
@media (max-width:760px){.wrap{grid-template-columns:1fr}nav{border-right:0;border-bottom:1px solid var(--line)}}
</style></head>
<body>
<header><h1>ATLAS · Patrones OSA</h1><p>Mini sitio generado desde <code>_interno/osa-patrones.json</code>. Base OSA, CC BY-SA 4.0.</p></header>
<div class="wrap">
<nav><input id="q" placeholder="Buscar patrón o control…" aria-label="Buscar"><div id="idx"></div></nav>
<main id="main"><p class="hint">Cargando…</p></main>
</div>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>
<script>
(async function(){
  const data = await (await fetch('patrones.json')).json();
  const pats = data.patrones;
  const idx = document.getElementById('idx');
  const main = document.getElementById('main');
  const q = document.getElementById('q');
  function grupos(){
    const m = {};
    pats.forEach(p => { (m[p.area] = m[p.area] || []).push(p); });
    return m;
  }
  function renderIdx(filtro){
    idx.innerHTML = '';
    const g = grupos();
    Object.keys(g).sort().forEach(area => {
      const items = g[area].filter(p => !filtro || (p.id+' '+p.titulo+' '+p.controles_nist.join(' ')).toLowerCase().includes(filtro));
      if(!items.length) return;
      const h = document.createElement('h3'); h.textContent = area; idx.appendChild(h);
      items.forEach(p => {
        const a = document.createElement('a'); a.href = '#'+p.id; a.textContent = p.id+' · '+p.titulo;
        a.dataset.id = p.id; idx.appendChild(a);
      });
    });
  }
  function texto(el, t){ el.textContent = t; return el; }
  function lista(tag, items){
    const l = document.createElement(tag);
    items.forEach(x => { const li = document.createElement('li'); li.textContent = x; l.appendChild(li); });
    return l;
  }
  async function mostrar(id){
    const p = pats.find(x => x.id === id) || pats[0];
    document.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', a.dataset.id === p.id));
    main.innerHTML = '';
    const c = document.createElement('div'); c.className = 'card';
    const h = document.createElement('h2'); h.textContent = p.id+' · '+p.titulo; c.appendChild(h);
    const tags = document.createElement('p');
    [p.area, 'Estado OSA: '+p.estado_osa, p.controles_nist_unicos+' controles NIST'].forEach(t => {
      const s = document.createElement('span'); s.className='tag'; s.textContent=t; tags.appendChild(s); });
    c.appendChild(tags);
    const r = document.createElement('p'); r.textContent = p.arquitectura.resumen; c.appendChild(r);
    main.appendChild(c);
    const a = document.createElement('div'); a.className='card';
    const ha = document.createElement('h4'); ha.textContent='01 · Arquitectura componentes y decisiones'; a.appendChild(ha);
    a.appendChild(lista('ul', p.arquitectura.componentes)); main.appendChild(a);
    const e = document.createElement('div'); e.className='card';
    const he = document.createElement('h4'); he.textContent='Ingeniería · implementación detallada'; e.appendChild(he);
    const ph = document.createElement('h4'); ph.textContent='Prerrequisitos'; e.appendChild(ph);
    e.appendChild(lista('ul', p.ingenieria.prerequisitos));
    p.ingenieria.pasos.forEach((st, i) => {
      const sub = document.createElement('div'); sub.className='paso';
      const sh = document.createElement('h3'); sh.textContent=(i+1)+'. '+st.titulo; sh.style.fontSize='15px'; sub.appendChild(sh);
      sub.appendChild(lista('ul', st.detalle));
      const v = document.createElement('p'); v.innerHTML=''; const vb=document.createElement('strong'); vb.textContent='Verificación: '; v.appendChild(vb); v.appendChild(document.createTextNode(st.verificacion)); sub.appendChild(v);
      const ev = document.createElement('p'); const eb=document.createElement('strong'); eb.textContent='Evidencia: '; ev.appendChild(eb); ev.appendChild(document.createTextNode(st.evidencia)); sub.appendChild(ev);
      e.appendChild(sub);
    });
    const hca = document.createElement('h4'); hca.textContent='Criterios de aceptación'; e.appendChild(hca);
    e.appendChild(lista('ul', p.ingenieria.criterios_aceptacion)); main.appendChild(e);
    const d = document.createElement('div'); d.className='card';
    const hd = document.createElement('h4'); hd.textContent='Diagrama de arquitectura'; d.appendChild(hd);
    const code = document.createElement('div'); code.className='mermaid';
    code.textContent = p.arquitectura.diagrama; d.appendChild(code); main.appendChild(d);
    const dd = document.createElement('div'); dd.className='card';
    const hdd = document.createElement('h4'); hdd.textContent='Decisiones de diseño'; dd.appendChild(hdd);
    const tdd = document.createElement('table');
    tdd.innerHTML = '<tr><th>Decisión</th><th>Motivo</th></tr>';
    p.arquitectura.decisiones.forEach(x => { const tr = document.createElement('tr');
      const c1 = document.createElement('td'); c1.textContent = x.decision;
      const c2 = document.createElement('td'); c2.textContent = x.motivo;
      tr.appendChild(c1); tr.appendChild(c2); tdd.appendChild(tr); });
    dd.appendChild(tdd); main.appendChild(dd);
    const al = document.createElement('div'); al.className='card';
    const hal = document.createElement('h4'); hal.textContent='Alternativas evaluadas'; al.appendChild(hal);
    p.arquitectura.alternativas.forEach(x => {
      const h3 = document.createElement('h3'); h3.textContent = x.nombre+' · '+x.estado; h3.style.fontSize='15px'; al.appendChild(h3);
      const pp = document.createElement('p'); pp.textContent = 'Pros: '+x.pros.join('; ')+'.'; al.appendChild(pp);
      const pc = document.createElement('p'); pc.textContent = 'Contras: '+x.contras.join('; ')+'.'; al.appendChild(pc);
      const pm = document.createElement('p'); pm.textContent = 'Motivo: '+x.motivo; al.appendChild(pm);
    });
    main.appendChild(al);
    const k = document.createElement('div'); k.className='card';
    const hk = document.createElement('h4'); hk.textContent='Áreas de control y controles NIST'; k.appendChild(hk);
    const t = document.createElement('table');
    t.innerHTML = '<tr><th>Área</th><th>Controles</th></tr>';
    p.areas_clave.forEach(x => { const tr = document.createElement('tr');
      const t1 = document.createElement('td'); t1.textContent = x.area;
      const t2 = document.createElement('td'); t2.textContent = x.controles.join(', ');
      tr.appendChild(t1); tr.appendChild(t2); t.appendChild(tr); });
    k.appendChild(t); main.appendChild(k);
    const f = document.createElement('p'); f.className='hint';
    f.textContent = 'Fuente: '+p.fuentes.osa+' · Licencia: '+p.licencia; main.appendChild(f);
    try { if (typeof mermaid === 'undefined') throw new Error('sin mermaid'); await mermaid.run({nodes:[code]}); } catch(err){ code.insertAdjacentText('beforebegin', 'Diagrama en texto (Mermaid no cargó): '); }
  }
  function mermaidCode(p){
    const l = ['flowchart TD', '  P["'+p.id+' · '+p.titulo.replace(/"/g,"'")+'"]'];
    p.areas_clave.forEach((a,i) => {
      l.push('  A'+i+'["'+a.area.replace(/"/g,"'")+'"]');
      l.push('  P --> A'+i);
      l.push('  A'+i+'_C["'+a.controles.join('<br/>')+'"]');
      l.push('  A'+i+' --> A'+i+'_C');
    });
    return l.join('\\n');
  }
  if (typeof mermaid !== 'undefined') { mermaid.initialize({startOnLoad:false, securityLevel:'strict', theme: matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'default'}); }
  q.addEventListener('input', () => renderIdx(q.value.trim().toLowerCase()));
  renderIdx('');
  window.addEventListener('hashchange', () => mostrar(location.hash.slice(1)));
  mostrar(location.hash.slice(1));
})();
</script>
</body></html>
'''
    with open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)

def main():
    data = json.load(open(DATOS, encoding='utf-8'))
    generar_carpetas(data['patrones'])
    generar_areas(data['patrones'])
    generar_sitio(data)
    print('generado:', len(data['patrones']), 'patrones')

if __name__ == '__main__':
    main()
