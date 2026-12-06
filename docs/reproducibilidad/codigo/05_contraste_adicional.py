# Fran Camarena Alvarez
# Matrícula: 2024200487f
# Tema: Mercado Alternativo de Valores (MAV); número oficial pendiente de confirmar
# Fecha de extracción archivada: 2026-11-25; nuevas consultas: fecha real en log
"""Tablas y figuras empíricas adicionales del artículo. Sin nuevas consultas."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]
SALIDAS = ROOT/'salidas'
SALIDAS.mkdir(exist_ok=True)
FECHA_INICIO = '2014-01-01'
FECHA_CORTE = '2023-12-31'
CODIGO = '2024200487f'
a = pd.read_csv(ROOT/'datos_procesados'/f'datos_procesados_{CODIGO}.csv')
x = a.spread_pp
n = len(x)
mu = x.mean()
# Regresión con constante: corrección finita G/(G-1) y distribución t con G-1 gl.
def agrupado(clave):
    sumas = (x-mu).groupby(a[clave]).sum()
    g = len(sumas)
    se = np.sqrt(g/(g-1)*np.sum(sumas**2)/n**2)
    t = mu/se
    lo,hi = stats.t.interval(.95, g-1, loc=mu, scale=se)
    return dict(grupos=g, media_pp=mu, ee=se, t=t, gl=g-1, p=2*stats.t.sf(abs(t),g-1), ic95_inferior=lo, ic95_superior=hi)
def simple(v):
    z=stats.ttest_1samp(v,0)
    lo,hi=z.confidence_interval(.95)
    return dict(n=len(v),media_pp=v.mean(),t=z.statistic,gl=len(v)-1,p=z.pvalue,ic95_inferior=lo,ic95_superior=hi)
meses=a.groupby('periodo').spread_pp.mean()
empresas=a.groupby('empresa').spread_pp.mean()
frecuencias=a.empresa.value_counts()
positivo=int((x>0).sum()); negativo=int((x<0).sum()); empates=n-positivo-negativo
resultado = dict(n=n, emisores=a.empresa.nunique(), meses_calendario=120, meses_observados=len(meses), meses_sin_operaciones=120-len(meses), meses_por_moneda=a.groupby('moneda').periodo.nunique().to_dict(), positivas=positivo, negativas=negativo, empates=empates, monto_total_miles_usd=a.monto_usd.sum(), tasa_mav_media=a.tasa_mav.mean(), tasa_bancaria_media=a.tasa_bancaria.mean(), spread_media=mu, spread_mediana=x.median(), spread_sd=x.std(), spread_q1=x.quantile(.25), spread_q3=x.quantile(.75), spread_min=x.min(), spread_max=x.max(), convencional=simple(x), agrupado_empresa=agrupado('empresa'), agrupado_mes=agrupado('periodo'), media_meses=simple(meses), signos_p=stats.binomtest(positivo,positivo+negativo,.5).pvalue, ponderado_monto=np.average(x,weights=a.monto_usd), media_empresas=empresas.mean(), sin_emisor_principal=a.loc[a.empresa!=frecuencias.index[0],'spread_pp'].mean())
(SALIDAS/'contrastes_articulo.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2,default=lambda v:v.item())+'\n',encoding='utf-8')
pd.DataFrame([{'metodo':k,**resultado[k]} for k in ['convencional','agrupado_empresa','agrupado_mes','media_meses']]).to_csv(SALIDAS/'tabla_contrastes.csv',index=False)
pd.DataFrame([{'indicador':k,'valor':v} for k,v in resultado.items() if np.isscalar(v)]).to_csv(SALIDAS/'tabla_descriptiva_general.csv',index=False)
a['anio']=pd.to_datetime(a.fecha).dt.year
anual=a.groupby('anio').agg(n=('id','size'),mav=('tasa_mav','mean'),banca=('tasa_bancaria','mean'),spread=('spread_pp','mean'))
anual.to_csv(SALIDAS/'tabla_anual.csv')
moneda=a.groupby('moneda').agg(mav=('tasa_mav','mean'),banca=('tasa_bancaria','mean'),positivas=('spread_pp',lambda v:(v>0).sum()))
moneda.to_csv(SALIDAS/'tabla_positivos_moneda.csv')
plazo=a.groupby(['moneda','tramo']).spread_pp.mean().unstack()
# Figuras equivalentes a las seis figuras empíricas del artículo.
def guardar(fig,nombre):
    fig.tight_layout(); fig.savefig(SALIDAS/f'{nombre}.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,3.5)); ax.hist(x,bins=15,edgecolor='white'); ax.axvline(0,color='gray',linestyle='--'); ax.set(xlabel='Spread (pp)',ylabel='Colocaciones'); guardar(fig,'distribucion')
fig,ax=plt.subplots(figsize=(8,3.5)); moneda[['mav','banca']].plot.bar(ax=ax,rot=0); ax.set(ylabel='Tasa (%)',xlabel='Moneda'); guardar(fig,'moneda')
fig,ax=plt.subplots(figsize=(8,3.5)); plazo.plot.bar(ax=ax,rot=0); ax.set(ylabel='Spread medio (pp)',xlabel='Moneda'); guardar(fig,'plazo')
fig,ax=plt.subplots(figsize=(8,3.5)); ax.bar(anual.index,anual.spread); ax.axhline(0,color='gray'); ax.set(xlabel='Año',ylabel='Spread medio (pp)',xticks=anual.index); guardar(fig,'anual')
fig,ax=plt.subplots(figsize=(9,3.5)); mm=a.groupby(['periodo','moneda']).spread_pp.mean().reset_index();
for mon,g in mm.groupby('moneda'): ax.scatter(pd.to_datetime(g.periodo),g.spread_pp,label=mon,s=15)
ax.axhline(0,color='gray'); ax.set(ylabel='Spread medio (pp)'); ax.legend(); guardar(fig,'mensual')
fig,ax=plt.subplots(figsize=(9,4)); frecuencias.head(6).sort_values().plot.barh(ax=ax); ax.set(xlabel='Número de colocaciones'); guardar(fig,'emisores')
print('Contrastes y figuras adicionales generados:', resultado['agrupado_empresa'])
