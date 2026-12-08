"""Format current CV JSONs without changing records or array order."""
import argparse
import json
from cv_data import ROOT
from validar_cv_json import validate

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', '--dry-run', action='store_true')
    args = parser.parse_args()
    errors = validate()
    if errors:
        raise SystemExit('\n'.join(errors))
    paths = [ROOT/'personas.json', ROOT/'proyectos.json', ROOT/'asignaciones_docentes.json', *sorted((ROOT/'personas').glob('*.json'))]
    changed = []
    for path in paths:
        text = json.dumps(json.loads(path.read_text(encoding='utf-8')), ensure_ascii=False, indent=2) + '\n'
        if text != path.read_text(encoding='utf-8'):
            changed.append(path.name)
            if not args.check:
                path.write_text(text, encoding='utf-8')
    if changed and args.check:
        raise SystemExit('Formatting differs: ' + ', '.join(changed))
    print('JSON format: OK')

if __name__ == '__main__':
    main()
