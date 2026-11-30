"""Validación de expedientes documentales. Sin decisiones automáticas de riesgo."""
from datetime import date
from pathlib import Path
import json
import re

TRANSICIONES = {
    'inicio': {'solicitada'},
    'solicitada': {'en-evaluacion','cerrada'},
    'en-evaluacion': {'autorizada','rechazada','cerrada'},
    'autorizada': {'vencida','cerrada'},
    'rechazada': {'cerrada'},
    'vencida': {'cerrada'},
    'cerrada': set(),
}
def comprobar(root, folder, record):
    errors = []
    required = {
        'implementaciones': ['metodo','evidencia','resultado','limites'],
        'gaps': ['implementacion','observacion','evidencia','condicion_de_cierre'],
        'transiciones': ['gap','garantia','estados_admitidos','avance','reversion','salida'],
        'excepciones': ['gap','solicitante','motivo','historial','estado'],
    }[folder]
    for field in required:
        if not record.get(field):
            errors.append('falta '+field)
    if errors:
        return errors
    date.fromisoformat(record['fecha'])
    if folder!='implementaciones':
        field, related = ('implementacion','implementaciones') if folder=='gaps' else ('gap','gaps')
        identifier=record[field]
        if not isinstance(identifier,str) or not re.fullmatch(r'[A-Za-z0-9_-]+',identifier):
            return ['identificador de registro relacionado inválido']
        other=root/'_interno/registros'/related/(identifier+'.json')
        if not other.is_file():
            return ['registro relacionado inexistente: '+identifier]
        linked=json.loads(other.read_text())
        for f in ('arquitectura','version','criterio','alcance'):
            if record[f]!=linked.get(f):
                errors.append('alcance o criterio distinto en '+field+': '+f)
    if folder=='excepciones':
        last='inicio'
        last_date=date.min
        for event in record['historial']:
            state=event['estado']
            timestamp=date.fromisoformat(event['fecha'])
            if state not in TRANSICIONES.get(last,set()) or timestamp<last_date:
                errors.append('transición o fecha inválida: '+str(state))
            if not event.get('actor') or not event.get('referencia'):
                errors.append('evento sin actor o respaldo')
            if state=='autorizada':
                if not all(record.get(f) for f in ('decisor','decision_formal','condiciones','vigencia')):
                    errors.append('autorización sin términos')
                elif date.fromisoformat(record['vigencia'])<timestamp:
                    errors.append('vigencia anterior a la decisión')
            last,last_date=state,timestamp
        if last!=record['estado']:
            errors.append('estado e historial inconsistentes')
    return errors
