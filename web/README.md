# QUANT RADAR PRO — Pre-Explosion Intelligence PWA

Isolated implementation branch: `feature/quant-radar-pre-explosion-web`. The Android project and `main` branch are not modified.

## Current implementation
- Arabic-first responsive PWA, install manifest and service worker.
- Dashboard, Opportunity Radar, Monitoring Room, Market Intelligence, Futures Lab, DEX Radar, AI Brain, Notification Center, Backtesting status and Settings.
- FastAPI backend with a 30-second background scan loop, SQLite signal persistence, health/status/opportunities/manual scan endpoints.
- Public market data adapters: Binance Spot and USDⓈ-M Futures; Bybit public linear ticker fallback.
- Futures funding rate, current open interest and order-book imbalance are fetched for analyzed Futures candidates when available.
- DEX Screener latest token-profile discovery is exposed separately and is **not** promoted to a validated trading signal.
- Explainable pre-move scoring: volume anomaly, range compression, short momentum, trend and late-move rejection.
- Unit tests for score bounds, explainability and late-move rejection.
- Paper-only: no exchange keys, order endpoints, execution or live trading.

## Deploy
- Static PWA root: `web/`.
- API service Dockerfile: `backend/Dockerfile`.
- API endpoints: `/health`, `/api/status`, `/api/opportunities`, `POST /api/scan`.
- Set API URL in PWA Settings after API deployment.
- SQLite is currently local to the container unless a persistent disk is mounted. Production multi-instance use should migrate to managed PostgreSQL.

## Coverage and maturity limits
- The public ticker universe is discovered from available exchange feeds; deep candle analysis is rate-limited to the top 120 candidates each cycle. The 30-second interval is a scheduler target, not a guarantee that all candidates finish within 30 seconds.
- Binance is primary. Bybit is currently a fallback, not a fully parallel Spot+Futures adapter. OKX/MEXC adapters remain to be added.
- DEX integration currently discovers recent token profiles only. It does not yet enumerate every chain/pair or validate contract safety, liquidity depth, holder concentration or honeypot risk. DEX signals remain discovery-only.
- Derivatives and order-book features are partial and provider/region dependent. Open interest is a current snapshot; historical OI change and long/short ratios are not implemented.
- Backtesting UI is explicitly marked unavailable until forward-return outcomes and walk-forward validation are implemented. No win-rate claims.
- AI Brain is a deterministic, explainable rule aggregator, not a trained machine-learning model.
- Telegram/push notification delivery and persistent user-configured watchlists are not enabled in this build.
- Scores are heuristic rankings, not calibrated probabilities, financial advice or guarantees.

## Local API run
```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. uvicorn main:app --reload
```
