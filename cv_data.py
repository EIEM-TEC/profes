"""Authoritative JSON faculty CVs and tabular views for existing generators."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = {
    'datos': ('datos', 'codigo nombre cedula titulo telefono correo oficina escuela sede orcid tipoNom fechaCon colegio idCol incCol'),
    'grados': ('grados', 'codigo grado campo institucion pais año'),
    'experiencia_industria': ('experiencia_industria', 'codigo empresa puesto inicio fin descripcion'),
    'idiomas': ('idiomas', 'codigo idioma detalle'),
    'areas_interes': ('areas_interes', 'codigo area'),
    'cursos': ('cursos', 'codigo codCurso curso'),
    'publicaciones': ('publicaciones', 'codigo titulo revista tipo autores año mes dia doi fuente'),
    'carrera': ('carrera', 'codigo categoria fecha'),
    'proyectos_inv_ext': ('proyectos', 'codigo numProy proyecto inicio fin tipo nombre'),
    'habilidades': ('habilidades', 'codigo habilidad'),
    'membresias': ('membresias', 'codigo abreviación nombre codigo_membresia'),
    'publicaciones_descartadas': ('publicaciones_descartadas', 'codigo titulo motivo'),
    'financiamiento': ('financiamiento', 'codigo conicitActual conicitTotal agenciasActual agenciasTotal contratosActual contratosTotal otrosActual otrosTotal'),
    'supervision_tfg': ('supervision_tfg', 'codigo licReciente licTotal licDesarrollo mscReciente mscTotal mscDesarrollo phdReciente phdTotal phdDesarrollo'),
    'premios': ('premios', 'codigo premios homenajes info'),
}
SOURCE_FILES = {
    'datos': '00_datos.csv', 'grados': '01_grados.csv', 'experiencia_industria': '02_experiencia_industria.csv',
    'idiomas': '03_idiomas.csv', 'areas_interes': '04_areas_interes.csv', 'cursos': '05_cursos.csv',
    'publicaciones': '06_publicaciones.csv', 'carrera': '07_carrera.csv', 'proyectos_inv_ext': '08_proyectos_inv_ext.csv',
    'habilidades': '09_habilidades.csv', 'membresias': '10_membresias.csv',
    'publicaciones_descartadas': '05_publicaciones_descartadas.csv', 'financiamiento': 'financiamiento.csv',
    'supervision_tfg': 'supervision_tfg.csv', 'premios': 'premios.csv',
}


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON field: {key}')
        result[key] = value
    return result


def table_name(name):
    name = Path(name).stem
    return next((k for k, filename in SOURCE_FILES.items() if Path(filename).stem == name), name)


def encode_record(row):
    return {k: v.split(';') if k == 'autores' and v else [] if k == 'autores' else v for k, v in row.items()}


def decode_record(row):
    return {k: ';'.join(v) if isinstance(v, list) else v for k, v in row.items()}


class CVData:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.used = {}

    def read(self, relative):
        raw = (self.root / relative).read_bytes()
        self.used[relative] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw, object_pairs_hook=unique_keys)

    def people(self):
        return [self.read(f'personas/{code}.json') for code in self.read('personas.json')['personas']]

    def rows(self, name):
        name = table_name(name)
        section, columns = TABLES[name]
        if name == 'proyectos_inv_ext':
            return [{'codigo': ';'.join(r['participantes']), **{k: v for k, v in r.items() if k != 'participantes'}}
                    for r in self.read('proyectos.json')['proyectos']]
        result = []
        for person in self.people():
            entries = [person['datos']] if name == 'datos' else person[section]
            result.extend({'codigo': person['codigo'], **decode_record(row)} for row in entries)
        return result

    def dataframe(self, name):
        import pandas as pd
        name = table_name(name)
        return pd.DataFrame(self.rows(name), columns=TABLES[name][1].split(), dtype=str).fillna('')

    def replace_table(self, name, rows):
        """For explicit bibliographic refreshes; updates JSON, never source CSV."""
        name = table_name(name)
        if name not in {'publicaciones', 'publicaciones_descartadas'}:
            raise ValueError('Bulk replacement is supported only for publication refreshes')
        section, fields = TABLES[name]
        people = {p['codigo']: p for p in self.people()}
        for p in people.values():
            p[section] = []
        for record in rows:
            code = record['codigo']
            if code not in people:
                raise ValueError(f'Unknown faculty code: {code}')
            values = {k: '' if record.get(k) is None else str(record.get(k, '')) for k in fields.split() if k != 'codigo'}
            people[code][section].append(encode_record(values))
        for code, person in people.items():
            write_json(self.root / f'personas/{code}.json', person)

    def export_directory(self):
        # Safe derived directory for course programs: no identity/contact/CV fields.
        people = [{'codigo': p['codigo'], 'nombre': p['datos']['nombre'], 'titulo': p['datos']['titulo']} for p in self.people()]
        target = self.root / 'outputs/directorio_docente.json'
        write_json(target, {'version': 1, 'personas': people, 'source_sha256': self.used})
        return target


def read_table(name, root=ROOT):
    return CVData(root).dataframe(name)
