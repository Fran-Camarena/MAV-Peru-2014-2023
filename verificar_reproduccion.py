"""Prueba independiente de la base archivada, sin alterar datos entregados."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent
ARCHIVOS=['bcrp_PN07803NM_2024200487f.json','bcrp_PN07806NM_2024200487f.json','bcrp_PN07823NM_2024200487f.json','bcrp_PN07826NM_2024200487f.json','smv_original_2024200487f.pdf']
BASES=['datos_procesados_2024200487f.csv','mensual_2024200487f.csv']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def comparar(original,nuevo):
    a,b=pd.read_csv(original),pd.read_csv(nuevo)
    forma=a.shape==b.shape and list(a.columns)==list(b.columns)
    tipos=forma and a.dtypes.equals(b.dtypes)
    if not forma: return dict(estructura=False,tipos=False,coincidencia_celdas=None,filas_original=len(a),filas_nuevas=len(b))
    n=0
    for c in a.columns:
        x,y=a[c],b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            igual=np.isclose(x.to_numpy(dtype=float),y.to_numpy(dtype=float),rtol=0,atol=1e-9,equal_nan=True)
        else:
            igual=(x.fillna('').astype(str)==y.fillna('').astype(str)).to_numpy()
        n+=int(igual.sum())
    return dict(estructura=forma,tipos=bool(tipos),coincidencia_celdas=n/a.size,filas_original=len(a),filas_nuevas=len(b),sha256_original=sha(original),sha256_regenerado=sha(nuevo),identidad_binaria=sha(original)==sha(nuevo))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--vivo',action='store_true',help='Nueva descarga HTTP, sin tocar los originales'); args=ap.parse_args()
    modo='vivo' if args.vivo else 'archivo'
    with tempfile.TemporaryDirectory(prefix='mav_verificacion_') as t:
        d=Path(t); (d/'datos_crudos').mkdir(); shutil.copytree(ROOT/'codigo',d/'codigo')
        if not args.vivo:
            for nombre in ARCHIVOS: shutil.copy2(ROOT/'datos_crudos'/nombre,d/'datos_crudos'/nombre)
        env=dict(os.environ,MAV_MODO=modo,MPLBACKEND='Agg')
        for nombre in ['01_extraccion_api.py','02_scraping_web.py','03_limpieza_datos.py','04_analisis.py']:
            subprocess.run([sys.executable,str(d/'codigo'/nombre)],env=env,cwd=d,check=True)
        report={'modo':modo,'nueva_extraccion_http':args.vivo,'python':sys.version.split()[0],'bases':{}}
        for nombre in BASES: report['bases'][nombre]=comparar(ROOT/'datos_procesados'/nombre,d/'datos_procesados'/nombre)
        report['tablas_csv_identicas']={p.name:sha(p)==sha(d/'salidas'/p.name) for p in (ROOT/'salidas').glob('*.csv') if (d/'salidas'/p.name).exists()}
        report['figuras_generadas']=sorted(p.name for p in (d/'salidas').glob('*.png'))
        report['aprobada_equivalencia']=all(x['estructura'] and x['tipos'] and (x['coincidencia_celdas'] or 0)>=.95 for x in report['bases'].values())
        print(json.dumps(report,ensure_ascii=False,indent=2)); return 0 if report['aprobada_equivalencia'] else 1
if __name__=='__main__': raise SystemExit(main())
