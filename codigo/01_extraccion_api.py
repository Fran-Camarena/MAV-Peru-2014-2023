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
import requests, pandas as pd, time, json
# Cuatro tasas efectivas anuales; una consulta por serie para conservar su procedencia.
SERIES = {'PN07803NM':('PEN','corto'), 'PN07806NM':('PEN','largo'), 'PN07823NM':('USD','corto'), 'PN07826NM':('USD','largo')}
BASE = 'https://estadisticas.bcrp.gob.pe/estadisticas/series/api'
filas = []
for serie,(moneda, tramo) in SERIES.items():
    url = f'{BASE}/{serie}/json/{FECHA_INICIO[:7]}/{FECHA_CORTE[:7]}/ing'
    try:
        destino = CRUDO/f'bcrp_{serie}_{CODIGO}.json'
        if os.getenv('MAV_MODO') == 'archivo':
            contenido = destino.read_bytes()
            logging.info('ARCHIVO (sin HTTP): %s', destino.name)
        else:
            resp = requests.get(url, timeout=60, headers={'User-Agent':'UNCP-Finanzas-I-investigacion/1.0'})
            logging.info('API %s HTTP %s',url,resp.status_code)
            resp.raise_for_status()
            contenido = resp.content
            destino.write_bytes(contenido)
        periodos = json.loads(contenido)['periods']
        if not periodos: raise ValueError('Serie vacía: '+serie)
        for p in periodos:
            filas.append({'serie':serie,'periodo_original':p['name'],'valor_original':p['values'][0],'moneda':moneda,'tramo':tramo})
        logging.info('%s: %d filas',serie,len(periodos))
        if os.getenv('MAV_MODO') != 'archivo': time.sleep(1.2)
    except Exception:
        logging.exception('Error en API'); raise
pd.DataFrame(filas).to_csv(CRUDO/f'bcrp_crudo_{CODIGO}.csv',index=False)
