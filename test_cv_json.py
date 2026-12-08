"""CV JSON integrity, shared-data and privacy-boundary checks."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from cv_data import CVData, ROOT, write_json, unique_keys
from validar_cv_json import validate


class CVChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('personas.json', 'proyectos.json'):
            shutil.copy(ROOT / name, self.root / name)
        for folder in ('personas', 'schemas'):
            shutil.copytree(ROOT / folder, self.root / folder)

    def test_all_current_profiles_validate(self):
        self.assertEqual(validate(self.root), [])
        data = CVData(self.root)
        self.assertEqual(len(data.people()), len(data.read('personas.json')['personas']))
        self.assertFalse(list(self.root.glob('*.csv')))

    def test_missing_name_and_unknown_project_participant_fail(self):
        data = CVData(self.root)
        person = data.people()[0]
        person['datos'].pop('nombre')
        write_json(self.root / f"personas/{person['codigo']}.json", person)
        self.assertTrue(any('nombre' in error for error in validate(self.root)))
        projects = data.read('proyectos.json')
        projects['proyectos'][0]['participantes'].append('ZZZ9')
        write_json(self.root / 'proyectos.json', projects)
        self.assertTrue(any('desconocido' in error for error in validate(self.root)))

    def test_public_course_directory_excludes_private_cv_fields(self):
        data = CVData(self.root)
        doc = json.loads(data.export_directory().read_text(encoding='utf-8'))
        self.assertTrue(doc['personas'])
        self.assertTrue(all(set(person) == {'codigo', 'nombre', 'titulo'} for person in doc['personas']))
        self.assertTrue(doc['source_sha256'])

    def test_shared_projects_are_defined_once(self):
        data = CVData(self.root)
        projects = data.read('proyectos.json')['proyectos']
        self.assertTrue(any(len(p['participantes']) > 1 for p in projects))
        self.assertEqual(len(data.rows('proyectos_inv_ext')), len(projects))
        self.assertTrue(all('proyectos' not in person for person in data.people()))

    def test_publication_refresh_writes_json_and_preserves_other_sections(self):
        data = CVData(self.root)
        before = {p['codigo']: p for p in data.people()}
        code = next(iter(before))
        data.replace_table('publicaciones', [{'codigo': code, 'titulo': 'Test publication', 'autores': 'Author One;Author Two', 'año': '2027'}])
        after = {p['codigo']: p for p in data.people()}
        for key in before:
            old, new = before[key].copy(), after[key].copy()
            old.pop('publicaciones');new.pop('publicaciones')
            self.assertEqual(old, new)
        self.assertEqual(after[code]['publicaciones'][0]['autores'], ['Author One', 'Author Two'])
        self.assertFalse(list(self.root.glob('*.csv')))

    def test_membership_code_is_distinct_from_faculty_identity(self):
        rows = CVData(self.root).rows('membresias')
        self.assertTrue(rows)
        self.assertTrue(all('codigo' in row and 'codigo_membresia' in row for row in rows))
        self.assertTrue(all(row['codigo'] in {p.stem for p in (self.root/'personas').glob('*.json')} for row in rows))

    def test_duplicate_json_fields_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON field'):
            json.loads('{"nombre":"One","nombre":"Two"}', object_pairs_hook=unique_keys)


if __name__ == '__main__':
    unittest.main()
