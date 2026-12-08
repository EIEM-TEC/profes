"""One-time lossless conversion of CV records; older copies stay nonauthoritative."""
import argparse
import csv
import json
from pathlib import Path

from cv_data import TABLES, SOURCE_FILES, encode_record, write_json


def migrate(source, destination):
    source, destination = Path(source), Path(destination)
    def read(name):
        with (source / name).open(encoding='utf-8-sig', newline='') as stream:
            rows = list(csv.reader(stream))
        fields = rows[0]
        if name == '10_membresias.csv':
            # Two columns were both called codigo: faculty ID and membership ID.
            fields = fields[:-1] + ['codigo_membresia']
        if len(fields) != len(set(fields)):
            raise ValueError(f'Duplicate columns in {name}')
        return [dict(zip(fields, values)) for values in rows[1:]]
    people = {}
    for row in read('00_datos.csv'):
        code = row.pop('codigo')
        if code in people:
            raise ValueError(f'Duplicate faculty code {code}')
        people[code] = {'$schema': '../schemas/persona.schema.json', 'version': 1, 'codigo': code, 'datos': row}
        for key, (section, _) in TABLES.items():
            if key not in {'datos', 'proyectos_inv_ext'}:
                people[code][section] = []
        people[code]['ensenanza_previa'] = {'ensPriv': '', 'ensVirt': ''}
    projects = []
    for key, filename in SOURCE_FILES.items():
        if key == 'datos':
            continue
        section, fields = TABLES[key]
        for row in read(filename):
            codes = [c.strip() for c in row.pop('codigo').split(';') if c.strip()]
            if any(code not in people for code in codes):
                raise ValueError(f'Unknown faculty reference in {filename}')
            if not any(row.values()):
                continue  # Empty CSV placeholders become empty JSON lists.
            if key == 'proyectos_inv_ext':
                projects.append({'participantes': codes, **row})
            else:
                for code in codes:
                    people[code][section].append(encode_record(row))
    for row in read('datos.csv'):
        if row['codigo'] in people:
            # Unique teaching fields only; never overwrite current identity data.
            people[row['codigo']]['ensenanza_previa'] = {k: row.get(k, '') for k in ('ensPriv', 'ensVirt')}
    outputs = {destination / f'personas/{code}.json': p for code, p in people.items()}
    outputs[destination / 'personas.json'] = {'$schema': 'schemas/personas.schema.json', 'version': 1, 'personas': list(people)}
    outputs[destination / 'proyectos.json'] = {'$schema': 'schemas/proyectos.schema.json', 'version': 1, 'proyectos': projects}
    for filename in ('datos.csv', 'proyectos_inv_ext.csv', 'experiencia_enseñanza.csv'):
        outputs[destination / f'legacy/{Path(filename).stem}.json'] = {'estado': 'historico_no_autoritativo', 'origen': filename, 'registros': read(filename)}
    outputs[destination / 'outputs/tabla.json'] = {'estado': 'salida_previa_regenerable', 'registros': read('tabla.csv')}
    for path in outputs:
        if path.exists():
            raise FileExistsError(path)
    for path, data in outputs.items():
        write_json(path, data)
    return len(people)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    print(f'Converted {migrate(args.source, args.destination)} faculty CVs')
