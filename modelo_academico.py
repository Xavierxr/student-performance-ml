import pandas as pd
import numpy as np
import json
import webbrowser
from datetime import datetime

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

# ─────────────────────────────────────────────────────────────
# CÓDIGO ORIGINAL DEL AVANCE III — SIN MODIFICACIONES
# ─────────────────────────────────────────────────────────────

df = pd.read_csv(r"StudentPerformanceFactors.csv")

X = df.drop("Exam_Score", axis=1)
y = df["Exam_Score"]

X = pd.get_dummies(X, drop_first=True)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

modelos = {
    "Linear_Regression": LinearRegression(),
    "Random_Forest": RandomForestRegressor(n_estimators=100, random_state=42)
}

resultados_finales = {}

for nombre, modelo in modelos.items():
    modelo.fit(X_train, y_train)
    pred = modelo.predict(X_test)

    mae  = mean_absolute_error(y_test, pred)
    mse  = mean_squared_error(y_test, pred)
    rmse = np.sqrt(mse)
    r2   = r2_score(y_test, pred)

    resultados_finales[nombre] = {
        "MAE":  round(mae,  4),
        "MSE":  round(mse,  4),
        "RMSE": round(rmse, 4),
        "R2":   round(r2,   4)
    }

with open("metricas_modelos.json", "w") as f:
    json.dump(resultados_finales, f, indent=4)

print("Métricas calculadas y guardadas en metricas_modelos.json")
print(json.dumps(resultados_finales, indent=4))

# ─────────────────────────────────────────────────────────────
# NUEVO — GENERACIÓN AUTOMÁTICA DEL REPORTE HTML (Req. D)
# ─────────────────────────────────────────────────────────────

fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

lr = resultados_finales["Linear_Regression"]
rf = resultados_finales["Random_Forest"]

ganador = "Linear Regression" if lr["R2"] > rf["R2"] else "Random Forest"

# Calcular anchos de barras proporcionales para el gráfico
max_mae  = max(lr["MAE"],  rf["MAE"])
max_mse  = max(lr["MSE"],  rf["MSE"])
max_rmse = max(lr["RMSE"], rf["RMSE"])

lr_mae_w  = round((lr["MAE"]  / max_mae)  * 100)
rf_mae_w  = round((rf["MAE"]  / max_mae)  * 100)
lr_mse_w  = round((lr["MSE"]  / max_mse)  * 100)
rf_mse_w  = round((rf["MSE"]  / max_mse)  * 100)
lr_rmse_w = round((lr["RMSE"] / max_rmse) * 100)
rf_rmse_w = round((rf["RMSE"] / max_rmse) * 100)

# Arcos R² para los semicírculos (longitud total del arco ≈ 157px)
lr_r2_offset = round(157 * (1 - lr["R2"]), 2)
rf_r2_offset = round(157 * (1 - rf["R2"]), 2)

# Veredicto dinámico según los resultados reales
if ganador == "Linear Regression":
    veredicto = (
        f"<strong>Linear Regression es el modelo más efectivo para este dataset.</strong><br>"
        f"Presenta menor error de predicción (MAE {lr['MAE']} vs {rf['MAE']}) "
        f"y mayor capacidad explicativa (R² {lr['R2']} vs {rf['R2']}), "
        f"siendo además más interpretable y eficiente computacionalmente."
    )
else:
    veredicto = (
        f"<strong>Random Forest es el modelo más efectivo para este dataset.</strong><br>"
        f"Captura mejor las relaciones no lineales del dataset "
        f"(MAE {rf['MAE']} vs {lr['MAE']}, R² {rf['R2']} vs {lr['R2']})."
    )

