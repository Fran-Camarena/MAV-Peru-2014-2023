# Diccionario de variables
Unidad: colocación; frecuencia irregular, integrada por mes. Fuente SMV: https://www.smv.gob.pe/SIMV/Uploads/Estadistica_MAV_Portal_Dic2023.pdf ; fuente BCRP: https://estadisticas.bcrp.gob.pe/estadisticas/series/api/ (series del README).

| Variable | Definición y unidad | Fuente |
|---|---|---|
| id | Número de operación | SMV |
| empresa | Emisor | SMV |
| fecha / periodo | Fecha y mes de colocación | SMV |
| tasa_mav | Tasa publicada, % | SMV |
| plazo / plazo_dias | Plazo publicado y conversión a días | SMV / cálculo |
| moneda | PEN o USD | SMV |
| monto_colocado / monto_demandado | Miles de moneda original | SMV |
| ratio_do | Cociente demanda/oferta | SMV |
| monto_usd | Miles de USD equivalentes | SMV |
| instrumento / riesgo | Tipo y clasificación | SMV |
| pagina_pdf | Página de origen | SMV |
| tramo | Hasta 360 días o mayor | Cálculo |
| serie | Código de tasa bancaria | BCRP |
| tasa_bancaria | Tasa efectiva anual, % mensual de referencia | BCRP |
| spread_pp | Tasa bancaria menos tasa MAV, puntos porcentuales | Cálculo |
| atipico_iqr | Indicador de observación fuera de 1.5 IQR | Cálculo |
| motivo_exclusion | Justificación de filtro | Cálculo |
| n_colocaciones | Número de colocaciones comparables por moneda y mes | Cálculo |
| tasa_mav_media / tasa_bancaria_pareada / spread_medio_pp | Promedios mensuales de operaciones comparables | Cálculo |
| monto_usd_miles | Suma mensual de montos comparables en miles USD | Cálculo |
| tasa_bancaria_corto | Referencia bancaria hasta 360 días, % TEA | BCRP |
