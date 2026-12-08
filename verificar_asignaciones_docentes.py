"""Validate the single current teaching-assignment JSON against faculty names."""
from datetime import date
import json
from pathlib import Path
import re
import unicodedata
from cv_data import CVData

ROOT = Path(__file__).resolve().parent


def normalized(value):
    return ' '.join(unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().casefold().split())


def validate(root=ROOT):
    root = Path(root)
    data = json.loads((root / 'asignaciones_docentes.json').read_text(encoding='utf-8'))
    names = {}
    for row in CVData(root).rows('datos'):
        names.setdefault(normalized(row['nombre']), []).append(row['codigo'])
    issues = []
    if set(data) != {'periodo', 'estado', 'actualizado', 'asignaciones'}:
        issues.append('Campos permitidos: periodo, estado, actualizado y asignaciones.')
    if not re.fullmatch(r'\d{4}-(I|II)', str(data.get('periodo', ''))):
        issues.append('Período inválido: use AAAA-I o AAAA-II.')
    if data.get('estado') not in {'en_definicion', 'confirmada'}:
        issues.append('Estado inválido.')
    try:
        date.fromisoformat(data.get('actualizado', ''))
    except (ValueError, TypeError):
        issues.append('Fecha actualizado inválida.')
    if not isinstance(data.get('asignaciones'), dict):
        return issues + ['asignaciones debe asociar códigos EE con listas de nombres completos.']
    for course, people in data['asignaciones'].items():
        if not re.fullmatch(r'EE\d{4}', course):
            issues.append(f'{course}: se requiere código EE oficial.')
        if not isinstance(people, list) or not people or not all(isinstance(p, str) and p.strip() for p in people):
            issues.append(f'{course}: se requiere una lista no vacía de nombres completos.')
            continue
        if len({normalized(p) for p in people}) != len(people):
            issues.append(f'{course}: persona repetida.')
        for person in people:
            if len(names.get(normalized(person), [])) != 1:
                issues.append(f'{course}: nombre no registrado o ambiguo: {person}')
    return issues


if __name__ == '__main__':
    issues = validate()
    if issues:
        raise SystemExit('\n'.join(issues))
    data = json.loads((ROOT / 'asignaciones_docentes.json').read_text(encoding='utf-8'))
    print(f"OK: {data['periodo']}, {data['estado']}, {len(data['asignaciones'])} cursos; sin datos de grupos.")
