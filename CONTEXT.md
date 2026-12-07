# Profes - faculty records and derived products

One job: maintain faculty evidence and generate the selected faculty product.

## Inputs
- Reference for manual classification decisions: [CHAT_CONTEXT.md](CHAT_CONTEXT.md).
- Working: the relevant numbered source CSVs, starting with `00_datos.csv`
  and `01_grados.csv`; `process.py` names the complete CV input list.
- Reference: `README.md`, `process.py`, `yamls/0_create_CVs.py`, and the
  applicable templates in `classic/` or `markdown/`.
- Reference for coverage only: `verificar_plan_de_estudios.py` and
  `clasificacion_saberes/data/` (historical CLIE-based curricular copies).

Load only relevant faculty rows and evidence. Avoid loading all CVs or exposing
internal data in public course outputs.

## Process
1. Inspect the current diff. Edit the owning CSV rather than a generated CV.
2. For CV work, run `python process.py` from this repository root, then follow
   `python yamls/0_create_CVs.py` after checking its selected inputs.
3. Inspect the selected output paths before writing or merging PDFs.
4. For coverage work, establish whether its baseline is intentionally historical
   before running `python verificar_plan_de_estudios.py` or changing data sources.
5. Record product paths and source revision. Course program generators consume
   published `00_datos.csv` / `01_grados.csv`; local edits are not publication.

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
- Do not flatten or reorganize numbered CSVs: existing code reads those names.
