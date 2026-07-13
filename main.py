"""
Homelab Dashboard — API principal
FastAPI + WebSockets + SSH a ubuntu-kun
"""

import asyncio
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from metrics import collect_all

REFRESH_INTERVAL = int(os.getenv("REFRESH_INTERVAL", "4"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[Dashboard] Iniciando — conectando a ubuntu-kun...")
    yield
    print("[Dashboard] Servidor detenido.")


app = FastAPI(
    title="Homelab Dashboard",
    description="Monitoreo en tiempo real de ubuntu-kun via SSH + WebSockets.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/metrics", summary="Snapshot de métricas")
async def get_metrics() -> dict:
    """Retorna un snapshot actual de todas las métricas del servidor."""
    return await asyncio.to_thread(collect_all)


@app.get("/api/health", summary="Health check")
async def health() -> dict:
    return {"status": "ok", "target": "ubuntu-kun @ 192.168.1.200"}


@app.websocket("/ws/metrics")
async def metrics_websocket(websocket: WebSocket):
    """
    WebSocket que emite métricas cada REFRESH_INTERVAL segundos.
    El cliente se conecta una vez y recibe actualizaciones automáticas.
    """
    await websocket.accept()
    print(f"[WS] Cliente conectado: {websocket.client}")
    try:
        while True:
            data = await asyncio.to_thread(collect_all)
            await websocket.send_json(data)
            await asyncio.sleep(REFRESH_INTERVAL)
    except WebSocketDisconnect:
        print(f"[WS] Cliente desconectado: {websocket.client}")
    except Exception as exc:
        print(f"[WS] Error: {exc}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=9000, reload=False)
