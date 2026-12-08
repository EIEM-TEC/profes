"""Generate all CVs directly from validated JSON, using RenderCV for PDFs."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import time

import yaml

from cv_data import CVData, ROOT, write_json
from validar_cv_json import validate


def build(data_root=ROOT, output_dir=None, yaml_dir=None, jobs=4):
    data_root = Path(data_root).resolve()
    output_dir = Path(output_dir or data_root / 'CVs').resolve()
    yaml_dir = Path(yaml_dir or data_root / 'yamls').resolve()
    issues = validate(data_root)
    if issues:
        raise ValueError('\n'.join(issues))
    output_dir.mkdir(parents=True, exist_ok=True)
    yaml_dir.mkdir(parents=True, exist_ok=True)
    state_dir = data_root / 'outputs' if output_dir == data_root / 'CVs' else output_dir.parent
    logs = state_dir / 'cv-build-logs'
    logs.mkdir(parents=True, exist_ok=True)
    # Rebuild YAML every time: the PDF command never relies on stale CSV/YAML data.
    with (logs / 'yaml-generation.log').open('wb') as stream:
        subprocess.run([sys.executable, str(ROOT / 'process.py'), '--data-root', str(data_root),
                        '--output-dir', str(yaml_dir)], check=True, stdout=stream, stderr=subprocess.STDOUT)
    source = CVData(data_root)
    codes = [p['codigo'] for p in source.people()]
    source.read('proyectos.json')
    paths, cv_names = {}, {}
    for code in codes:
        document = yaml.safe_load((yaml_dir / (code + '.yml')).read_text(encoding='utf-8'))
        name = document['cv']['name'].replace(' ', '_') + '_CV.pdf'
        if name in cv_names:
            raise ValueError(f'Duplicate CV filename for {code} and {cv_names[name]}')
        cv_names[name] = code
        paths[code] = output_dir / name

    def render(code):
        started = time.monotonic()
        target = paths[code]
        with (logs / (code + '.log')).open('wb') as stream:
            result = subprocess.run([sys.executable, '-m', 'rendercv', 'render', str(yaml_dir / (code + '.yml')),
                                     '--output-folder', str(output_dir), '--pdf-path', str(target), '--quiet'],
                                    stdout=stream, stderr=subprocess.STDOUT)
        return {'codigo': code, 'filename': target.name, 'success': result.returncode == 0 and target.exists(),
                'exit_code': result.returncode, 'seconds': round(time.monotonic() - started, 2),
                'sha256': hashlib.sha256(target.read_bytes()).hexdigest() if result.returncode == 0 and target.exists() else None}

    results = []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        tasks = {pool.submit(render, code): code for code in codes}
        for task in as_completed(tasks):
            row = task.result()
            results.append(row)
            print(f"{len(results)}/{len(codes)} {row['codigo']}: {'OK' if row['success'] else 'ERROR'}", flush=True)
    report = {'source_format': 'JSON', 'rendercv_version': version('rendercv'), 'source_sha256': source.used,
              'results': sorted(results, key=lambda row: row['codigo'])}
    write_json(state_dir / 'cv-build.json', report)
    if not all(row['success'] for row in results):
        raise RuntimeError(f'CV generation failed; inspect {logs}')
    # Remove only intermediates for this build, leaving unrelated files untouched.
    for target in paths.values():
        typst = target.with_suffix('.typ')
        if typst.exists():
            typst.unlink()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, default=ROOT)
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--yaml-dir', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 5), default=4)
    args = parser.parse_args()
    build(args.data_root, args.output_dir, args.yaml_dir, args.jobs)


if __name__ == '__main__':
    main()
