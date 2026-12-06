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
import requests, pdfplumber, pandas as pd, re, time
from urllib.robotparser import RobotFileParser
URL = 'https://www.smv.gob.pe/SIMV/Uploads/Estadistica_MAV_Portal_Dic2023.pdf'
AGENTE = 'UNCP-Finanzas-I-investigacion/1.0'
s = requests.Session(); s.headers['User-Agent'] = AGENTE
# Comprobar robots.txt; detenerse si hay restricción o no puede verificarse.
pdf = CRUDO/f'smv_original_{CODIGO}.pdf'
if os.getenv('MAV_MODO') == 'archivo':
    logging.info('ARCHIVO (sin HTTP): %s', pdf.name)
else:
    robots = s.get('https://www.smv.gob.pe/robots.txt',timeout=45)
    logging.info('robots.txt HTTP %s',robots.status_code)
    if robots.status_code == 200:
        rp = RobotFileParser(); rp.parse(robots.text.splitlines())
        if not rp.can_fetch(AGENTE,URL): raise RuntimeError('Ruta prohibida por robots.txt')
    elif robots.status_code != 404:
        raise RuntimeError('No se pudo verificar robots.txt')
    time.sleep(1.2)
    resp = s.get(URL,timeout=90); logging.info('SMV %s HTTP %s',URL,resp.status_code); resp.raise_for_status()
    if not resp.content.startswith(b'%PDF'): raise ValueError('Respuesta no es PDF')
    pdf.write_bytes(resp.content)
# Selección de tablas: 12 columnas y número de operación y fecha reconocibles.
cols = ['id','empresa','fecha','tasa_mav','plazo','moneda','monto_colocado','monto_demandado','ratio_do','monto_usd','instrumento','riesgo']
rows=[]
with pdfplumber.open(pdf) as doc:
    for pagina,p in enumerate(doc.pages,1):
        for tabla in p.extract_tables():
            for row in tabla:
                if len(row)==12 and re.fullmatch(r'\d+',str(row[0]).strip()) and re.search(r'\d{1,2}/\d{1,2}/\d{4}',str(row[2])):
                    rows.append(dict(zip(cols,row),pagina_pdf=pagina))
df=pd.DataFrame(rows)
# El reporte publicado tiene numeración consecutiva 1–167. No aceptar parseo parcial.
if len(df)!=167 or set(df.id.astype(int))!=set(range(1,168)):
    raise RuntimeError(f'Parseo incompleto: {len(df)} filas de 167; revisar tablas del PDF original')
df.to_csv(CRUDO/f'smv_crudo_{CODIGO}.csv',index=False)
logging.info('SMV: %d colocaciones extraídas',len(df))
