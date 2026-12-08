"""Derive teaching-experience figures from current JSON profiles."""
from datetime import date, datetime
from cv_data import CVData, ROOT, write_json


def generate():
    rows=[]
    for person in CVData().people():
        d=person['datos']; previous=person['ensenanza_previa']
        try:years=date.today().year-datetime.strptime(d['fechaCon'],'%d/%m/%Y').year
        except ValueError:years=None
        def number(value):
            try:return float(value)
            except (ValueError,TypeError):return None
        private,virtual=number(previous['ensPriv']),number(previous['ensVirt'])
        rows.append({'codigo':person['codigo'],'añosTEC':years,'añosTotal':years+private if years is not None and private is not None else None,'añosVirtual':virtual})
    target=ROOT/'outputs/experiencia_enseñanza.json';write_json(target,rows);return target


if __name__ == '__main__':
    print(generate())