html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Comparación de Algoritmos — Indicadores Académicos</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&family=DM+Mono&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg:#f5f3ee; --surface:#ffffff; --surface2:#f0ede6;
    --ink:#1a1814; --ink2:#4a4742; --ink3:#8a8580;
    --accent:#1e3a5f; --accent2:#c8472b; --accent3:#2e7d52;
    --gold:#c9a84c; --border:#d8d4cc;
    --lr:#1e3a5f; --rf:#c8472b; --r:4px;
  }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'DM Sans',Arial,sans-serif; background:var(--bg); color:var(--ink); }}
  header {{ background:var(--accent); color:white; padding:40px 60px 36px; position:relative; overflow:hidden; }}
  header::before {{ content:''; position:absolute; top:-60px; right:-60px; width:280px; height:280px; border:1px solid rgba(255,255,255,0.08); border-radius:50%; }}
  .badge {{ display:inline-block; font-size:10px; font-weight:600; letter-spacing:.15em; text-transform:uppercase; color:var(--gold); margin-bottom:12px; }}
  header h1 {{ font-family:'DM Serif Display',Georgia,serif; font-size:30px; font-weight:400; max-width:560px; margin-bottom:8px; }}
  header p {{ font-size:13px; color:rgba(255,255,255,.55); }}
  .hmeta {{ position:absolute; top:40px; right:60px; text-align:right; font-size:11px; color:rgba(255,255,255,.4); line-height:1.9; }}
  .hmeta strong {{ color:rgba(255,255,255,.7); }}
  main {{ max-width:1100px; margin:0 auto; padding:40px 40px 60px; }}
  .export-bar {{ display:flex; justify-content:flex-end; gap:12px; margin-bottom:36px; }}
  .btn {{ padding:10px 20px; border-radius:var(--r); border:none; cursor:pointer; font-size:13px; font-weight:500; transition:opacity .15s; }}
  .btn:hover {{ opacity:.85; }}
  .btn-p {{ background:var(--accent); color:white; }}
  .btn-s {{ background:var(--surface); color:var(--ink2); border:1px solid var(--border); }}
  .verdict {{ background:var(--accent3); color:white; padding:18px 28px; border-radius:var(--r); display:flex; align-items:center; gap:16px; margin-bottom:36px; }}
  .vi {{ width:36px; height:36px; background:rgba(255,255,255,.15); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:18px; flex-shrink:0; }}
  .vt {{ font-size:14px; line-height:1.5; }}
  .slabel {{ font-size:10px; font-weight:600; letter-spacing:.14em; text-transform:uppercase; color:var(--ink3); margin-bottom:16px; padding-bottom:8px; border-bottom:1px solid var(--border); }}
  .stats-row {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:36px; }}
  .stat {{ background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:16px 18px; display:flex; align-items:center; gap:12px; }}
  .sicon {{ width:32px; height:32px; background:var(--surface2); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:15px; flex-shrink:0; }}
  .snum {{ font-family:'DM Mono',monospace; font-size:18px; color:var(--accent); }}
  .sdesc {{ font-size:11px; color:var(--ink3); margin-top:1px; }}
  .kpi-row {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:36px; }}
  .kpi {{ background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:20px 18px 16px; }}
  .klabel {{ font-size:11px; color:var(--ink3); font-weight:500; margin-bottom:6px; }}
  .kvals {{ display:flex; gap:12px; align-items:flex-end; }}
  .kval {{ display:flex; flex-direction:column; gap:2px; }}
  .knum {{ font-family:'DM Mono',monospace; font-size:22px; line-height:1; }}
  .km {{ font-size:10px; color:var(--ink3); }}
  .knum.lr {{ color:var(--lr); }} .knum.rf {{ color:var(--rf); }}
  .kdiv {{ width:1px; height:32px; background:var(--border); align-self:center; }}
  .wbadge {{ margin-left:auto; font-size:9px; font-weight:600; letter-spacing:.1em; text-transform:uppercase; padding:3px 7px; border-radius:2px; }}
  .blr {{ background:#e8edf5; color:var(--lr); }} .brf {{ background:#f5e9e6; color:var(--rf); }}
  .kwhat {{ font-size:10px; color:var(--ink3); margin-top:8px; border-top:1px solid var(--border); padding-top:8px; }}
  .g2 {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:36px; }}
  .card {{ background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:24px; }}
  .card h3 {{ font-family:'DM Serif Display',Georgia,serif; font-size:16px; font-weight:400; margin-bottom:20px; }}
  .legend {{ display:flex; gap:20px; align-items:center; margin-bottom:14px; }}
  .ld {{ width:10px; height:10px; border-radius:2px; }}
  .ld-lr {{ background:var(--lr); }} .ld-rf {{ background:var(--rf); }}
  .ll {{ font-size:12px; color:var(--ink3); }}
  .bg {{ margin-bottom:18px; }}
  .bh {{ display:flex; justify-content:space-between; margin-bottom:6px; }}
  .bn {{ font-size:12px; font-weight:500; color:var(--ink2); }}
  .bvs {{ display:flex; gap:14px; }}
  .bv {{ font-size:12px; font-family:'DM Mono',monospace; }}
  .bv.lr {{ color:var(--lr); }} .bv.rf {{ color:var(--rf); }}
  .bt {{ position:relative; height:6px; background:var(--surface2); border-radius:3px; }}
  .bf {{ position:absolute; top:0; left:0; height:100%; border-radius:3px; }}
  .bf.lr {{ background:var(--lr); opacity:.7; }} .bf.rf {{ background:var(--rf); opacity:.7; }}
  .gw {{ display:flex; gap:24px; justify-content:center; align-items:center; flex-wrap:wrap; }}
  .gi {{ text-align:center; }}
  .gl {{ font-size:11px; color:var(--ink3); margin-top:8px; }}
  .gs {{ font-size:10px; color:var(--ink3); }}
  .aprofs {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:36px; }}
  .acard {{ background:var(--surface); border:1px solid var(--border); border-radius:var(--r); padding:22px; position:relative; overflow:hidden; }}
  .acard::before {{ content:''; position:absolute; top:0; left:0; width:3px; height:100%; }}
  .acard.lr::before {{ background:var(--lr); }} .acard.rf::before {{ background:var(--rf); }}
  .ah {{ display:flex; align-items:flex-start; justify-content:space-between; margin-bottom:16px; padding-left:10px; }}
  .an {{ font-family:'DM Serif Display',Georgia,serif; font-size:18px; }}
  .an.lr {{ color:var(--lr); }} .an.rf {{ color:var(--rf); }}
  .af {{ font-size:11px; color:var(--ink3); margin-top:2px; }}
  .pr {{ display:flex; justify-content:space-between; padding:7px 0 7px 10px; border-bottom:1px solid var(--border); font-size:12px; }}
  .pr:last-child {{ border-bottom:none; }}
  .pk {{ color:var(--ink3); }} .pv {{ font-family:'DM Mono',monospace; color:var(--ink); font-size:11px; }}
  .stars {{ color:var(--gold); letter-spacing:-1px; }}
  .rtable {{ width:100%; border-collapse:collapse; font-size:13px; margin-bottom:36px; }}
  .rtable thead th {{ padding:10px 16px; text-align:left; font-size:10px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:var(--ink3); border-bottom:2px solid var(--border); background:var(--surface); }}
  .rtable thead th:nth-child(2) {{ color:var(--lr); }} .rtable thead th:nth-child(3) {{ color:var(--rf); }}
  .rtable tbody td {{ padding:11px 16px; border-bottom:1px solid var(--border); background:var(--surface); vertical-align:top; line-height:1.4; }}
  .rtable tbody tr:last-child td {{ border-bottom:none; }}
  .rtable tbody td:first-child {{ font-weight:500; color:var(--ink2); }}
  .better {{ color:var(--accent3); font-weight:600; }} .worse {{ color:var(--ink3); }}
  .ck {{ color:var(--accent3); }}
  footer {{ background:var(--accent); color:rgba(255,255,255,.4); font-size:11px; padding:20px 60px; display:flex; justify-content:space-between; }}
  footer span {{ color:rgba(255,255,255,.6); }}
  @media print {{ .export-bar {{ display:none; }} }}
