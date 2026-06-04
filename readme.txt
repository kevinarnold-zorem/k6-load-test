README - Prueba de Carga Login
===============================
Proyecto : K6 Load Test - FakeStore Login
Herramienta: K6
Fecha    : Junio 2026
Autor    : Kevin Huamani

-------------------------------------------------------
VERSIONES
-------------------------------------------------------

- k6 v0.55.0 o superior
  Verificar: k6 version

- Python 3.8+
  Verificar: python3 --version

- pip packages: pandas, matplotlib
  Instalar : pip3 install pandas matplotlib

-------------------------------------------------------
PRE-REQUISITOS
-------------------------------------------------------

1. Instalar k6:
   Mac:     brew install k6
   Windows: winget install k6 --source winget
   Linux:   sudo apt install k6
   O descargar desde: https://k6.io/docs/get-started/installation/

2. Instalar Python 3:
   Mac:     brew install python
   Windows: https://www.python.org/downloads/
   Luego:   pip3 install pandas matplotlib

3. Conexion a internet
   El test consume la API publica:
   https://fakestoreapi.com/auth/login

-------------------------------------------------------
INSTALACION
-------------------------------------------------------

1. Clonar el repositorio:
   git clone https://github.com/kevinarnold-zorem/k6-load-test

2. Ingresar a la carpeta:
   cd k6-load-test

3. Verificar que existen los archivos:
   - login-load-test.js  (script principal)
   - users.csv           (datos de entrada)
   - generate_chart.py   (generador de grafico)
   - reports/            (carpeta de reportes)

-------------------------------------------------------
EJECUCION
-------------------------------------------------------

OPCION 1 - Solo ejecutar la prueba:
   k6 run login-load-test.js

OPCION 2 - Ejecutar y generar grafico con datos reales:
   k6 run --out csv=reports/metrics.csv login-load-test.js
   python3 generate_chart.py

El reporte HTML se genera automaticamente en:
   reports/report.html

El grafico PNG se genera en:
   reports/chart_vus_reqs.png

Ver reporte HTML:
   Mac/Linux : open reports/report.html
   Windows   : start reports/report.html

Ver grafico:
   Mac/Linux : open reports/chart_vus_reqs.png
   Windows   : start reports/chart_vus_reqs.png

-------------------------------------------------------
ESTRUCTURA DEL PROYECTO
-------------------------------------------------------

k6-load-test/
├── login-load-test.js     -> Script principal k6
├── users.csv              -> Credenciales parametrizadas
├── generate_chart.py      -> Generador de graficos (Python)
├── readme.txt             -> Este archivo
├── conclusiones.txt       -> Hallazgos del ejercicio
├── InformeResultados.docx -> Informe oficial de resultados
└── reports/
    ├── metrics.csv        -> Datos raw por segundo (k6 output)
    ├── summary.json       -> Resumen JSON de la ejecucion
    ├── report.html        -> Reporte HTML (k6-reporter)
    └── chart_vus_reqs.png -> Grafico VUs vs http_reqs

-------------------------------------------------------
DATOS DE ENTRADA (users.csv)
-------------------------------------------------------

El archivo users.csv contiene las credenciales
parametrizadas para la prueba:

   username,password
   donero,ewedon
   kevinryan,kev02937@
   johnd,m38rmF$
   derek,jklg*_56
   mor_2314,83r5^_

Los usuarios se asignan ciclicamente a los VUs
durante la ejecucion.

-------------------------------------------------------
ESCENARIO DE PRUEBA
-------------------------------------------------------

- Tipo         : constant-arrival-rate
- TPS          : 22 iteraciones por segundo
- Duracion     : 30 segundos
- VUs iniciales: 50
- VUs maximos  : 100

-------------------------------------------------------
UMBRALES (THRESHOLDS)
-------------------------------------------------------

- TPS minimos          : >= 20 req/s
- Tiempo respuesta p95 : < 1500ms
- Tasa de error        : < 3%
- Peticiones fallidas  : 0%

-------------------------------------------------------
RESULTADOS OBTENIDOS
-------------------------------------------------------

- Total peticiones : 661
- TPS alcanzados   : 21.67/s      PASS
- Tiempo promedio  : 415ms
- Percentil 95     : 483ms        PASS
- Tasa de error    : 0.00%        PASS
- Checks           : 100% (1983/1983)

-------------------------------------------------------
GENERACION DEL INFORME
-------------------------------------------------------

El archivo InformeResultados.pages se genera a partir
de los datos de la ejecucion e incluye:

- Informacion general de la prueba
- Resultados detallados con tablas
- Tiempos de respuesta (avg, min, max, p90, p95)
- Metricas de red completas
- Evaluacion de umbrales con estado PASS/FAIL
- Grafico real de VUs vs HTTP Requests/s
- Analisis del diagrama por fases
- Hallazgos, conclusiones

