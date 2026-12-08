from __future__ import annotations
import asyncio, os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from quant_radar.scanner import Scanner
from quant_radar.store import latest
scanner=Scanner()
async def loop():
    while True:
        try: await scanner.run()
        except Exception as e: scanner.last_error=str(e)[:300]
        await asyncio.sleep(30)
@asynccontextmanager
async def lifespan(app:FastAPI):
    task=asyncio.create_task(loop())
    yield
    task.cancel()
    try: await task
    except asyncio.CancelledError: pass
    await scanner.data.close()
app=FastAPI(title="QUANT RADAR PRO API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","*").split(","),allow_methods=["GET","POST"],allow_headers=["*"])
@app.get("/health")
async def health(): return {"status":"ok","service":"quant-radar-pro","trading_mode":"PAPER_ONLY","live_trading_enabled":False}
@app.get("/api/status")
async def status(): return {**scanner.status(),"last_error":scanner.last_error}
@app.get("/api/opportunities")
async def opportunities(limit:int=200): return {"items":latest(max(1,min(limit,500))),"paper_only":True}
@app.post("/api/scan")
async def scan(): return {"items":await scanner.run(),"status":scanner.status(),"paper_only":True}
@app.get("/api/dex")
async def dex(): return {"profiles_seen":scanner.dex_count,"source":"DEX Screener latest token profiles","signal_status":"discovery_only"}