</style>
</head>
<body>
<header>
  <div class="badge">Universidad Internacional de las Américas — Grupo 3</div>
  <h1>Comparación de Algoritmos de Predicción Académica</h1>
  <p>Requerimiento D — Interfaz comparativa · Dataset: StudentPerformanceFactors</p>
  <div class="hmeta">
    <div><strong>Curso:</strong> Inteligencia Artificial Aplicada</div>
    <div><strong>Docente:</strong> Bairon Pérez Cerdas</div>
    <div><strong>Variable objetivo:</strong> Exam_Score</div>
    <div><strong>Generado:</strong> {fecha}</div>
  </div>
</header>
<main>
  <div class="export-bar">
    <button class="btn btn-s" onclick="window.print()">🖨 Imprimir reporte</button>
    <button class="btn btn-p" onclick="exportCSV()">⬇ Exportar métricas CSV</button>
  </div>
  <div class="verdict">
    <div class="vi">✓</div>
    <div class="vt">{veredicto}</div>
  </div>
  <div class="slabel">Información del dataset</div>
  <div class="stats-row">
    <div class="stat"><div class="sicon">📁</div><div><div class="snum">6,607</div><div class="sdesc">Registros cargados</div></div></div>
    <div class="stat"><div class="sicon">📊</div><div><div class="snum">20</div><div class="sdesc">Variables del dataset</div></div></div>
    <div class="stat"><div class="sicon">🎯</div><div><div class="snum">Exam_Score</div><div class="sdesc">Variable objetivo</div></div></div>
    <div class="stat"><div class="sicon">⚙️</div><div><div class="snum">75% / 25%</div><div class="sdesc">Train / Test split</div></div></div>
  </div>
  <div class="slabel">5 parámetros de comparación — métricas de regresión</div>
  <div class="kpi-row">
    <div class="kpi">
      <div class="klabel">MAE — Error Promedio Absoluto</div>
      <div class="kvals">
        <div class="kval"><span class="knum lr">{lr['MAE']}</span><span class="km">Linear Reg.</span></div>
        <div class="kdiv"></div>
        <div class="kval"><span class="knum rf">{rf['MAE']}</span><span class="km">Random Forest</span></div>
        <span class="wbadge {'blr' if lr['MAE'] < rf['MAE'] else 'brf'}">{'LR Mejor' if lr['MAE'] < rf['MAE'] else 'RF Mejor'}</span>
      </div>
      <div class="kwhat">Error típico en puntos del Exam_Score. Menor = mejor.</div>
    </div>
    <div class="kpi">
      <div class="klabel">MSE — Error Cuadrático Promedio</div>
      <div class="kvals">
        <div class="kval"><span class="knum lr">{lr['MSE']}</span><span class="km">Linear Reg.</span></div>
        <div class="kdiv"></div>
        <div class="kval"><span class="knum rf">{rf['MSE']}</span><span class="km">Random Forest</span></div>
        <span class="wbadge {'blr' if lr['MSE'] < rf['MSE'] else 'brf'}">{'LR Mejor' if lr['MSE'] < rf['MSE'] else 'RF Mejor'}</span>
      </div>
      <div class="kwhat">Penaliza errores grandes. Menor = mejor.</div>
    </div>
    <div class="kpi">
      <div class="klabel">RMSE — Raíz del Error Cuadrático</div>
      <div class="kvals">
        <div class="kval"><span class="knum lr">{lr['RMSE']}</span><span class="km">Linear Reg.</span></div>
        <div class="kdiv"></div>
        <div class="kval"><span class="knum rf">{rf['RMSE']}</span><span class="km">Random Forest</span></div>
        <span class="wbadge {'blr' if lr['RMSE'] < rf['RMSE'] else 'brf'}">{'LR Mejor' if lr['RMSE'] < rf['RMSE'] else 'RF Mejor'}</span>
      </div>
      <div class="kwhat">Error en escala original del puntaje. Menor = mejor.</div>
    </div>
    <div class="kpi">
      <div class="klabel">R² — Coeficiente de Determinación</div>
      <div class="kvals">
        <div class="kval"><span class="knum lr">{lr['R2']}</span><span class="km">Linear Reg.</span></div>
        <div class="kdiv"></div>
        <div class="kval"><span class="knum rf">{rf['R2']}</span><span class="km">Random Forest</span></div>
        <span class="wbadge {'blr' if lr['R2'] > rf['R2'] else 'brf'}">{'LR Mejor' if lr['R2'] > rf['R2'] else 'RF Mejor'}</span>
      </div>
      <div class="kwhat">% de variación explicada. 1 = perfecto, 0 = nada.</div>
    </div>
  </div>
  <div class="g2">
    <div class="card">
      <h3>Comparación visual de errores</h3>
      <div class="legend">
        <div class="ld ld-lr"></div><span class="ll">Linear Regression</span>
        <div class="ld ld-rf"></div><span class="ll">Random Forest</span>
      </div>
      <div class="bg">
        <div class="bh"><span class="bn">MAE</span><div class="bvs"><span class="bv lr">{lr['MAE']}</span><span class="bv rf">{rf['MAE']}</span></div></div>
        <div class="bt" style="margin-bottom:5px"><div class="bf lr" style="width:{lr_mae_w}%"></div></div>
        <div class="bt"><div class="bf rf" style="width:{rf_mae_w}%"></div></div>
      </div>
      <div class="bg">
        <div class="bh"><span class="bn">MSE</span><div class="bvs"><span class="bv lr">{lr['MSE']}</span><span class="bv rf">{rf['MSE']}</span></div></div>
        <div class="bt" style="margin-bottom:5px"><div class="bf lr" style="width:{lr_mse_w}%"></div></div>
        <div class="bt"><div class="bf rf" style="width:{rf_mse_w}%"></div></div>
      </div>
      <div class="bg">
        <div class="bh"><span class="bn">RMSE</span><div class="bvs"><span class="bv lr">{lr['RMSE']}</span><span class="bv rf">{rf['RMSE']}</span></div></div>
        <div class="bt" style="margin-bottom:5px"><div class="bf lr" style="width:{lr_rmse_w}%"></div></div>
        <div class="bt"><div class="bf rf" style="width:{rf_rmse_w}%"></div></div>
      </div>
    </div>
    <div class="card">
      <h3>Capacidad explicativa — R²</h3>
      <p style="font-size:12px;color:var(--ink3);margin-bottom:20px">1.0 = predicción perfecta · 0 = el modelo no explica nada</p>
      <div class="gw">
        <div class="gi">
          <svg width="130" height="90" viewBox="0 0 130 90" overflow="visible">
            <path d="M 15 80 A 50 50 0 0 1 115 80" fill="none" stroke="#e8edf5" stroke-width="12" stroke-linecap="round"/>
            <path d="M 15 80 A 50 50 0 0 1 115 80" fill="none" stroke="#1e3a5f" stroke-width="12" stroke-linecap="round" stroke-dasharray="157" stroke-dashoffset="{lr_r2_offset}"/>
            <text x="65" y="72" text-anchor="middle" font-family="DM Mono,monospace" font-size="20" fill="#1e3a5f">{lr['R2']}</text>
          </svg>
          <div class="gl" style="color:#1e3a5f;font-weight:600">Linear Regression</div>
          <div class="gs">Explica el {int(lr['R2']*100)}% de la variación</div>
        </div>
        <div class="gi">
          <svg width="130" height="90" viewBox="0 0 130 90" overflow="visible">
            <path d="M 15 80 A 50 50 0 0 1 115 80" fill="none" stroke="#f5e9e6" stroke-width="12" stroke-linecap="round"/>
            <path d="M 15 80 A 50 50 0 0 1 115 80" fill="none" stroke="#c8472b" stroke-width="12" stroke-linecap="round" stroke-dasharray="157" stroke-dashoffset="{rf_r2_offset}"/>
            <text x="65" y="72" text-anchor="middle" font-family="DM Mono,monospace" font-size="20" fill="#c8472b">{rf['R2']}</text>
          </svg>
          <div class="gl" style="color:#c8472b;font-weight:600">Random Forest</div>
          <div class="gs">Explica el {int(rf['R2']*100)}% de la variación</div>
        </div>
      </div>
    </div>
  </div>
  <div class="slabel">Perfiles de los algoritmos</div>
  <div class="aprofs">
    <div class="acard lr">
      <div class="ah">
        <div><div class="an lr">Linear Regression</div><div class="af">Regresión Lineal Múltiple — scikit-learn</div></div>
        {'<span class="wbadge blr">✓ Recomendado</span>' if ganador == "Linear Regression" else ""}
      </div>
      <div class="pr" style="padding-left:0"><span class="pk">Parámetro ajustado</span><span class="pv">fit_intercept = True</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Tipo de modelo</span><span class="pv">Regresión paramétrica</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Interpretabilidad</span><span class="pv stars">★★★★★</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Velocidad</span><span class="pv stars">★★★★★</span></div>
      <div class="pr" style="padding-left:0;border-bottom:none"><span class="pk">No-linealidades</span><span class="pv">Limitado</span></div>
    </div>
    <div class="acard rf">
      <div class="ah">
        <div><div class="an rf">Random Forest</div><div class="af">RandomForestRegressor — scikit-learn</div></div>
        {'<span class="wbadge brf">✓ Recomendado</span>' if ganador == "Random Forest" else ""}
      </div>
      <div class="pr" style="padding-left:0"><span class="pk">Parámetro ajustado</span><span class="pv">n_estimators = 100</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Tipo de modelo</span><span class="pv">Ensamble de árboles</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Interpretabilidad</span><span class="pv stars">★★☆☆☆</span></div>
      <div class="pr" style="padding-left:0"><span class="pk">Velocidad</span><span class="pv stars">★★★☆☆</span></div>
      <div class="pr" style="padding-left:0;border-bottom:none"><span class="pk">No-linealidades</span><span class="pv">Alto</span></div>
    </div>
  </div>
  <div class="slabel">Tabla comparativa completa — 7 parámetros</div>
  <table class="rtable">
    <thead>
      <tr><th>Parámetro</th><th>▲ Linear Regression</th><th>▲ Random Forest</th><th>Ganador</th></tr>
    </thead>
    <tbody>
      <tr>
        <td>MAE (error promedio)</td>
        <td class="{'better' if lr['MAE'] < rf['MAE'] else 'worse'}">{lr['MAE']}</td>
        <td class="{'better' if rf['MAE'] < lr['MAE'] else 'worse'}">{rf['MAE']}</td>
        <td><span class="ck">✓</span> {'Linear Reg.' if lr['MAE'] < rf['MAE'] else 'Random Forest'}</td>
      </tr>
      <tr>
        <td>R² (capacidad explicativa)</td>
        <td class="{'better' if lr['R2'] > rf['R2'] else 'worse'}">{lr['R2']}</td>
        <td class="{'better' if rf['R2'] > lr['R2'] else 'worse'}">{rf['R2']}</td>
        <td><span class="ck">✓</span> {'Linear Reg.' if lr['R2'] > rf['R2'] else 'Random Forest'}</td>
      </tr>
      <tr>
        <td>RMSE (error en escala original)</td>
        <td class="{'better' if lr['RMSE'] < rf['RMSE'] else 'worse'}">{lr['RMSE']} pts</td>
        <td class="{'better' if rf['RMSE'] < lr['RMSE'] else 'worse'}">{rf['RMSE']} pts</td>
        <td><span class="ck">✓</span> {'Linear Reg.' if lr['RMSE'] < rf['RMSE'] else 'Random Forest'}</td>
      </tr>
      <tr>
        <td>Interpretabilidad</td>
        <td class="better">Alta — coeficientes legibles</td>
        <td class="worse">Baja — caja negra</td>
        <td><span class="ck">✓</span> Linear Reg.</td>
      </tr>
      <tr>
        <td>Velocidad de entrenamiento</td>
        <td class="better">Muy rápido</td>
        <td class="worse">Moderado (100 árboles)</td>
        <td><span class="ck">✓</span> Linear Reg.</td>
      </tr>
      <tr>
        <td>Manejo de no-linealidades</td>
        <td class="worse">Limitado</td>
        <td class="better">Alto</td>
        <td><span class="ck">✓</span> Random Forest</td>
      </tr>
      <tr>
        <td>Riesgo de sobreajuste</td>
        <td class="better">Bajo</td>
        <td class="worse">Moderado sin tuning</td>
        <td><span class="ck">✓</span> Linear Reg.</td>
      </tr>
    </tbody>
  </table>
