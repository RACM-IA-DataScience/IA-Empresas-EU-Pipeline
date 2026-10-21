import sqlite3
import pandas as pd
import json
import time
import os
from datetime import datetime

# ================= 1. CONFIGURACIÓN DE RUTAS Y ENTORNO =================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Definición de las tres carpetas principales solicitadas
DATASETS_DIR = os.path.join(BASE_DIR, 'datasets')  # Origen de CSVs
DATABASE_DIR = os.path.join(BASE_DIR, 'database')  # Destino de archivos .db
REPORTS_DIR = os.path.join(BASE_DIR, 'results')  # Logs y documentación JSON

# Rutas centralizadas de archivos
DB_PATH = os.path.join(DATABASE_DIR, 'data_base.db')
AUDIT_LOG = os.path.join(REPORTS_DIR, 'pipeline_auditoria.log')
LINEAGE_PATH = os.path.join(REPORTS_DIR, 'lineage.json')
SCHEMA_PATH = os.path.join(REPORTS_DIR, 'schema_design.json')

# Alias de compatibilidad para Notebooks anteriores
LOGS_PATH = AUDIT_LOG
TRANSFORM_LOG_PATH = AUDIT_LOG

# Inicialización automática de la estructura de carpetas
os.makedirs(DATASETS_DIR, exist_ok=True)
os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)


def listar_tablas():
    """Devuelve una lista con los nombres de todas las tablas en la base de datos."""
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT name FROM sqlite_master WHERE type='table';"
    tablas = pd.read_sql_query(query, conn)
    conn.close()
    return tablas['name'].tolist()


# ================= 2. UTILIDADES DE AUDITORÍA Y CONTROL =================
def escribir_log(fase, mensaje):
    """Sistema único de logging para el pipeline."""
    with open(AUDIT_LOG, 'a', encoding='utf-8') as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {fase.upper()}: {mensaje}\n")


def registrar_lineage(tabla_origen, tabla_destino, operaciones):
    """Registra la trazabilidad de los datos (Gobernanza)."""
    lineage_data = {
        "timestamp": datetime.now().isoformat(),
        "origen": tabla_origen,
        "destino": tabla_destino,
        "operaciones": operaciones,
        "autor": "Roberto Alejandro Chagra Martinez"
    }
    with open(LINEAGE_PATH, 'w', encoding='utf-8') as f:
        json.dump(lineage_data, f, indent=4, ensure_ascii=False)


# ================= 3. FASE DE INGESTA Y EXTRACCIÓN (U1) =================
def ingestar_csv_a_raw(nombre_csv):
    """Carga inicial del CSV buscando en /datasets y guardando en /database."""
    ruta_csv = os.path.join(DATASETS_DIR, nombre_csv)

    if not os.path.exists(ruta_csv):
        escribir_log("ERROR", f"No se encontró {nombre_csv} en {DATASETS_DIR}")
        raise FileNotFoundError(f"El archivo {nombre_csv} debe estar en la carpeta /datasets")

    df = pd.read_csv(ruta_csv, sep=';', decimal=',', encoding='utf-8')

    conn = sqlite3.connect(DB_PATH)
    df.to_sql('raw_ia_empresas', conn, if_exists='replace', index=False)
    conn.close()

    escribir_log("INGEST", f"Cargados {len(df)} registros desde /datasets/{nombre_csv} hacia /database/data_base.db")
    return df


