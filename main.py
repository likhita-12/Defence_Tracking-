# Dataset: Microsoft GeoLife GPS Trajectories 1.3 replay produced by prepare_data.py.
# WESAD and FatigueSet are not loaded. See DATASETS.md.

"""Local decision-support API. It serves the replay and does not act on it."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.app.detect import Sample, analyze
from backend.app.geo import Zone

ROOT = Path(__file__).resolve().parents[2]
REPLAY_PATH = ROOT / "data" / "processed" / "replay.json"

app = FastAPI(title="Defense personnel tracking")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DEFAULT_ZONES = [
    Zone("patrol", "circle", "Hebbal patrol", lat=13.0404, lon=77.5806, radius_m=520),
    Zone("restricted", "circle", "Restricted pocket", lat=13.0383, lon=77.5794, radius_m=160),
    Zone("safe", "circle", "Safe hold", lat=13.041, lon=77.5824, radius_m=140),
]


def load_state() -> dict:
    if not REPLAY_PATH.is_file():
        raise FileNotFoundError("data/processed/replay.json is missing. Run prepare_data.py.")
    replay = json.loads(REPLAY_PATH.read_text(encoding="utf-8"))
    series: dict[str, list[Sample]] = {}
    for person in replay["people"]:
        series[person["id"]] = [
            Sample(
                t=float(index),
                lat=sample["lat"],
                lon=sample["lon"],
                speed_kmh=sample["speed_kmh"],
                fatigue=0.0,
                stress=0.0,
            )
            for index, sample in enumerate(person["samples"])
        ]
    analysis = analyze(series, DEFAULT_ZONES)
    people = []
    for person in replay["people"]:
        samples = []
        for index, sample in enumerate(person["samples"]):
            frame = analysis.frames[index][person["id"]]
            samples.append(
                {
                    "lat": sample["lat"],
                    "lon": sample["lon"],
                    "speed_kmh": sample["speed_kmh"],
                    "risk": frame.risk,
                    "band": frame.band,
                    "zone": frame.zone,
                    "contributions": frame.contributions,
                    "nearest_m": frame.nearest_m,
                }
            )
        people.append(
            {
                "id": person["id"],
                "name": person["name"],
                "rank": person["rank"],
                "call_sign": person["call_sign"],
                "unit": person["unit"],
                "geolife_user": person["geolife_user"],
                "samples": samples,
            }
        )
    alerts = [
        {
            "person_id": alert.person_id,
            "kind": alert.kind,
            "severity": alert.severity,
            "action": alert.action,
            "t": alert.t,
        }
        for alert in analysis.alerts
    ]
    return {
        "note": replay["pairing_note"],
        "anchor": replay["anchor"],
        "sample_seconds": replay["sample_seconds"],
        "length": replay["samples"],
        "people": people,
        "zones": [zone.as_dict() for zone in DEFAULT_ZONES],
        "alerts": alerts,
        "missing": {
            "stress": "WESAD zip in data/raw/wesad is truncated and was not read.",
            "fatigue": "FatigueSet is not in data/raw/fatigueset.",
        },
    }


STATE = load_state()
playback = {"index": 0, "playing": True, "speed": 1.0}
sockets: set[WebSocket] = set()


@app.get("/api/bootstrap")
def bootstrap() -> dict:
    return {**STATE, "playback": playback}


@app.post("/api/playback")
async def set_playback(body: dict) -> dict:
    if "playing" in body:
        playback["playing"] = bool(body["playing"])
    if "speed" in body:
        playback["speed"] = float(body["speed"]) if float(body["speed"]) in (1, 2, 4) else 1.0
    if "index" in body:
        playback["index"] = max(0, min(STATE["length"] - 1, int(body["index"])))
    await broadcast()
    return playback


@app.get("/api/sources")
def sources() -> dict:
    return {
        "movement": "Microsoft GeoLife GPS Trajectories 1.3",
        "stress": STATE["missing"]["stress"],
        "fatigue": STATE["missing"]["fatigue"],
        "note": STATE["note"],
        "map": "OpenStreetMap, ODbL. Tiles from MapTiler when VITE_MAPTILER_API_KEY is set, otherwise OpenStreetMap tiles with a dark filter.",
    }


async def broadcast() -> None:
    message = json.dumps({"type": "tick", **playback})
    dead: list[WebSocket] = []
    for socket in sockets:
        try:
            await socket.send_text(message)
        except Exception:
            dead.append(socket)
    for socket in dead:
        sockets.discard(socket)


@app.websocket("/ws")
async def live(socket: WebSocket) -> None:
    await socket.accept()
    sockets.add(socket)
    await socket.send_text(json.dumps({"type": "tick", **playback}))
    try:
        while True:
            await socket.receive_text()
    except WebSocketDisconnect:
        sockets.discard(socket)


async def clock() -> None:
    while True:
        delay = 1.0 / playback["speed"]
        await asyncio.sleep(delay)
        if playback["playing"] and STATE["length"] > 1:
            playback["index"] = (playback["index"] + 1) % STATE["length"]
            await broadcast()


@app.on_event("startup")
async def startup() -> None:
    asyncio.create_task(clock())
