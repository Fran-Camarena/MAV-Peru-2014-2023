# Fran Camarena Alvarez
# Matrícula: 2024200487f
# Tema: Mercado Alternativo de Valores (MAV); número pendiente
# Fecha de extracción: 2026-11-25 (según log archivado; zona horaria no documentada)
from pathlib import Path
import logging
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
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', handlers=[logging.FileHandler(ROOT/'log_ejecucion.txt', encoding='utf-8'), logging.StreamHandler()])
import pandas as pd, numpy as np, hashlib, re
b=pd.read_csv(CRUDO/f'bcrp_crudo_{CODIGO}.csv')
# El endpoint en inglés devuelve etiquetas tipo Jan.2014; normalizar separadores.
def periodo(x):
    x=str(x).strip().replace('.','-').replace(' ','-')
    return pd.to_datetime(x,format='mixed',errors='raise').to_period('M').strftime('%Y-%m')
b['periodo']=b.periodo_original.map(periodo)
b['tasa_bancaria']=pd.to_numeric(b.valor_original,errors='coerce')
if b.duplicated(['periodo','moneda','tramo']).any(): raise ValueError('Duplicados API')
m=pd.read_csv(CRUDO/f'smv_crudo_{CODIGO}.csv')
m['fecha']=pd.to_datetime(m.fecha,dayfirst=True,errors='raise')
m=m[m.fecha.between(FECHA_INICIO,FECHA_CORTE)].copy()
for col in ['tasa_mav','monto_colocado','monto_demandado','ratio_do','monto_usd']:
    m[col]=pd.to_numeric(m[col].astype(str).str.replace(',','',regex=False).str.replace('%','',regex=False).str.strip(),errors='coerce')
m['moneda']=m.moneda.str.strip().str.upper()
m['instrumento']=m.instrumento.str.replace(r'\s+',' ',regex=True).str.strip()
# Solo instrumentos de corto plazo: en bonos, el campo plazo puede indicar frecuencia de cupón.
def dias(x):
    x=str(x).lower().strip()
    match=re.fullmatch(r'(\d+)\s*d[ií]as?',x)
    if match: return int(match.group(1))
    if x in ['1 año','un año']: return 365
    match=re.fullmatch(r'(\d+)\s*mes(?:es)?',x)
    return int(match.group(1))*30 if match else np.nan
m['plazo_dias']=m.plazo.map(dias)
m['periodo']=m.fecha.dt.to_period('M').astype(str)
m['tramo']=np.where(m.plazo_dias<=360,'corto','largo')
m['motivo_exclusion']=''
m.loc[~m.instrumento.str.contains('Corto Plazo',case=False,na=False),'motivo_exclusion']='Instrumento distinto de corto plazo'
m.loc[m.plazo_dias.isna(),'motivo_exclusion']='Plazo no interpretable'
m.loc[m.tasa_mav.isna() | (m.tasa_mav<0) | (m.monto_usd<=0) | m.monto_usd.isna(),'motivo_exclusion']='Tasa o monto inválido'
m=m.merge(b[['periodo','moneda','tramo','serie','tasa_bancaria']],on=['periodo','moneda','tramo'],how='left',validate='many_to_one')
m.loc[(m.motivo_exclusion=='') & m.tasa_bancaria.isna(),'motivo_exclusion']='Sin tasa bancaria comparable'
m[m.motivo_exclusion!=''].to_csv(SALIDAS/'exclusiones.csv',index=False)
a=m[m.motivo_exclusion==''].copy()
if a.empty: raise ValueError('Sin operaciones comparables')
a['spread_pp']=a.tasa_bancaria-a.tasa_mav
# No eliminar valores extremos genuinos; se señalan para revisión.
q1,q3=a.spread_pp.quantile([.25,.75]); iqr=q3-q1
a['atipico_iqr']=~a.spread_pp.between(q1-1.5*iqr,q3+1.5*iqr)
path=PROCESADO/f'datos_procesados_{CODIGO}.csv'; a.to_csv(path,index=False)
# Serie mensual completa: meses sin emisiones comparables no tienen tasa MAV ni spread.
idx=pd.MultiIndex.from_product([pd.period_range(FECHA_INICIO,FECHA_CORTE,freq='M').astype(str),['PEN','USD']],names=['periodo','moneda'])
monthly=a.groupby(['periodo','moneda']).agg(n_colocaciones=('id','size'),tasa_mav_media=('tasa_mav','mean'),tasa_bancaria_pareada=('tasa_bancaria','mean'),spread_medio_pp=('spread_pp','mean'),monto_usd_miles=('monto_usd','sum')).reindex(idx).reset_index()
monthly['n_colocaciones']=monthly.n_colocaciones.fillna(0).astype(int)
monthly=monthly.merge(b[b.tramo=='corto'][['periodo','moneda','tasa_bancaria']].rename(columns={'tasa_bancaria':'tasa_bancaria_corto'}),on=['periodo','moneda'],how='left',validate='one_to_one')
monthly.to_csv(PROCESADO/f'mensual_{CODIGO}.csv',index=False)
h=hashlib.sha256(path.read_bytes()).hexdigest(); (ROOT/'sha256.txt').write_text(h+'  '+path.name+'\n')
readme=ROOT/'README.md'; txt=readme.read_text(); txt=txt.split('\n## Resultado de ejecución')[0]; readme.write_text(txt+f'\n## Resultado de ejecución\nSHA-256: {h}\nFilas comparables: {len(a)}; meses con colocaciones: {a.periodo.nunique()}\n',encoding='utf-8')
logging.info('Comparables %d; meses efectivos %d; hash %s',len(a),a.periodo.nunique(),h)
