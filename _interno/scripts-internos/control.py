"""Controles documentales de ATLAS. Ejecutar con Python 3.10 o posterior."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
from expedientes import comprobar

ROOT = Path(__file__).resolve().parent.parent.parent

def read_json(path):
    return json.loads(path.read_text())

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True)

def validate(catalog):
    errors = []
    for page in ROOT.rglob('*.md'):
        for raw in re.findall(r'\[[^\]]*\]\(([^)]+)\)', page.read_text()):
            if raw.startswith(('https://', 'http://', '#')):
                continue
            target = (page.parent / raw.split('#')[0]).resolve()
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append(f'{page.relative_to(ROOT)}: enlace inválido {raw}')
    for key, entry in catalog.items():
        page = ROOT / entry['ruta']
        if not page.is_file():
            errors.append(f'{key}: falta target')
            continue
        content = page.read_text()
        for value in [f'id: {key}', f'version: "{entry["version"]}"', '¿', '## Verificación', *entry['criterios']]:
            if value not in content:
                errors.append(f'{key}: falta {value}')
        for source in entry.get('fuentes', []):
            if not (ROOT/source).is_file():
                errors.append(f'{key}: fuente ausente {source}')
        for dep in entry['depende_de']:
            other = catalog.get(dep['id'], {})
            if other.get('version') != dep['version'] or dep['criterio'] not in other.get('criterios', []):
                errors.append(f'{key}: dependencia sin resolver {dep}')
    for folder in ['implementaciones','gaps','transiciones','excepciones']:
        for file in (ROOT/'_interno/registros'/folder).glob('*.json'):
            try:
                record = read_json(file)
                if record['id'] != file.stem or not all(record.get(f) for f in ['alcance','arquitectura','version','criterio','fecha']):
                    raise ValueError('identidad o alcance incompletos')
                if record['arquitectura'] not in catalog:
                    raise ValueError('arquitectura desconocida')
                if record['version'] == catalog[record['arquitectura']]['version'] and record['criterio'] not in catalog[record['arquitectura']]['criterios']:
                    raise ValueError('criterio desconocido')
                errors.extend(f'{file}: {msg}' for msg in comprobar(ROOT, folder, record))
            except (KeyError, ValueError, TypeError) as err:
                errors.append(f'{file}: {err}')
    return errors

def relation_table(catalog):
    here=ROOT/'_interno/fundamentos'
    def link(key):
        path=ROOT/catalog[key]['ruta']
        title=next(line[2:] for line in path.read_text().splitlines() if line.startswith('# '))
        return f'[{title}]({os.path.relpath(path, here)})'
    lines=['# Relaciones entre arquitecturas','','| Arquitectura | Depende de | Utilizada por |','|---|---|---|']
    for key, entry in catalog.items():
        upstream=[dep['id'] for dep in entry['depende_de']]
        downstream=[k for k,e in catalog.items() if any(d['id']==key for d in e['depende_de'])]
        lines.append('| '+link(key)+' | '+(', '.join(map(link,upstream)) or '—')+' | '+(', '.join(map(link,downstream)) or '—')+' |')
    return '\n'.join(lines)+'\n'

def impact(catalog, base):
    files=set(git('diff','--name-only',base,'HEAD').splitlines())
    exists = subprocess.run(['git','cat-file','-e',base+':_interno/catalogo.json'],cwd=ROOT,capture_output=True).returncode==0
    previous=json.loads(git('show',base+':_interno/catalogo.json')) if exists else (json.loads(git('show',base+':catalogo.json')) if subprocess.run(['git','cat-file','-e',base+':catalogo.json'],cwd=ROOT,capture_output=True).returncode==0 else {})
    entries={**previous, **catalog}
    affected={key for key in entries if catalog.get(key)!=previous.get(key) or files.intersection(entries[key].get('fuentes', [])) or any(f.startswith(str(Path(entries[key]['ruta']).parent)+'/') for f in files)}
    directly_changed=sorted(affected)
    while True:
        before=len(affected)
        for source in [previous,catalog]:
            affected.update(k for k,e in source.items() if any(d['id'] in affected for d in e['depende_de']))
        if len(affected)==before:
            break
    records=[]
    for file in (ROOT/'_interno/registros').glob('*/*.json'):
        if read_json(file).get('arquitectura') in affected:
            records.append(str(file.relative_to(ROOT)))
    print(json.dumps({'cambio_directo':directly_changed,'revisar':sorted(affected),'registros_a_revisar':records},ensure_ascii=False,indent=2))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('accion',choices=['validar','indices','impacto'])
    parser.add_argument('--base')
    args=parser.parse_args()
    catalog=read_json(ROOT/'_interno/catalogo.json')
    table=ROOT/'_interno/fundamentos/relaciones.md'
    if args.accion=='indices':
        table.write_text(relation_table(catalog))
    elif args.accion=='impacto':
        if not args.base:
            parser.error('impacto requiere --base')
        impact(catalog,args.base)
    else:
        errors=validate(catalog)
        if not errors and table.read_text()!=relation_table(catalog):
            errors.append('Regenerar índice de relaciones')
        if errors:
            raise SystemExit('\n'.join(errors))
        print(f'{len(catalog)} arquitecturas verificadas; enlaces, criterios e índice consistentes.')
if __name__=='__main__':
    main()
