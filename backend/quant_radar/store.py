import json, sqlite3, os
from pathlib import Path
DB=os.getenv("DATABASE_PATH","/var/data/quant_radar.db")
def connect():
    Path(DB).parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB); c.execute("""CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, scanned_at TEXT NOT NULL, symbol TEXT NOT NULL, market TEXT NOT NULL, score INTEGER NOT NULL, tier TEXT NOT NULL, payload TEXT NOT NULL)"""); c.commit(); return c
def save_scan(items, scanned_at):
    with connect() as c:
        c.executemany("INSERT INTO scans(scanned_at,symbol,market,score,tier,payload) VALUES(?,?,?,?,?,?)",
          [(scanned_at,x["symbol"],x["market"],x["score"],x["tier"],json.dumps(x)) for x in items])
        c.commit()
def latest(limit=300):
    with connect() as c:
        rows=c.execute("SELECT payload FROM scans WHERE id IN (SELECT MAX(id) FROM scans GROUP BY symbol,market) ORDER BY score DESC LIMIT ?",(limit,)).fetchall()
    return [json.loads(r[0]) for r in rows]
