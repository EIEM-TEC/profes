---
type: change
status: complete-local
stage: 04-reconcile
approval: user-authorized-json-migration-and-regeneration
---

# CVs en JSON y acuerdos docentes actuales

## Alcance y autorización

El usuario pidió consolidar sus equipos docentes en profes, omitir cantidades de
grupos, usar un solo archivo actual con historial Git/GitHub, identificar el
período I semestre 2027 y conservar las asignaciones en definición. Luego pidió
migrar toda la información de CV a JSON y regenerar y revisar todos los CV.

## Fuentes y conservación

58 perfiles en personas/<CODIGO>.json, índice personas.json y proyectos
compartidos en proyectos.json reemplazan los CSV fuente. Se conservan todos los
registros con contenido de las 15 tablas activas/suplementarias. Las filas de
plantilla vacías se representan como listas vacías. Los valores originales de
identificadores, fechas y teléfonos no se infieren ni se convierten a números.

La tabla de membresías tenía dos columnas llamadas codigo: se preservaron tanto
el código de persona como codigo_membresia, sin perder su asociación. Los proyectos
compartidos tienen una sola definición. Los CSV alternativos antiguos tenían
valores distintos y una referencia CPS no resuelta: se conservaron como JSON
histórico no autoritativo en legacy, sin sobreescribir las identidades actuales.
Solo los campos únicos ensPriv/ensVirt del archivo alternativo se conservaron
como enseñanza previa. La tabla derivada anterior queda en outputs/tabla.json.

Los 19 CSV de raíz se retiraron después de comprobar sus hashes y la equivalencia.
Las tablas manuales de clasificación y el baseline histórico de CLIE no son datos
fuente de CV y se mantuvieron sin cambios. ORCID/Crossref no se consultó ni se
actualizaron hechos bibliográficos durante la migración.

## Acuerdos docentes

asignaciones_docentes.json contiene únicamente el período, estado, fecha y las
listas de nombres por código EE: 11 cursos, 23 personas, 32 relaciones, sin grupos.
Los nombres completos se resolvieron contra los perfiles existentes, sin inventar
identidades, títulos ni contactos. Una nueva versión modifica el mismo archivo;
el historial Git/GitHub conserva el cambio. No equivale a un nombramiento aprobado.

## Productos y verificaciones

Los 58 YAML generados desde JSON fueron idénticos en contenido a la salida del
pipeline CSV antes de añadir un aviso explícito a 18 perfiles sin secciones de CV.
Se regeneraron después los 58 CV PDF con RenderCV 2.8 y sus YAML en sus hogares
habituales. Todos los PDF se renderizaron, se compararon con los campos incluidos
por la plantilla y se revisaron sus límites; también se inspeccionaron visualmente
las hojas de contacto de las 80 páginas. No se inventó información para completar
los 18 perfiles pendientes: ahora muestran un aviso legible.

Las salidas anteriores se respaldaron fuera del repositorio antes de reemplazarlas.
Los hashes, comparación de tablas, perfiles pendientes y resultados están en
verification.json. Los PNG de diagnóstico permanecen locales; los informes no
copian los campos privados del CV como valores de revisión.

## Consumidores y entrega

process.py, el generador RenderCV, la tabla derivada, el cálculo de experiencia,
el refresco bibliográfico y la consulta de nombres de clasificación leen JSON.
Los aliases antiguos se conservan sin volver a crear CSV fuente. generar_cvs.py
regenera YAML antes de PDF para impedir una compilación desde YAML obsoleto.

cursos resuelve equipos actuales desde el archivo de acuerdos y nombres/títulos
desde los perfiles JSON locales; sin el checkout local usa el directorio mínimo
JSON publicado. Los códigos docentes de los JSON de curso son listas de referencia,
no asignaciones del período. La sección Persona docente muestra período y estado;
los otros cursos permanecen explícitamente como referencia. No se exportan CV,
contactos ni identificadores privados a programas de curso.

Los 81 programas de curso se actualizaron con nombres y estado de equipo docente;
la construcción en lote y revisión de 491 páginas se registró en cursos. Un build
real de EE0305 desde los perfiles JSON confirma el consumidor actualizado.
No se alteró la II parte local de repositorios docentes ni se sincronizó base.

Estado: edición y regeneración locales; sin commit, publicación ni aprobación
institucional de los acuerdos. Los 18 CV pendientes requieren datos del usuario.
