"""Genera el dashboard ejecutivo autocontenido (HTML) a partir de la capa Gold.

Uso (Colab o local, después del notebook principal):
    python generar_dashboard_ejecutivo.py <ruta Gold dashboard_base> <salida.html>
Ejemplo en Colab:
    !python generar_dashboard_ejecutivo.py /content/drive/MyDrive/BigData_unidad5/gold/dashboard_base Docs/Dashboard/SIES_Dashboard_Ejecutivo.html
"""
import sys, os, json
import numpy as np, pandas as pd, plotly

origen = sys.argv[1] if len(sys.argv) > 1 else "Data/Modeling/dashboard_base"
destino = sys.argv[2] if len(sys.argv) > 2 else "Docs/Dashboard/SIES_Dashboard_Ejecutivo.html"
d = pd.read_parquet(origen)
d["fecha_inicio"] = pd.to_datetime(d.fecha_inicio)
d["ym"] = d.fecha_inicio.dt.strftime("%Y-%m")
d["dow"] = d.fecha_inicio.dt.dayofweek
d["categoria"] = d.categoria.fillna("Sin catálogo").astype(str)
d["prioridad"] = d.prioridad.astype(str)
d.loc[~d.prioridad.isin(["Critica", "Alta", "Media", "Baja"]), "prioridad"] = "Alta"
d["localidad_std"] = d.localidad_std.astype(str)
YMS = sorted(d.ym.unique())
LOCS = sorted(d.localidad_std.unique())
CATS = list(d.categoria.value_counts().index)
PRIOS = ["Critica", "Alta", "Media", "Baja"]
d["half"] = np.where(d.ym <= YMS[min(11, len(YMS) - 1)], 1, 2)
li = {v: i for i, v in enumerate(LOCS)}; ci = {v: i for i, v in enumerate(CATS)}
pi = {v: i for i, v in enumerate(PRIOS)}; yi = {v: i for i, v in enumerate(YMS)}

A = [[li[r.localidad_std], yi[r.ym], ci[r.categoria], pi[r.prioridad], int(r.n)]
     for r in d.groupby(["localidad_std", "ym", "categoria", "prioridad"]).size().reset_index(name="n").itertuples()]
B = [[li[r.localidad_std], ci[r.categoria], int(r.half), int(r.dow), int(r.hora), int(r.n)]
     for r in d.groupby(["localidad_std", "categoria", "half", "dow", "hora"]).size().reset_index(name="n").itertuples()]
C = {}
for loc in ["*"] + LOCS:
    for h in (0, 1, 2):
        x = d if loc == "*" else d[d.localidad_std == loc]
        if h:
            x = x[x.half == h]
        r = x[x.minutos_a_recepcion.notna()]
        C[f"{loc}|{h}"] = {"med": [None if r[r.prioridad == p].empty else round(float(r[r.prioridad == p].minutos_a_recepcion.median()), 1) for p in PRIOS],
                           "cob": round(len(r) / max(len(x), 1) * 100, 1),
                           "medall": round(float(r.minutos_a_recepcion.median()), 1) if len(r) else None}
datos = json.dumps({"yms": YMS, "locs": LOCS, "cats": CATS, "prios": PRIOS, "A": A, "B": B, "C": C},
                   ensure_ascii=False, separators=(",", ":"))
aqui = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(aqui, "dashboard_ejecutivo_template.html"), encoding="utf-8").read()
js = open(os.path.join(os.path.dirname(plotly.__file__), "package_data", "plotly.min.js"), encoding="utf-8").read()
os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
with open(destino, "w", encoding="utf-8") as f:
    f.write(html.replace("/*__PLOTLY__*/", js).replace("/*__DATA__*/", datos))
print(f"Dashboard ejecutivo: {destino} ({len(d):,} incidentes, {len(YMS)} meses)")
