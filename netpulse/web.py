from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from netpulse.diagnosi import trova_causa
from netpulse.simula import SCENARI
from netpulse.sonde import esegui

STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(title="NetPulse", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.middleware("http")
async def senza_cache(request, call_next):
    risposta = await call_next(request)
    risposta.headers["Cache-Control"] = "no-cache"
    return risposta


@app.get("/")
def pagina():
    return FileResponse(STATIC / "index.html")


@app.get("/api/stato")
def stato(scenario: str | None = None):
    if scenario is not None and scenario not in SCENARI:
        raise HTTPException(404, "Scenario sconosciuto")
    prove = esegui() if scenario is None else SCENARI[scenario]
    return {
        "ora": datetime.now(timezone.utc).isoformat(),
        "simulazione": scenario is not None,
        "diagnosi": asdict(trova_causa(prove)),
        "prove": {nome: asdict(e) for nome, e in prove.items()},
    }
