# Profes - faculty records and derived products

One job: maintain faculty evidence and generate the selected faculty product.

## Inputs
- Reference for manual classification decisions: [CHAT_CONTEXT.md](CHAT_CONTEXT.md).
- Working for current teaching agreements: `asignaciones_docentes.json` (one
  current file; Git history preserves changes; no group counts).
- Working: personas.json, selected personas/<CODIGO>.json profiles, and
  proyectos.json for shared project evidence. schemas/ defines their structure.
  Numbered CSV masters were retired after the user-requested JSON migration.
- Reference: `README.md`, `process.py`, `yamls/0_create_CVs.py`, and the
  applicable templates in `classic/` or `markdown/`.
- Reference for coverage only: `verificar_plan_de_estudios.py` and
  `clasificacion_saberes/data/` (historical CLIE-based curricular copies).

Load only relevant faculty rows and evidence. Avoid loading all CVs or exposing
internal data in public course outputs.

## Process
1. Inspect the current diff. Edit the owning JSON profile rather than a generated CV.
2. For CV work, run `python validar_cv_json.py`, then `python generar_cvs.py`.
   It always regenerates YAML from JSON before RenderCV. Use `--output-dir` and
   `--yaml-dir` for isolated checks, then `python verificar_cvs.py` for rendering
   and content checks. Missing CV information remains explicitly pending.
3. Inspect the selected output paths before writing or merging PDFs.
4. For coverage work, establish whether its baseline is intentionally historical
   before running `python verificar_plan_de_estudios.py` or changing data sources.
5. Record product paths and source revision. Current course programs resolve
   names/titles from JSON profiles (or the derived public directory) and teams from
   `asignaciones_docentes.json`. They prefer the local sibling checkout or an
   explicit --profes-dir; standalone builds use published sources. Local edits
   are not publication. Programs do not export private profile fields or CVs.
6. Validate current agreements with `python verificar_asignaciones_docentes.py`;
   keep provisional status and the academic period explicit.

## Outputs
- Updated source records; selected YAML/CV or coverage outputs in their existing
  locations (`yamls/`, `CVs/`, `clasificacion_saberes/output/`).
- Any pending handoff to affected course-program generation.

## Check
A reviewer compares the selected product with the person's source evidence,
checks identity and attribution, reviews rendered CV pages when produced, and
records both the curricular baseline and downstream publication state.

## Known exceptions
- `CVs/0fusionar.py` hardcodes an old absolute folder. Inspect/correct its scope
  in a separate implementation task before using it; it is not a portable default.
- The classification README mentions `clasificar_profes_saberes.py`, absent
  from this checkout. Do not treat that documented command as implemented.
- Older root CSVs are retired. legacy/ contains nonauthoritative JSON evidence,
  including older conflicting profile/project copies; never import them silently.
- The manually maintained classification CSVs are separate from CV source data.
