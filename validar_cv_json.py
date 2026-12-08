"""Validate the current CV JSONs; never import older duplicate data automatically."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator

from cv_data import CVData, ROOT


def validate(root=ROOT):
    root = Path(root)
    errors = []
    validators = {}
    for name in ('persona', 'personas', 'proyectos'):
        schema = json.loads((root / f'schemas/{name}.schema.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(schema)
    data = CVData(root)
    try:
        index = data.read('personas.json')
        projects = data.read('proyectos.json')
    except (OSError, ValueError) as exc:
        return [str(exc)]
    for name, value in [('personas', index), ('proyectos', projects)]:
        errors.extend(f'{name}/{e.json_path}: {e.message}' for e in validators[name].iter_errors(value))
    if errors:
        return errors
    codes = set(index['personas'])
    files = {p.stem for p in (root / 'personas').glob('*.json')}
    if codes != files:
        errors.append('El índice debe incluir exactamente los archivos de personas.')
    for code in index['personas']:
        try:
            person = data.read(f'personas/{code}.json')
        except (OSError, ValueError) as exc:
            errors.append(f'{code}: {exc}')
            continue
        errors.extend(f'{code}/{e.json_path}: {e.message}' for e in validators['persona'].iter_errors(person))
        if person.get('codigo') != code:
            errors.append(f'{code}: el código debe coincidir con el archivo.')
    for project in projects['proyectos']:
        for code in project['participantes']:
            if code not in codes:
                errors.append(f'Proyecto con participante desconocido: {code}')
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-directorio', action='store_true')
    args = parser.parse_args()
    issues = validate()
    if issues:
        raise SystemExit('\n'.join(issues))
    print('OK: perfiles CV, índice y proyectos compartidos en JSON.')
    if args.export_directorio:
        print(CVData().export_directory())
