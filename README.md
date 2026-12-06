# Mercado Alternativo de Valores del Perú (2014–2023)

**Autor:** Fran Camarena Alvarez — matrícula 2024200487f.  
**Curso:** Finanzas I (055D), Unidad II, Facultad de Economía, UNCP.  
**Docente:** Dr. Ciro Iván Machacuay Meza.  
**Tema del temario:** Mercado Alternativo de Valores (MAV); número oficial pendiente de confirmación.  
**Repositorio:** https://github.com/Fran-Camarena/MAV-Peru-2014-2023

## Objetivo y alcance
Estimar el diferencial entre la tasa de colocación del MAV y una referencia de tasas bancarias de medianas empresas, emparejando mes, moneda y tramo de vencimiento. Estudio cuantitativo observacional; spread en puntos porcentuales = tasa bancaria (%) menos tasa MAV (%). No mide el costo efectivo total ni identifica causalidad.

## Fuentes y parámetros congelados
- BCRPData, API JSON: https://estadisticas.bcrp.gob.pe/estadisticas/series/api/
- Series PN07803NM (PEN hasta 360 días), PN07806NM (PEN mayor a 360 días), PN07823NM (USD hasta 360 días), PN07826NM (USD mayor a 360 días). Endpoint por serie: /json/2014-01/2023-12/ing.
- SMV: https://www.smv.gob.pe/SIMV/Uploads/Estadistica_MAV_Portal_Dic2023.pdf
- FECHA_INICIO = 2014-01-01; FECHA_CORTE = 2023-12-31. La extracción histórica figura en el log del 25/11/2026; la zona horaria histórica no está documentada.
- No se requieren tokens; .env.example documenta el modo de trabajo (debe establecerse como variable de entorno).

## Datos y resultados
480 registros BCRP, 167 registros SMV, 140 colocaciones comparables (21 columnas), 16 emisores y 87 meses distintos con colocaciones. La base mensual contiene 120 meses de calendario por dos monedas (240 filas; 98 combinaciones moneda-mes con colocación). Hay 33 meses sin colocaciones comparables; se deja ausente la tasa MAV y el spread, no se imputan ceros. Cobertura efectiva PEN: 24 meses, USD: 74 meses. No se confunden las combinaciones moneda-mes con meses independientes; la elegibilidad de la alternativa temporal de la consigna debe confirmarse con el docente.

Spread medio 1,6329 pp; 117 operaciones positivas (83,57 %). IC 95 % agrupado por emisor: 0,9919–2,2739 pp. Resultados adicionales en salidas/contrastes_articulo.json.

## Ejecución comprobada
Entorno de verificación: Python 3.13.5, Linux x86_64; versiones exactas de dependencias en requirements.txt. El 05/12/2026, hora peruana (06/12 UTC), se probaron los cuatro scripts y el complemento 05 desde una carpeta limpia con los cuatro JSON y el PDF originales. Ambas bases se regeneraron con idénticos bytes, columnas, tipos y 100 % de coincidencia de celdas. Se regeneraron diez tablas CSV y diez gráficos. Las figuras reproducidas son equivalentes en contenido; su estilo puede diferir del PDF del artículo. Véanse log_verificacion.txt, incidencias_fuente.md y metodologia/verificacion_reproduccion.json.

### Instalación y verificación segura
```sh
python -m pip install -r requirements.txt
python verificar_reproduccion.py
```
La prueba crea una carpeta temporal y no modifica los archivos entregados. Requiere los cinco insumos originales en datos_crudos/, incluido smv_original_2024200487f.pdf. Si todavía no está en GitHub, incorporarlo desde el paquete técnico original, verificando su SHA-256.

Para una consulta nueva desde una carpeta temporal:
```sh
python verificar_reproduccion.py --vivo
```
El modo vivo consulta servidores oficiales y coteja la nueva salida con la base entregada. Si falla, conservar el error; no modificar manualmente datos ni saltar restricciones. La consulta en vivo de esta sesión no pudo concluir por resolución DNS del entorno. El modo archivo no sustituye la demostración HTTP en vivo.

Orden de los scripts: 01_extraccion_api.py, 02_scraping_web.py, 03_limpieza_datos.py y 04_analisis.py (invoca automáticamente 05_contraste_adicional.py). Para ejecutar individualmente, use una copia de trabajo y MAV_MODO=archivo para leer los archivos conservados, o MAV_MODO=vivo para descargar de nuevo. No ejecutar el modo vivo sobre el archivo histórico sin copia de seguridad.

## Integridad
SHA-256 de datos_procesados/datos_procesados_2024200487f.csv:
5415bb3ff28770e022350076531e0f17e92fb69e1849cc41cd91501e45f0135f

SHA-256 de datos_procesados/mensual_2024200487f.csv:
cec7900c8d5b4382cba9faf2540fdb784144f3ab62610480dc17f7edf23a1671

SHA-256 del PDF original de SMV:
069ea89671a2250e5e8a85b56218bc813ec61c83c9517afc279ded5342cabea2

Los manifiestos de datos originales y procesados están en metodologia/. En Linux, use sha256sum -c metodologia/sha256_originales.txt y sha256sum -c metodologia/sha256_procesados.txt después de incorporar todos los archivos.

## Organización
- codigo/: cuatro scripts exigidos y complemento estadístico.
- datos_crudos/: respuestas JSON, PDF original y extracciones CSV.
- datos_procesados/: base de colocaciones y base mensual.
- salidas/: tablas, resultados y gráficos.
- diccionario_variables.md, requirements.txt, .env.example, log_ejecucion.txt (histórico), log_verificacion.txt (prueba actual), incidencias_fuente.md y manifiestos.
- verificar_reproduccion.py: prueba independiente y criterio de equivalencia.
- documentos/: materiales académicos y enlace para QR.

El historial registra publicaciones reales en fechas distintas. El código y los datos tabulares se han actualizado; comprobar que los archivos binarios originales y figuras estén cargados antes de presentar el repositorio. La demostración en vivo, el número del tema y la aceptación del formato académico corresponden a la verificación final del estudiante y del docente.

## Declaración de apoyo técnico
Se utilizó ChatGPT para organizar materiales, revisar código, ejecutar pruebas con los archivos archivados y preparar la publicación. El estudiante debe revisar los resultados, acreditar su proceso de trabajo y explicar personalmente los scripts y su extracción.
