# Profes: clasificación manual y reglas recuperadas

Corte: 2026-12-06. [Contrato](CONTEXT.md). Fuente principal: «Completar
personas_saberes_resumen» (`019ef299-1d36-7d32-9b4f-a85238b1293e`).

## Fuente y edición

La clasificación automática desde CV no produjo el resultado deseado. Después
de importar la clasificación de comisión, el usuario eliminó el Excel y definió
`clasificacion_saberes/output/personas_saberes.csv` como fuente manual. No volver
a inferir o reemplazar esa clasificación automáticamente desde títulos/CV.
No repetir saberes de una persona. Completar datos faltantes de las personas es
trabajo manual; no inventar grados o experiencia. Los CSV numerados preservan
sus códigos y formato.

## Asignación y gráficos: comprobado en scripts actuales

- `asignar_personas_cursos.py` lee personas, saberes, cursos-rasgos y plan.
  Conserva las asignaciones previas de personas fijas en `omitir`.
- HIP solo habilita FPH0108. MET es transversal opcional cuando hay otros
  saberes: laboratorios de circuitos quedan por CEE y Transductores/
  Instrumentación por IYT. El algoritmo actual exige todos los saberes efectivos;
  no interpretar la excepción MET como cobertura parcial arbitraria.
- Los porcentajes del gráfico se pesan por suma de créditos de los cursos
  asociados al saber, no por el número de saberes ni una puntuación automática
  del CV. Eso no equivale a dedicación contractual docente.
- Mostrar cursos debajo de saberes con formato `EE0207 - Estática (3 Cr. S2)`.
- Página final «Cursos sin asignar», sin nota adicional; deduplicar por código
  público EE, sin aparentar cursos distintos por prefijos internos AER/INS/SCF.
- Excluir allí CIB, inglés de CYD y FPH salvo administración de proyectos/
  introducción a la ingeniería. Excepciones explícitas: CYD0106, AUT0205,
  CYD0206 y electivas EE1103/EE1104. Los conteos históricos variaron durante
  las correcciones; no codificarlos como un resultado permanente.
- El verificador de baseline coteja plan, cursos-rasgos, áreas y saberes con
  CLIE. Conservar esa referencia hasta resolver si debe seguir siendo histórica.

El README de clasificación todavía describe un clasificador ausente y un criterio
antiguo de CV; el [contrato](CONTEXT.md) ya advierte esa diferencia. Para retomar
usar los scripts existentes y esta decisión manual, sin ejecutar un comando
documentado que no exista.

## Contratación para Transductores/Instrumentación

Hubo una consulta exploratoria sobre formación afín, experiencia en sensores,
adquisición, calibración y laboratorios. Fue una sugerencia del asistente, no un
perfil de contratación aprobado. Elaborar un perfil formal desde requisitos
institucionales vigentes si se retoma.

[Contexto de coordinación](../CHAT_CONTEXT.md). No se conservan transcripciones.

## Migración posterior autorizada por el usuario

El 7 de diciembre de 2026 el usuario pidió pasar toda la información de CV a JSON.
Las referencias a CSV numerados en esta nota son históricas: las fuentes actuales
son personas.json, personas/<CODIGO>.json y proyectos.json. Los acuerdos del
I semestre 2027 se mantienen en un único asignaciones_docentes.json, sin grupos,
y siguen en definición. La clasificación manual de saberes permanece independiente.
