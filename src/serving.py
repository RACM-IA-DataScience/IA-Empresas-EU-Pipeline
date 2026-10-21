from fastapi import FastAPI, HTTPException
import utils
app = FastAPI(
    title="API de Adopción de IA - UE",
    description="Servicio de consulta analítica de la capa de Serving",
    version="1.0.0"
)

@app.get("/")
def inicio():
    return {
        "mensaje": "API de Arquitectura de Sistemas de IA Operativa",
        "autor": "Roberto Alejandro Chagra Martinez",
        "capa": "Serving"
    }

@app.get("/paises/segmentacion")
def api_segmentacion():
    """Retorna la clasificación de países por nivel de adopción en 2023."""
    try:
        return utils.obtener_segmentacion_ia()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/paises/top5")
def api_top5():
    """Retorna los 5 países con mayor adopción en 2023 (sin agregados regionales)."""
    query_top = """
        SELECT p.Nombre_Pais, f.Valor_Adopcion 
        FROM serving_fact_ia_adopcion f
        JOIN serving_dim_pais p ON f.Pais_ID = p.Pais_ID
        WHERE f.Anio = 2023 
          AND p.Nombre_Pais NOT IN ('UE-27', 'Eurozona')
        ORDER BY f.Valor_Adopcion DESC 
        LIMIT 5
    """
    try:
        resultado, tiempo = utils.ejecutar_consulta_con_tiempo(query_top)
        return {
            "tiempo_respuesta_ms": round(tiempo, 2),
            "data": resultado.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)