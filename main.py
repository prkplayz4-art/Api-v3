from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import threading
import time
from datetime import datetime, timezone
from scraper import get_stock, FRUIT_DATA, enrich_fruit

app = FastAPI(
    title="🍎 NAGIBLOX Stock API",
    description="Live Blox Fruits Normal & Mirage stock with Beli/Robux prices.",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_cache: dict = {}
_lock = threading.Lock()
REFRESH_EVERY = 60 * 8  # refresh every 8 minutes


def _refresh():
    global _cache
    print(f"[{datetime.now(timezone.utc).isoformat()}] Refreshing...")
    data = get_stock()
    with _lock:
        _cache = data
    n = len(data["normal_stock"])
    m = len(data["mirage_stock"])
    src = data["source_used"]
    print(f"  Done — Normal: {n} | Mirage: {m} | Source: {src}")
    if data.get("scraper_results"):
        for r in data["scraper_results"]:
            print(f"    [{r['source']}] normal={r['normal_count']} mirage={r['mirage_count']}"
                  + (f" ERROR: {r['error']}" if r.get("error") else ""))


def _bg():
    while True:
        time.sleep(REFRESH_EVERY)
        try:
            _refresh()
        except Exception as e:
            print(f"BG error: {e}")


@app.on_event("startup")
def startup():
    _refresh()
    threading.Thread(target=_bg, daemon=True).start()


@app.get("/")
def root():
    with _lock:
        cached = bool(_cache)
    return {
        "api": "🍎 NAGIBLOX — Blox Fruits Stock API",
        "status": "online",
        "cache_ready": cached,
        "endpoints": {
            "GET /stock":         "Normal + Mirage stock with prices",
            "GET /stock/normal":  "Normal dealer only",
            "GET /stock/mirage":  "Mirage dealer only",
            "GET /fruits":        "All fruits + prices",
            "GET /fruits/{name}": "One fruit info",
            "GET /refresh":       "Force fresh scrape",
            "GET /health":        "Health check",
        },
    }


@app.get("/stock")
def all_stock():
    with _lock:
        data = dict(_cache)
    if not data:
        raise HTTPException(503, "Cache warming up, try in 15 seconds.")
    return JSONResponse(content=data)


@app.get("/stock/normal")
def normal_stock():
    with _lock:
        data = dict(_cache)
    if not data:
        raise HTTPException(503, "Cache warming up.")
    return JSONResponse(content={
        "timestamp":     data.get("timestamp"),
        "normal_stock":  data.get("normal_stock", []),
        "refresh_every": "4 hours in-game",
        "source":        data.get("source_used"),
    })


@app.get("/stock/mirage")
def mirage_stock():
    with _lock:
        data = dict(_cache)
    if not data:
        raise HTTPException(503, "Cache warming up.")
    return JSONResponse(content={
        "timestamp":     data.get("timestamp"),
        "mirage_stock":  data.get("mirage_stock", []),
        "refresh_every": "2 hours in-game",
        "source":        data.get("source_used"),
    })


@app.get("/fruits")
def all_fruits():
    fruits = [enrich_fruit(n) for n in FRUIT_DATA]
    return JSONResponse(content={"count": len(fruits), "fruits": fruits})


@app.get("/fruits/{name}")
def get_fruit(name: str):
    key = name.strip().title()
    if key not in FRUIT_DATA:
        raise HTTPException(404, f"Fruit '{key}' not found.")
    return JSONResponse(content=enrich_fruit(key))


@app.get("/refresh")
def force_refresh():
    _refresh()
    with _lock:
        data = dict(_cache)
    return JSONResponse(content={
        "message":      "✅ Refreshed!",
        "timestamp":    data.get("timestamp"),
        "normal_count": len(data.get("normal_stock", [])),
        "mirage_count": len(data.get("mirage_stock", [])),
        "source_used":  data.get("source_used"),
        "debug":        data.get("scraper_results"),
    })


@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}
