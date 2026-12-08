from __future__ import annotations
from statistics import mean
from typing import Any

def analyze_ohlcv(candles: list[list[Any]], ticker: dict[str, Any]) -> dict[str, Any]:
    """Explainable pre-move heuristic. Scores are rankings, never probabilities."""
    if len(candles) < 20:
        raise ValueError("at least 20 candles required")
    closes=[float(c[4]) for c in candles]
    highs=[float(c[2]) for c in candles]
    lows=[float(c[3]) for c in candles]
    volumes=[float(c[5]) for c in candles]
    price=closes[-1]
    if price <= 0: raise ValueError("invalid close")
    base=mean(volumes[:-4]) if mean(volumes[:-4]) else 0.0
    recent=mean(volumes[-4:])
    volume_ratio=recent/base if base else 0.0
    narrow=max(highs[-12:])-min(lows[-12:])
    broad=max(highs[:-12])-min(lows[:-12])
    squeeze=max(0.0,min(1.0,1.0-(narrow/broad))) if broad>0 else 0.0
    momentum=(closes[-1]/closes[-2]-1)*100 if closes[-2] else 0.0
    change=float(ticker.get("priceChangePercent",0) or 0)
    trend=all(closes[i]>=closes[i-1] for i in range(len(closes)-6,len(closes)))
    vol_score=min(25,max(0,(volume_ratio-1)*12))
    squeeze_score=squeeze*25
    momentum_score=min(20,max(0,momentum*18+8))
    extension_penalty=max(0,change-12)*1.5
    trend_score=8 if trend else 0
    score=round(max(0,min(100,vol_score+squeeze_score+momentum_score+trend_score+15-extension_penalty)))
    reasons=[
      {"engine":"volume","value":round(volume_ratio,2),"reason":f"Recent 4-candle volume / baseline: {volume_ratio:.2f}x"},
      {"engine":"pattern","value":round(squeeze*100,1),"reason":f"Recent range compression: {squeeze*100:.1f}%"},
      {"engine":"momentum","value":round(momentum,3),"reason":f"Last 5m candle momentum: {momentum:.3f}%"},
      {"engine":"trend","value":trend,"reason":"Short sequence rising" if trend else "Short trend not confirmed"}
    ]
    late=change>=18
    tier="REJECTED" if late else ("GOLD" if score>=75 else "GREEN" if score>=60 else "SILVER" if score>=45 else "WATCH")
    return {"score":score,"tier":tier,"price":price,"change_24h":change,"quote_volume":float(ticker.get("quoteVolume",0) or 0),
      "volume_ratio":round(volume_ratio,3),"compression":round(squeeze,3),"momentum":round(momentum,4),
      "late_move":late,"reasons":reasons,"risk":"Late move filter" if late else ("Volume confirmation weak" if volume_ratio<1.2 else "Monitor breakout and liquidity")}
