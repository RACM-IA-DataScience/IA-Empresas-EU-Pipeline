<p align="center">
  <img src="assets/banner.png" alt="RACM — Adopción de IA en la UE: Pipeline de Ingeniería de Datos" width="100%" />
</p>

# Pipeline de Fundamentos de Ingenieria de Datos: Adopción de IA en Empresas (UE)

Este proyecto implementa una arquitectura de datos completa (End-to-End) para el análisis de la adopción de Inteligencia Artificial en empresas de la Unión Europea durante el periodo 2021-2023. El sistema transita desde la ingesta de datos brutos hasta la exposición de insights mediante una API de Serving optimizada.

## 🛠️ Arquitectura del Pipeline

El sistema está diseñado siguiendo una arquitectura de capas para garantizar la trazabilidad y calidad del dato:

1.  **Capa RAW (Ingesta):** Carga inicial de archivos CSV con datos de la Unión Europea.
2.  **Capa EXTRACTED:** Persistencia de datos en SQLite incluyendo metadatos de auditoría (usuario y timestamp).
3.  **Capa TRANSFORMED (ETL):** * **Limpieza:** Tratamiento de formatos decimales europeos y valores nulos.
    * **Validación:** Detección y filtrado de outliers mediante el método de Rango Intercuartílico (IQR).
    * **Enriquecimiento:** Normalización Min-Max y creación de columnas derivadas (crecimiento porcentual 2021-2023).
4.  **Capa SERVING (Modelado):** Transformación de los datos a un modelo dimensional con tablas de Hechos y Dimensiones (País y Tiempo).

## 🚀 Estructura del Proyecto

El repositorio sigue una organización modular para separar los datos, la lógica y los resultados:
```text
IA-Empresas-EU-Pipeline/
├── database/           # Persistencia de datos (Estructurado)
│   └── data_base.db    # Base de datos SQLite centralizada
├── datasets/           # Origen de datos (Raw Data)
│   ├── uso_de_ia_en_empresas.csv   # Dataset original de la UE
│   └── segmentacion_ia_ue.csv      # Exportaciones de resultados
├── entregables/           # Reportes en pdf
│   ├── 1. Reporte (U1) Mapa del flujo de datos + Miniespecificación de requerimientos.pdf   # Reporte U1
│   ├── 2. Reporte (U2) Canalizacion ETL ELT y reporte de validacion.pdf   # Reporte U2
│   ├── 3. Reporte (U3) Diseño de esquema, prueba de carga y consulta.pdf   # Reporte U3
├──instrucciones/           # Indicaciones dadas por el profesor para la realizacion del pipeline
│   ├── 1. (U1) Mapa del flujo de datos + Miniespecificación de requerimientos.pdf   # Indicaciones U1
│   ├── 2. (U2) Canalizacion ETL ELT y reporte de validacion.pdf   # Indicaciones U2
│   ├── 3. (U3) Diseño de esquema, prueba de carga y consulta.pdf   # Indicaciones U3
├── notebooks/          # Unidades de ejecución lógica
│   ├── 1. (U1) Ingesta y Extracción.ipynb   # Fase inicial
│   ├── 2. (U2) ETL y Transformación.ipynb   # Fase de limpieza
│   └── 3. (U3) Modelado Dimensional.ipynb   # Fase de serving
├── reports/            # Gobernanza y Documentación
│   ├── pipeline_auditoria.log  # Registro cronológico de eventos
│   ├── lineage.json            # Trazabilidad del dato (Gobernanza)
│   └── schema_design.json      # Documentación técnica del esquema
├── .gitignore          # Archivos excluidos de Git (ej. .venv, __pycache__)
├── LICENSE             # Licencia de uso
├── README.md           # Documentación principal del proyecto
├── requirements.txt    # Recursos necesarios para la ejecución
├── serving.py          # Script que permite la ejecucion de la interfaz
└── utils.py            # Motor central y lógica del pipeline
```
## ⚙️El Motor: **utils.py**
Este archivo encapsula toda la lógica reutilizable del pipeline, permitiendo que los notebooks sean limpios y legibles:
* Gestión de Rutas: Utiliza rutas absolutas dinámicas para garantizar la portabilidad del proyecto en cualquier entorno de ejecución.
* Auditoría: Sistema de logging unificado y registro automático de linaje de datos en formato JSON.
* Algoritmos de Datos: Funciones especializadas en limpieza, detección de outliers y normalización estadística.
* Star Schema Creator: Motor de transformación para desacoplar datos planos en tablas de Hechos y Dimensiones.

**Documentación de Auditoría**
El proyecto genera automáticamente en la carpeta /reports:
* pipeline_auditoria.log: Historial cronológico de cada fase del proceso.
* lineage.json: Registro de la trazabilidad del dato y operaciones aplicadas.
* schema_design.json: Documentación técnica de la arquitectura del modelo en estrella.

## 🛠️ Tecnologías Utilizadas

* **Lenguaje:** Python 3.14
* **Librerías:** Pandas, NumPy, Scikit-learn
* **Base de Datos:** SQLite3
* **API:** FastAPI & Uvicorn


## 🏁 Instalación y Ejecución

### 1. Configurar el entorno
```bash
# Clonar el repositorio
git clone <url-del-repositorio>
cd IA-Empresas-EU-Pipeline

# Crear y activar entorno virtual
python -m venv .venv
# En Windows:
.venv\\Scripts\\activate
```

### 2. Instalar requerimientos
```bash
pip install -r requirements.txt
```
### 3. Ejecutar los Notebooks
En orden correlativo (U1, U2, U3) para reconstruir el pipeline.

### 4. Correr la API de Serving
```bash
python src/serving.py
```
Acceda a la documentación en http://127.0.0.1:8000/docs

## 📈 Resultados
* Líder de Adopción: Irlanda (8% en 2023).
* Rendimiento API: Consultas servidas en un rango de 3.15 ms a 9.19 ms.
* Calidad: Trazabilidad completa documentada en lineage.json.
-------------------------------------------
Autor: Roberto Alejandro Chagra Martínez

Curso: Fundamentos de Ingenieria de Datos - Universidad de Guadalajara (UDG)
