from fastapi import FastAPI, UploadFile, WebSocket, HTTPException, File
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import asyncio
import json
from pathlib import Path
import os

from pipeline import DataProcessor
from ai_agent import AIAgent

app = FastAPI(title="DataMind API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite qualquer origem para desenvolvimento
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
data_processor = DataProcessor()
ai_agent = AIAgent()

# Store active WebSocket connections
active_connections: List[WebSocket] = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming WebSocket messages
            try:
                message = json.loads(data)
                if message["type"] == "query":
                    response = await ai_agent.process_query(
                        message["text"],
                        data_processor.get_current_data()
                    )
                    # Se resposta contém SQL, executa e gera gráfico
                    if response.get("type") == "answer" and "sql" in response["data"]:
                        try:
                            df_result = data_processor.execute_query(response["data"]["sql"])
                            # Gera gráfico Plotly básico
                            viz = response["data"].get("visualization", {})
                            plotly_data = None
                            if viz and "x" in viz and "y" in viz:
                                plotly_data = {
                                    "type": viz.get("type", "bar"),
                                    "x": df_result[viz["x"]].tolist() if viz["x"] in df_result else [],
                                    "y": df_result[viz["y"]].tolist() if viz["y"] in df_result else [],
                                    "title": viz.get("title", "Gráfico gerado pela IA")
                                }
                            response["data"]["result"] = df_result.to_dict(orient="records")
                            response["data"]["plotly"] = plotly_data
                        except Exception as e:
                            response["data"]["result"] = []
                            response["data"]["plotly"] = None
                            response["data"]["error_sql"] = str(e)
                    await websocket.send_json(response)
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
    except:
        pass
    finally:
        active_connections.remove(websocket)

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    if len(files) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 files allowed")
    
    # Create temp directory if it doesn't exist
    temp_dir = Path("temp_data")
    temp_dir.mkdir(exist_ok=True)
    

    file_paths = []
    for file in files:
        file_path = temp_dir / file.filename
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        file_paths.append(str(file_path))

    try:
        # Process files and send progress updates (síncrono)
        async def progress_callback(p):
            for ws in active_connections:
                await ws.send_json({
                    "type": "progress",
                    "value": p
                })
        await data_processor.process_files(file_paths, progress_callback)
        return {"message": "Files uploaded and processing finished"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/data/summary")
async def get_data_summary():
    """Get summary statistics and profiling information for loaded data"""
    return data_processor.get_data_summary()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)