def extraer_datos(tabla):
    """Extracción genérica con metadatos de auditoría."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM {tabla}", conn)
    conn.close()

    df['fecha_extraccion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    df['usuario_extraccion'] = 'Roberto Alejandro Chagra Martinez'
    return df


def registrar_extraccion(df, tabla_destino):
    """Guarda el DataFrame en la base de datos y registra el evento en el log."""
    conn = sqlite3.connect(DB_PATH)
    df.to_sql(tabla_destino, conn, if_exists='replace', index=False)
    conn.close()
    escribir_log("EXTRACT", f"Se guardaron {len(df)} registros en {tabla_destino}")


extraer_desde_raw = extraer_datos


# LOGS_PATH ya está definido arriba

# ================= 4. FASE DE TRANSFORMACIÓN / ETL (U2) =================
def limpiar_y_preparar(df):
    """Limpieza básica y conversión de tipos."""
    df_clean = df.dropna(subset=['Parámetro']).copy()
    for col in ['2021', '2023']:
        if df_clean[col].dtype == 'object':
            df_clean[col] = df_clean[col].str.replace(',', '.').astype(float)
    return df_clean


limpiar_y_castear = limpiar_y_preparar


def inspeccionar_dataset(df):
    """Muestra información básica del dataframe."""
    print(df.info())
    return df.head()


def detectar_outliers_iqr(df, columna):
    """Elimina valores atípicos asegurando que la columna sea numérica."""
    df[columna] = pd.to_numeric(df[columna], errors='coerce')
    df_temp = df.dropna(subset=[columna])

    Q1 = df_temp[columna].quantile(0.25)
    Q3 = df_temp[columna].quantile(0.75)
    IQR = Q3 - Q1

    limite_inferior = Q1 - 1.5 * IQR
    limite_superior = Q3 + 1.5 * IQR

    df_filtrado = df[(df[columna] >= limite_inferior) & (df[columna] <= limite_superior)]

    escribir_log("TRANSFORM", f"Columna {columna}: {len(df) - len(df_filtrado)} outliers eliminados.")
    return df_filtrado


def normalizar_minmax(df, columna):
    """Aplica normalización 0-1 a una columna."""
    min_v, max_v = df[columna].min(), df[columna].max()
    df[f'{columna}_norm'] = (df[columna] - min_v) / (max_v - min_v)
    return df


def agregar_columna_derivada(df):
    """Calcula el crecimiento porcentual de adopción de IA entre 2021 y 2023."""
    df = df.copy()
    df['2023'] = pd.to_numeric(df['2023'], errors='coerce')
    df['2021'] = pd.to_numeric(df['2021'], errors='coerce')

    df['crecimiento_ia_21_23_pct'] = ((df['2023'] - df['2021']) / df['2021']) * 100

    escribir_log("TRANSFORM", "Columna derivada 'crecimiento_ia_21_23_pct' creada exitosamente.")
    return df


# ================= 5. FASE DE MODELADO Y SERVING (U3) =================
def crear_modelo_dimensional(df):
    """Transforma el dataframe plano en un Star Schema."""
    paises = df['Parámetro'].unique()
    df_dim_pais = pd.DataFrame({
        'Pais_ID': range(1, len(paises) + 1),
        'Nombre_Pais': paises
    })

    df_dim_tiempo = pd.DataFrame({
        'Tiempo_ID': [1, 2],
        'Anio': [2021, 2023]
    })

    df_fact = df.melt(id_vars=['Parámetro'], value_vars=['2021', '2023'],
                      var_name='Anio', value_name='Valor_Adopcion')

    mapa_paises = dict(zip(df_dim_pais['Nombre_Pais'], df_dim_pais['Pais_ID']))
    df_fact['Pais_ID'] = df_fact['Parámetro'].map(mapa_paises)
    df_fact = df_fact[['Pais_ID', 'Anio', 'Valor_Adopcion']]

    return df_fact, df_dim_pais, df_dim_tiempo


def cargar_datos_transformados():
    """Extrae los datos finales desde /database para iniciar el serving."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM transformed_ia_empresas", conn)
    conn.close()
    return df


def ejecutar_consulta_con_tiempo(query):
    """Ejecuta SQL y mide latencia en ms."""
    conn = sqlite3.connect(DB_PATH)
    inicio = time.perf_counter()
    res = pd.read_sql_query(query, conn)
    tiempo_ms = (time.perf_counter() - inicio) * 1000
    conn.close()
    return res, tiempo_ms


# ================= 6. INTERFAZ DE SERVING (API) =================
def obtener_segmentacion_ia():
    """Lógica de negocio para la categorización de madurez digital."""
    query = """
            SELECT Parámetro AS Pais, \
                   "2023",
                   CASE
                       WHEN "2023" > 12 THEN 'Adopción Alta'
                       WHEN "2023" BETWEEN 7 AND 12 THEN 'Adopción Media'
                       ELSE 'Adopción Baja'
                       END   AS Segmento_Digital
            FROM transformed_ia_empresas
            WHERE Pais NOT IN ('UE-27', 'Eurozona')
            ORDER BY "2023" DESC; \
            """
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df.to_dict(orient='records')


def generar_documentacion_esquema():
    """Genera el JSON técnico en la carpeta /reports."""
    schema_design = {
        "proyecto": "IA-Empresas-EU-Pipeline",
        "arquitectura": "Star Schema",
        "capas": ["RAW", "EXTRACTED", "TRANSFORMED", "SERVING"],
        "ultima_actualizacion": str(pd.Timestamp.now())
    }
    with open(SCHEMA_PATH, 'w', encoding='utf-8') as f:
        json.dump(schema_design, f, indent=4, ensure_ascii=False)
    return SCHEMA_PATH