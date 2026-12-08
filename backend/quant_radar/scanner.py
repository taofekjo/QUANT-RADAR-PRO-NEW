from __future__ import annotations
import asyncio
from datetime import datetime, timezone
from .providers import MarketData
from .engines import analyze_ohlcv
from .store import save_scan, latest
class Scanner:
    def __init__(self):
        self.data=MarketData(); self.lock=asyncio.Lock(); self.last_scan=None; self.last_error=None; self.universe=0; self.dex_count=0
    async def run(self):
        if self.lock.locked(): return latest()
        async with self.lock:
            tickers=await self.data.tickers(); self.universe=len(tickers)
            tickers=sorted(tickers,key=lambda x:float(x.get("quoteVolume",0) or 0),reverse=True)
            # Wide universe discovery; deep candle analysis is rate-limited to top liquid candidates each cycle.
            candidates=tickers[:120]; sem=asyncio.Semaphore(8)
            async def one(t):
                async with sem:
                    try:
                        candles=await self.data.candles(t["symbol"],t["market"])
                        result=analyze_ohlcv(candles,t)
                        result.update({"symbol":t["symbol"],"market":t["market"],"source":"Binance public"})
                        if t["market"]=="FUTURES":
                            result["derivatives"]=await self.data.derivatives(t["symbol"])
                            result["orderbook"]=await self.data.orderbook(t["symbol"])
                        return result
                    except Exception:return None
            results=await asyncio.gather(*(one(t) for t in candidates))
            # DEX token profiles are surfaced separately; a profile alone is not promoted to a trade signal.
            dex=await self.data.dex_trending(); self.dex_count=len(dex)
            stamp=datetime.now(timezone.utc).isoformat()
            clean=[x for x in results if x]
            save_scan(clean,stamp); self.last_scan=stamp; self.last_error=None
            return clean
    def status(self):
        return {"trading_mode":"PAPER_ONLY","live_trading_enabled":False,"scan_interval_seconds":30,"last_scan":self.last_scan,
          "universe_discovered":self.universe,"deep_analyzed":len(latest()),"dex_profiles_seen":self.dex_count,
          "sources":self.data.health,"engines":{"pattern":"active","volume":"active","momentum":"active","derivatives":"partial","orderbook":"partial","dex":"discovery_only","calibrated_ml":"not_implemented"}}
