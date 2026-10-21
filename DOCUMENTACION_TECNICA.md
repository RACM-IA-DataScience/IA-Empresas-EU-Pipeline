# Documentación Técnica: Pipeline Medallion & Serving de Adopción de IA en Europa
**Autor:** Roberto Alejandro Chagra Martínez  
**Tecnologías:** FastAPI, Pandas, SQLite3, Uvicorn, Jupyter Notebook  
**Tipo:** Pipeline de Ingeniería de Datos y Capa de Serving Analítica  

---

## 1. Descripción del Proyecto
Arquitectura de datos estructurada bajo el patrón **Medallion Architecture** para procesar, transformar y servir indicadores de adopción de Inteligencia Artificial en empresas europeas (fuente Eurostat). Incluye capa analítica dimensional en estrella (*Star Schema*) y un microservicio en **FastAPI** para entrega de datos de alto rendimiento.

```mermaid
flowchart LR
    A["Eurostat CSV"] --> B["(U1) Ingesta RAW.ipynb
Capa Bronce"]
    B --> C["(U2) Pipeline ETL.ipynb
Capa Plata"]
    C --> D["(U3) Modelo Dimensional.ipynb
Capa Oro (Star Schema)"]
    D --> E[("SQLite: serving_fact_ia_adopcion
serving_dim_pais")]
    E --> F["serving.py (FastAPI Server)"]
    F --> G["Endpoints: /paises/top5, /paises/segmentacion"]
```

---

## 2. Módulos y Capas
* [`src/(U1) Ingesta y Exploración RAW.ipynb`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/src/%28U1%29%20Ingesta%20y%20Exploraci%C3%B3n%20RAW.ipynb): Carga de fuentes brutas ([`datasets/`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/datasets)), tipado y detección de nulos.
* [`src/(U2) Pipeline ETL y Limpieza de Datos.ipynb`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/src/%28U2%29%20Pipeline%20ETL%20y%20Limpieza%20de%20Datos.ipynb): Reglas de negocio, imputación, eliminación de duplicados y cálculo de variaciones anuales.
* [`src/(U3) Modelo Dimensional y Capa de Serving.ipynb`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/src/%28U3%29%20Modelo%20Dimensional%20y%20Capa%20de%20Serving.ipynb): Modelado estrella en [`database/data_base.db`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/database/data_base.db) con tabla de hechos `serving_fact_ia_adopcion` y dimensión `serving_dim_pais`.
* [`src/serving.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/serving.py): API REST con telemetría incorporada (`tiempo_respuesta_ms`).
* [`src/utils.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/utils.py): Motor de consultas parametrizadas, auditoría en [`results/pipeline_auditoria.log`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/results/pipeline_auditoria.log), linaje en [`results/lineage.json`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/IA-Empresas-EU-Pipeline/results/lineage.json) y conexión a SQLite.

---

## 3. Endpoints Analíticos
* `GET /`: Metadatos del autor y estado del servicio.
* `GET /paises/top5`: Retorna los 5 países europeos con mayor adopción de IA en 2023, excluyendo agregados supranacionales.
* `GET /paises/segmentacion`: Clasificación de clústeres de adopción (Avanzada, Intermedia, Emergente).

---

## 4. Guía de Ejecución
```bash
uvicorn serving:app --host 0.0.0.0 --port 8000 --reload
```
