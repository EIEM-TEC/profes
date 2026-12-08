# Profes - agent routing

Faculty records, CV generation, and teaching-coverage evidence.

- Read [CONTEXT.md](CONTEXT.md) for authoritative inputs, workflow, and checks.
- Read [README.md](README.md) for setup and documented commands.
- Consult scripts before running them: some documentation describes paths absent
  from this checkout. The contract names known exceptions.
- Preserve existing local data edits. Treat person-level evidence as restricted
  until its permitted audience is established; public CV exports are deliberate.
- Current CV sources are JSON: personas.json, personas/*.json and proyectos.json.
  Current teaching agreements live in the single asignaciones_docentes.json.
  Do not restore retired CSV masters or import legacy JSON over current profiles.
- Keep generated CVs/YAML in CVs/ and yamls/. Historical curriculum and manual
  classification CSVs retain their separate ownership and baselines.
