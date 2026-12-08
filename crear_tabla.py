import pandas as pd
from datetime import datetime
from pathlib import Path
import json
from cv_data import read_table, ROOT

today = pd.to_datetime(datetime.today().date())

datos = read_table("datos")
grados = read_table("grados")
publicaciones = read_table("publicaciones")
proyectos = read_table("proyectos_inv_ext")
carrera = read_table("carrera")


tabla = datos[["codigo","nombre","cedula","correo","fechaCon"]].copy()
tabla["orden"] = tabla["codigo"].str.slice(1,3)
tabla = tabla.sort_values(by="orden").drop(columns="orden").reset_index(drop=True)

jerarquia = {
    "Especialización": 1,
    "Bachillerato": 2,
    "Licenciatura": 3,
    "Maestría": 4,
    "Doctorado": 5
}

grados["jerarquia"] = grados["grado"].map(jerarquia)
df_max = grados.loc[grados[grados["jerarquia"].notna()].groupby("codigo")["jerarquia"].idxmax()]
tabla["grado"] = tabla["codigo"].map(df_max.set_index("codigo")["grado"])

tabla["fechaCon"] = pd.to_datetime(tabla["fechaCon"], format="%d/%m/%Y", errors="coerce")
tabla["expUniv"] = (today - tabla["fechaCon"]).dt.days // 365
tabla.drop(columns="fechaCon",inplace=True)

publicaciones["año"] = pd.to_numeric(publicaciones["año"], errors="coerce")
publicacionsU5A = publicaciones[publicaciones["año"] >= (datetime.now().year - 5)]
pubpp = publicacionsU5A["codigo"].value_counts().reset_index()
pubpp.columns = ["codigo", "pub5a"]

tabla = tabla.merge(pubpp, on="codigo", how="left")
tabla["pub5a"] = tabla["pub5a"].fillna(0).astype(int)

proyectos["codigo"] = proyectos["codigo"].str.split(";",expand=False)
proyectos = proyectos.explode("codigo")
proyectos["fin"] = pd.to_datetime(proyectos["fin"], format="%d/%m/%Y", errors="coerce")
print(proyectos.head(35))
proyectosU5A = proyectos[proyectos["fin"].dt.year >= (datetime.now().year - 5)]
propp = proyectosU5A["codigo"].value_counts().reset_index()
propp.columns = ["codigo", "pro5a"]


tabla = tabla.merge(propp, on="codigo", how="left")
tabla["pro5a"] = tabla["pro5a"].fillna(0).astype(int)

(ROOT / 'outputs').mkdir(exist_ok=True)
(ROOT / 'outputs/tabla.json').write_text(tabla.to_json(orient='records', force_ascii=False, indent=2), encoding='utf-8')