# Mercado Alternativo de Valores del Perú (2014–2023)

**Autor:** Fran Camarena Alvarez — Finanzas I (055D), Facultad de Economía, UNCP.  
**Docente:** Dr. Ciro Iván Machacuay Meza.

## Objetivo y metodología
Estimar el diferencial entre tasas de colocación del MAV y tasas bancarias de referencia para operaciones comparables por moneda, mes y tramo de plazo. Estudio cuantitativo observacional. Spread (pp) = tasa bancaria de referencia (%) − tasa MAV (%). No constituye una estimación de costo efectivo total ni demuestra causalidad.

## Resultados de la base archivada
140 colocaciones comparables, 87 meses con operaciones, spread medio 1,6329 pp y 83,57 % de spreads positivos. Las operaciones se seleccionan entre instrumentos de corto plazo reportados por la SMV. No se imputan tasas MAV en meses sin emisiones.

## Fuentes y periodo
- BCRPData: https://estadisticas.bcrp.gob.pe/estadisticas/series/api/ — PN07803NM, PN07806NM, PN07823NM y PN07826NM.
- SMV: https://www.smv.gob.pe/SIMV/Uploads/Estadistica_MAV_Portal_Dic2023.pdf
- FECHA_INICIO: 2014-01-01; FECHA_CORTE: 2023-12-31.

## Reproducibilidad
Instalar dependencias con `python -m pip install -r requirements.txt`. Ejecutar desde la raíz, en orden:
```sh
python codigo/01_extraccion_api.py
python codigo/02_scraping_web.py
python codigo/03_limpieza_datos.py
python codigo/04_analisis.py
```
Los dos primeros scripts consultan fuentes vivas y pueden reemplazar archivos de trabajo: conservar una copia del archivo original. Las versiones publicadas requieren comprobación integral; no se acredita una nueva ejecución con este commit.

Archivo procesado: [datos_procesados_2024200487f.csv](datos_procesados/datos_procesados_2024200487f.csv).
SHA-256 archivado, cotejado con el original local y con la identidad Git del archivo publicado: `5415bb3ff28770e022350076531e0f17e92fb69e1849cc41cd91501e45f0135f`.

## Organización
- [codigo/](codigo/): cuatro scripts.
- [datos_procesados/](datos_procesados/): base de operaciones.
- [salidas/](salidas/): tablas y resultados.
- [diccionario de variables](diccionario_variables.md), [log](log_ejecucion.txt), [hash](sha256.txt).
- Datos crudos, figuras, notebook, documentos académicos y dashboard: pendientes de carga íntegra.
- Número de tema, versión de Python utilizada y validación integral: pendientes de confirmar.

## Publicación
Repositorio: https://github.com/Fran-Camarena/MAV-Peru-2014-2023

Los commits registran fechas reales de publicación; los materiales pueden haber sido elaborados antes. El tercer avance actualiza la documentación y trazabilidad, sin certificar archivos aún no transferidos.
