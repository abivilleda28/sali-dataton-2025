from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import pandas as pd
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
DATABASES = {
    "alertas_vehiculos": BASE_DIR / "analisis_declaraciones_alertas.db",
    "alertas_crecimiento": BASE_DIR / "analisis_declaraciones_alertas_crecimiento.db",
    "alertas_ingresos": BASE_DIR / "analisis_declaraciones_alertas_ingresos.db",
    "alertas_vehiculos_extra": BASE_DIR / "analisis_declaraciones_alertas_vehiculos.db",
}

def replace_nan_with_none(obj):
    """Replace NaN values with None for JSON serialization"""
    if isinstance(obj, float):
        if pd.isna(obj):
            return None
        return float(obj)
    elif isinstance(obj, dict):
        return {k: replace_nan_with_none(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [replace_nan_with_none(item) for item in obj]
    return obj

def detect_anomalies(conn, table_name):
    """Detect anomalies using IQR method"""
    try:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        
        total_rows = len(df)
        anomaly_rows = set()
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            anomalies = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
            anomaly_rows.update(anomalies.index.tolist())
        
        anomaly_count = len(anomaly_rows)
        anomaly_percentage = (anomaly_count / total_rows * 100) if total_rows > 0 else 0
        
        return {
            "anomaly_count": int(anomaly_count),
            "total_rows": int(total_rows),
            "anomaly_percentage": float(anomaly_percentage)
        }
    except Exception as e:
        logger.error(f"Error detecting anomalies in {table_name}: {e}")
        return {"anomaly_count": 0, "total_rows": 0, "anomaly_percentage": 0.0}

@app.get("/")
def read_root():
    return {"message": "SALI API is running"}

@app.get("/api/database-names")
def get_database_names():
    return {"databases": list(DATABASES.keys())}

@app.get("/api/database/{db_name}/stats")
def get_database_stats(db_name: str):
    db_path = DATABASES.get(db_name)
    if not db_path or not db_path.exists():
        return {"error": "Database not found"}
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    stats = {}
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        stats[table] = count
    
    conn.close()
    return replace_nan_with_none(stats)

@app.get("/api/database/{db_name}/anomalies")
def get_database_anomalies(db_name: str):
    db_path = DATABASES.get(db_name)
    if not db_path or not db_path.exists():
        return {"error": "Database not found"}
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    anomalies = {}
    for table in tables:
        anomalies[table] = detect_anomalies(conn, table)
    
    conn.close()
    return {"anomalies": replace_nan_with_none(anomalies)}

@app.get("/api/database/{db_name}/charts")
def get_database_charts(db_name: str):
    db_path = DATABASES.get(db_name)
    if not db_path or not db_path.exists():
        return {"error": "Database not found"}
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    charts = []
    for table in tables:
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 100", conn)
            
            categorical_cols = df.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                col = categorical_cols[0]
                distribution = df[col].value_counts().head(10)
                
                chart_data = [
                    {str(cat): int(count) for cat, count in zip([distribution.index[i]], [distribution.values[i]])}
                    for i in range(len(distribution))
                ]
                
                charts.append({
                    "table": table,
                    "type": "distribution",
                    "column": col,
                    "data": chart_data
                })
        except Exception as e:
            logger.error(f"Error creating chart for {table}: {e}")
    
    conn.close()
    return {"charts": replace_nan_with_none(charts)}

@app.get("/api/dashboard-stats")
def get_dashboard_stats():
    db_path = DATABASES.get("alertas_vehiculos")
    if not db_path or not db_path.exists():
        return {"error": "Database not found"}
    
    conn = sqlite3.connect(db_path)
    
    try:
        df_inst = pd.read_sql_query(
            "SELECT INSTITUCION, COUNT(*) as count FROM alertas_vehiculos GROUP BY INSTITUCION ORDER BY count DESC LIMIT 10",
            conn
        )
        
        df_tipos = pd.read_sql_query(
            "SELECT MENSAJEERROR as tipo, COUNT(*) as count FROM alertas_vehiculos GROUP BY MENSAJEERROR ORDER BY count DESC LIMIT 10",
            conn
        )
        
        alertas_por_institucion = df_inst.to_dict('records')
        tipos_anomalias = df_tipos.to_dict('records')
        
        conn.close()
        
        return replace_nan_with_none({
            "alertas_por_institucion": alertas_por_institucion,
            "tipos_anomalias": tipos_anomalias
        })
    except Exception as e:
        conn.close()
        logger.error(f"Error in dashboard stats: {e}")
        return {"alertas_por_institucion": [], "tipos_anomalias": []}

@app.get("/api/all-databases/summary")
def get_all_databases_summary():
    summary = {}
    for db_name, db_path in DATABASES.items():
        if db_path.exists():
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            total_records = 0
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                total_records += cursor.fetchone()[0]
            
            summary[db_name] = {
                "tables": len(tables),
                "total_records": total_records
            }
            conn.close()
    
    return replace_nan_with_none(summary)