</main>
<footer>
  <span>Grupo 3 · Daniel Umaña · Gerardo Soto · Saymon Araya</span>
  <span>Inteligencia Artificial Aplicada · Prof. Bairon Pérez Cerdas · UIA 2026 · {fecha}</span>
</footer>
<script>
function exportCSV() {{
  const rows = [
    ['Metrica','Linear Regression','Random Forest','Ganador'],
    ['MAE','{lr['MAE']}','{rf['MAE']}','{'Linear Regression' if lr['MAE'] < rf['MAE'] else 'Random Forest'}'],
    ['MSE','{lr['MSE']}','{rf['MSE']}','{'Linear Regression' if lr['MSE'] < rf['MSE'] else 'Random Forest'}'],
    ['RMSE','{lr['RMSE']}','{rf['RMSE']}','{'Linear Regression' if lr['RMSE'] < rf['RMSE'] else 'Random Forest'}'],
    ['R2','{lr['R2']}','{rf['R2']}','{'Linear Regression' if lr['R2'] > rf['R2'] else 'Random Forest'}'],
    ['Interpretabilidad','Alta','Baja','Linear Regression'],
    ['Velocidad','Muy rapida','Moderada','Linear Regression'],
    ['No-linealidades','Limitado','Alto','Random Forest'],
    ['Riesgo sobreajuste','Bajo','Moderado','Linear Regression']
  ];
  const csv = rows.map(r => r.join(',')).join('\\n');
  const blob = new Blob(['\\uFEFF' + csv], {{ type: 'text/csv;charset=utf-8;' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'metricas_comparativas_grupo3.csv';
  a.click();
}}
</script>
</body>
</html>"""

with open("reporte_comparativo.html", "w", encoding="utf-8") as f:
    f.write(html)

print("\nReporte HTML generado: reporte_comparativo.html")

try:
    webbrowser.open("reporte_comparativo.html")
    print("Reporte abierto en el navegador.")
except Exception:
    print("Abra manualmente el archivo reporte_comparativo.html")