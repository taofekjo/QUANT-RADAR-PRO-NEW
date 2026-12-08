# QUANT RADAR PRO — Pre-Explosion Web Scanner

Isolated PWA workspace on `feature/quant-radar-pre-explosion-web`; existing Android project and `main` remain untouched.

## Included
- Responsive Arabic-first dashboard with English toggle.
- 30-second scan cycle and manual scan.
- Public Binance Spot and USDⓈ-M Futures ticker/candle data, with Bybit public linear ticker fallback.
- Experimental pre-breakout heuristic from 5-minute volume expansion, recent range compression, short momentum and overextended-move penalty.
- PWA manifest and service worker.
- Research/simulation only; no exchange credentials or order placement.

## Scope and limitations
Original implementation inspired by public-facing workflows of ChartScout, ClosedCandle, CoinBeacon and CoinMarketGuy. It does not copy proprietary source code, private models, paid datasets or undocumented APIs. DEX-specific feeds, historical Open Interest confirmation, persistent signal outcomes, backend scheduling and Telegram notifications remain follow-on integration work. Current score is a heuristic ranking, not a calibrated probability or guarantee of a future pump.

## Run
Serve this directory over HTTPS or localhost and open `index.html`.