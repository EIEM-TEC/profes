"""Check rendered CVs against generated YAML and render every page for review."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata

import fitz
from PIL import Image, ImageDraw
import yaml

from cv_data import CVData, ROOT, write_json


def normalized(value):
    text = unicodedata.normalize('NFKD', str(value)).encode('ascii', 'ignore').decode().casefold()
    return re.sub('[^a-z0-9]', '', text)


def verify(data_root=ROOT, cv_dir=None, yaml_dir=None, output_dir=None):
    data_root = Path(data_root)
    cv_dir = Path(cv_dir or data_root / 'CVs')
    yaml_dir = Path(yaml_dir or data_root / 'yamls')
    output_dir = Path(output_dir or data_root / 'outputs/cv-checks')
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for person in CVData(data_root).people():
        code = person['codigo']
        document = yaml.safe_load((yaml_dir / (code + '.yml')).read_text(encoding='utf-8'))
        cv = document['cv']
        filename = cv['name'].replace(' ', '_') + '_CV.pdf'
        path = cv_dir / filename
        if not path.exists():
            results.append({'codigo': code, 'filename': filename, 'issues': ['missing PDF']})
            continue
        pdf = fitz.open(path)
        texts = [page.get_text() for page in pdf]
        text = normalized('\n'.join(texts))
        issues, expected = [], []
        if normalized(person['datos']['nombre']) not in normalized(texts[0]):
            issues.append('name missing from first page')
        # Check substantive fields that the existing CV template actually includes.
        # Dates may be localized; their raw ISO spellings are not compared.
        for section, entries in cv.get('sections', {}).items():
            if normalized(section) not in text:
                issues.append('missing section: ' + section)
            for position, entry in enumerate(entries):
                for key in ('institution', 'area', 'degree', 'company', 'position', 'title', 'journal', 'name', 'bullet', 'details', 'summary'):
                    value = entry.get(key)
                    if value and len(normalized(value)) >= 5:
                        expected.append((f'{section}/{position}/{key}', value))
        missing = [label for label, value in expected if normalized(value) not in text]
        issues.extend('missing content: ' + label for label in missing)
        outside, replacements, blanks, images = [], [], [], []
        folder = output_dir / code
        folder.mkdir(exist_ok=True)
        for index, page in enumerate(pdf):
            if not texts[index].strip():
                blanks.append(index + 1)
            if '\ufffd' in texts[index]:
                replacements.append(index + 1)
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    for span in line['spans']:
                        x0, y0, x1, y1 = span['bbox']
                        if x0 < -2 or y0 < -2 or x1 > page.rect.width + 2 or y1 > page.rect.height + 2:
                            outside.append({'page': index + 1, 'bbox': [round(v, 2) for v in (x0, y0, x1, y1)]})
            png = folder / f'{index+1:02}.png'
            page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(png)
            image = Image.open(png).convert('RGB')
            image.thumbnail((320, 440))
            images.append(image.copy())
        if outside:
            issues.append('text outside page bounds')
        if blanks:
            issues.append('blank pages')
        if replacements:
            issues.append('replacement characters')
        canvas = Image.new('RGB', (340 * min(3, len(images)), 470 * ((len(images) + 2) // 3)), '#dddddd')
        draw = ImageDraw.Draw(canvas)
        for index, image in enumerate(images):
            x, y = (index % 3) * 340, (index // 3) * 470
            canvas.paste(image, (x, y))
            draw.text((x + 3, y + 445), f'{code} / {index+1}', fill='black')
        canvas.save(output_dir / (code + '-contact.png'))
        row = {'codigo': code, 'filename': filename, 'pages': len(pdf), 'checked_content_fields': len(expected),
               'issues': issues, 'outside_page_spans': outside, 'blank_pages': blanks,
               'replacement_character_pages': replacements, 'education_records_supplied': len(person['grados']),
               'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        results.append(row)
        print(f"{code}: {len(pdf)} pages, {len(issues)} review items", flush=True)
    report = {'source_format': 'JSON', 'results': results}
    write_json(output_dir / 'verification.json', report)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, default=ROOT)
    parser.add_argument('--cv-dir', type=Path)
    parser.add_argument('--yaml-dir', type=Path)
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    report = verify(args.data_root, args.cv_dir, args.yaml_dir, args.output_dir)
    raise SystemExit(1 if any(r['issues'] for r in report['results']) else 0)
