from __future__ import annotations
import asyncio, httpx
from typing import Any
BINANCE="https://api.binance.com"; FUTURES="https://fapi.binance.com"; BYBIT="https://api.bybit.com"; DEX="https://api.dexscreener.com"
class MarketData:
    def __init__(self):
        self.client=httpx.AsyncClient(timeout=8.0,headers={"User-Agent":"QuantRadarPro/1.0"})
        self.health={}
    async def close(self): await self.client.aclose()
    async def get(self,url,params=None):
        r=await self.client.get(url,params=params); r.raise_for_status(); return r.json()
    async def tickers(self):
        async def pull(name,url):
            try:
                data=await self.get(url); self.health[name]={"status":"online"}
                return data
            except Exception as e:
                self.health[name]={"status":"offline","detail":str(e)[:180]}; return []
        spot,futures=await asyncio.gather(pull("binance_spot",BINANCE+"/api/v3/ticker/24hr"),pull("binance_futures",FUTURES+"/fapi/v1/ticker/24hr"))
        out=[]
        for market,data in (("SPOT",spot),("FUTURES",futures)):
            out.extend([{**x,"market":market} for x in data if x.get("symbol","").endswith("USDT")])
        if not out:
            try:
                d=await self.get(BYBIT+"/v5/market/tickers",{"category":"linear"})
                out=[{"symbol":x["symbol"],"lastPrice":x["lastPrice"],"priceChangePercent":float(x.get("price24hPcnt",0))*100,"quoteVolume":x.get("turnover24h",0),"market":"BYBIT"} for x in d["result"]["list"] if x["symbol"].endswith("USDT")]
                self.health["bybit_public"]={"status":"online"}
            except Exception as e: self.health["bybit_public"]={"status":"offline","detail":str(e)[:180]}
        return out
    async def candles(self,symbol,market):
        base=FUTURES if market=="FUTURES" else BINANCE
        path="/fapi/v1/klines" if market=="FUTURES" else "/api/v3/klines"
        return await self.get(base+path,{"symbol":symbol,"interval":"5m","limit":30})
    async def derivatives(self,symbol):
        try:
            premium=await self.get(FUTURES+"/fapi/v1/premiumIndex",{"symbol":symbol})
            oi=await self.get(FUTURES+"/fapi/v1/openInterest",{"symbol":symbol})
            return {"status":"online","funding_rate":float(premium.get("lastFundingRate",0)),"open_interest":float(oi.get("openInterest",0))}
        except Exception as e:return {"status":"partial","detail":str(e)[:120]}
    async def orderbook(self,symbol):
        try:
            book=await self.get(FUTURES+"/fapi/v1/depth",{"symbol":symbol,"limit":20})
            bids=sum(float(x[0])*float(x[1]) for x in book["bids"]); asks=sum(float(x[0])*float(x[1]) for x in book["asks"])
            total=bids+asks
            return {"status":"online","imbalance":round((bids-asks)/total,4) if total else 0}
        except Exception as e:return {"status":"partial","detail":str(e)[:120]}
    async def dex_trending(self):
        try:
            profiles=await self.get(DEX+"/token-profiles/latest/v1")
            self.health["dexscreener"]={"status":"online"}
            return profiles[:100] if isinstance(profiles,list) else []
        except Exception as e:
            self.health["dexscreener"]={"status":"offline","detail":str(e)[:180]}; return []
