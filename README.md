# Datos de CV y docencia de Ingeniería Electromecánica

## Fuentes JSON

- `personas.json`: índice de personas, con sus códigos estables.
- `personas/<CODIGO>.json`: datos y evidencia de CV de cada persona: perfil,
  grados, experiencia, idiomas, áreas de interés, cursos, publicaciones, carrera,
  habilidades, membresías, financiamiento, supervisión de TFG y premios.
- `proyectos.json`: proyectos compartidos y participantes, definidos una sola vez.
- `asignaciones_docentes.json`: único archivo de acuerdos docentes actuales;
  período `2027-I`, estado `en_definicion`, 11 cursos, sin datos de grupos.
- `schemas/`: contratos de estructura de los perfiles, índice y proyectos.
- `legacy/`: copias históricas no autoritativas; no se importan sobre datos actuales.

Los antiguos CSV de CV ya no son fuentes editables. La migración conservó los
registros con contenido y convirtió las filas vacías de plantilla en listas
vacías. Identificadores, teléfonos y fechas conservan sus cadenas originales,
sin inferir valores ni perder ceros iniciales. Los dos campos antes llamados
`codigo` en membresías ahora distinguen la persona de `codigo_membresia`.

Los nombres en los acuerdos son referencias legibles a los perfiles JSON.
Se actualiza el mismo archivo de acuerdos y Git/GitHub conserva su historial;
no se crean copias por semestre ni se atribuyen nombramientos a propuestas.

## Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Generar todos los CVs desde JSON

```powershell
python validar_cv_json.py --export-directorio
python verificar_asignaciones_docentes.py
python generar_cvs.py
python verificar_cvs.py
```

`generar_cvs.py` valida los perfiles, regenera los YAML y produce todos los PDF
con RenderCV. Mantiene los YAML en `yamls/` y los PDF en `CVs/`. Acepta
`--output-dir`, `--yaml-dir` y `--jobs` (1–4) para comprobar una salida aislada.
`verificar_cvs.py` compara contenido, comprueba límites de página y renderiza las
páginas para revisión; las imágenes quedan en `outputs/cv-checks/`.

Los perfiles sin secciones curriculares suministradas muestran **Información
curricular pendiente de completar**. No se inventan grados, experiencia ni
publicaciones. Generar un archivo no verifica sus credenciales ni lo publica.

Para generar únicamente los YAML:

```powershell
python process.py
```

El comando anterior `python yamls/0_create_CVs.py` sigue funcionando como alias
del generador completo desde JSON. `ordenar_json.py --check` comprueba el formato
sin cambiar datos ni orden de los registros; `ordenar_csvs.py` es un alias antiguo.
`crossref.py` lee y escribe publicaciones en JSON y solo consulta ORCID/Crossref
cuando se ejecuta explícitamente. No se ejecutó enriquecimiento durante la migración.

## Programas de curso y datos personales

`outputs/directorio_docente.json` es una salida mínima de nombres, títulos y
códigos, sin contactos ni datos privados de CV. Los generadores de `cursos` usan
los perfiles JSON del checkout local o ese directorio publicado cuando trabajan
sin el checkout de profes. Los equipos del período proceden de
`asignaciones_docentes.json`. Los demás equipos quedan como referencias pendientes
de confirmación; los cambios locales no son publicación.

Los CV completos contienen evidencia personal para revisión en este repositorio.
La publicación de CVs es una acción separada; los programas de curso solo muestran
nombres y títulos disponibles, sin exportar cédulas, contactos o CVs completos.

## Clasificación y evidencia histórica

La clasificación manual de saberes y las copias curriculares históricas de
`clasificacion_saberes/` conservan sus contratos y CSV independientes. No son
fuentes de CV y no se regeneran ni se rebasan con esta migración.
`verificar_plan_de_estudios.py` sigue verificando su baseline histórico de CLIE.

`CVs/0fusionar.py` todavía contiene una ruta absoluta antigua: no es el comando
normal de generación. No se ejecutó la fusión ni se modificó su alcance aquí.

## Comprobaciones

```powershell
python test_cv_json.py
python validar_cv_json.py
python verificar_asignaciones_docentes.py
```

## Autor

Juan J. Rojas — Escuela de Ingeniería Electromecánica, Instituto Tecnológico de Costa Rica.
