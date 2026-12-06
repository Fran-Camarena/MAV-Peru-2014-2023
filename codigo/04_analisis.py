# Fran Camarena Alvarez
# Matrícula: 2024200487f
# Tema: Mercado Alternativo de Valores (MAV); número pendiente
# Fecha de extracción archivada: 2026-11-25; nuevas consultas: fecha real en log
from pathlib import Path
import logging
import os
from datetime import datetime
ROOT = Path(__file__).resolve().parents[1]
CRUDO = ROOT / 'datos_crudos'
PROCESADO = ROOT / 'datos_procesados'
SALIDAS = ROOT / 'salidas'
CODIGO = '2024200487f'
FECHA_INICIO = '2014-01-01'
FECHA_CORTE = '2023-12-31'
for carpeta in (CRUDO, PROCESADO, SALIDAS):
    carpeta.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', handlers=[logging.FileHandler(ROOT/'log_verificacion.txt', encoding='utf-8'), logging.StreamHandler()])
import pandas as pd, numpy as np, matplotlib.pyplot as plt, json
from scipy.stats import spearmanr
a=pd.read_csv(PROCESADO/f'datos_procesados_{CODIGO}.csv')
m=pd.read_csv(PROCESADO/f'mensual_{CODIGO}.csv')
# Estadística descriptiva por moneda, sin atribución causal.
res=a.groupby('moneda').agg(n=('id','size'),mav_media=('tasa_mav','mean'),banco_media=('tasa_bancaria','mean'),spread_media=('spread_pp','mean'),spread_mediana=('spread_pp','median'),spread_sd=('spread_pp','std'),monto_usd_miles=('monto_usd','sum')).reset_index()
res['spread_ponderado_pp']=[np.average(a.loc[a.moneda==x,'spread_pp'],weights=a.loc[a.moneda==x,'monto_usd']) for x in res.moneda]
res.to_csv(SALIDAS/'tabla_resumen.csv',index=False)
a.groupby(['moneda','riesgo']).spread_pp.agg(['count','mean','median']).to_csv(SALIDAS/'tabla_riesgo.csv')
a.groupby(['moneda','tramo']).spread_pp.agg(['count','mean','median']).to_csv(SALIDAS/'tabla_plazo.csv')
a.groupby(['moneda','empresa']).spread_pp.agg(['count','mean','median']).to_csv(SALIDAS/'tabla_empresa.csv')
cor=[]
for moneda,g in a.groupby('moneda'):
    for v in ['plazo_dias','monto_usd']:
        rho,p=spearmanr(g[v],g.spread_pp) if len(g)>=3 and g[v].nunique()>1 and g.spread_pp.nunique()>1 else (np.nan,np.nan)
        cor.append({'moneda':moneda,'variable':v,'rho_descriptivo':rho,'n':len(g)})
pd.DataFrame(cor).to_csv(SALIDAS/'tabla_correlacion.csv',index=False)
for moneda,g in m.groupby('moneda'):
    f,ax=plt.subplots(figsize=(10,4)); t=pd.to_datetime(g.periodo)
    ax.plot(t,g.tasa_bancaria_corto,label='Banca hasta 360 días'); ax.scatter(t,g.tasa_mav_media,label='MAV: meses observados',s=18); ax.set(ylabel='Tasa (%)',title=f'Tasas de financiamiento — {moneda}'); ax.legend(); f.tight_layout(); f.savefig(SALIDAS/f'tasas_{moneda}.png',dpi=180); plt.close(f)
    f,ax=plt.subplots(figsize=(10,4)); ax.scatter(t,g.spread_medio_pp,s=18); ax.axhline(0,color='gray'); ax.set(ylabel='Spread (pp)',title=f'Spread mensual pareado — {moneda}'); f.tight_layout(); f.savefig(SALIDAS/f'spread_{moneda}.png',dpi=180); plt.close(f)
print(res.to_string(index=False)); logging.info('Tablas y figuras generadas')
(SALIDAS/'resultados.json').write_text(json.dumps({'n':len(a),'meses_con_colocaciones':int(a.periodo.nunique()),'spread_medio_pp':float(a.spread_pp.mean()),'proporcion_positiva':float((a.spread_pp>0).mean())},indent=2))
# Complemento del artículo: inferencia agrupada y seis figuras empíricas.
import runpy
runpy.run_path(str(ROOT/'codigo'/'05_contraste_adicional.py'), run_name='__main__')
