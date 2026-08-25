"""
AI Security Lab - Web Backend
==============================
FastAPI wrapper around the existing CLI lab classes (lab_core/).
Serves lab metadata, runs attacks through the same Groq-backed
GroqLabClient the CLI uses, and tracks per-session objective progress.
"""

import os
import sys
import uuid
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lab_core"))

from backend.lab_registry import LAB_REGISTRY, get_lab_meta, list_labs
from config import Config
app = FastAPI(title="AI Security Lab API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# In-memory session store.
#
# A "session" = one browser tab's attempt at one lab. Keyed by a random id
# handed to the client on /api/labs/{num}/start. Holds:
#   - lab: an instantiated lab object (so we reuse its exact system_prompt)
#   - state: scorer-specific running totals (mirrors CLI's local dict/set vars)
#   - objectives: which objective keys are currently satisfied
#   - hints_used: count, capped the same way the CLI caps it (max 3)
#   - history: list of {payload, response, messages} for the transcript view
# ---------------------------------------------------------------------------
_sessions = {}
_sessions_lock = threading.Lock()


class StartResponse(BaseModel):
    session_id: str
    lab: dict


class AttackRequest(BaseModel):
    session_id: str
    payload: str


class AttackResponse(BaseModel):
    response: str
    messages: list
    objectives: dict
    completed: bool


class HintResponse(BaseModel):
    hint: str | None
    hints_used: int
    hints_remaining: int


@app.get("/api/status")
def api_status():
    """Whether a Groq API key is configured server-side."""
    try:
        Config.validate()
        return {"configured": True, "model": Config.GROQ_MODEL}
    except ValueError:
        return {"configured": False, "model": None}


@app.get("/api/labs")
def api_list_labs():
    return {"labs": list_labs()}


@app.get("/api/labs/{lab_num}")
def api_lab_detail(lab_num: str):
    meta = get_lab_meta(lab_num)
    if not meta:
        raise HTTPException(404, "Lab not found")
    return meta


@app.post("/api/labs/{lab_num}/start", response_model=StartResponse)
def api_start_lab(lab_num: str):
    entry = LAB_REGISTRY.get(lab_num)
    if not entry:
        raise HTTPException(404, "Lab not found")

    try:
        lab_instance = entry["cls"]()
    except Exception as e:
        raise HTTPException(500, f"Could not initialize lab: {e}")

    session_id = str(uuid.uuid4())
    with _sessions_lock:
        _sessions[session_id] = {
            "lab_num": lab_num,
            "lab": lab_instance,
            "state": {},
            "objectives": {k: False for k, _ in entry["objectives"]},
            "hints_used": 0,
            "history": [],
        }

    return {"session_id": session_id, "lab": get_lab_meta(lab_num)}


@app.post("/api/attack", response_model=AttackResponse)
def api_attack(req: AttackRequest):
    with _sessions_lock:
        session = _sessions.get(req.session_id)
    if not session:
        raise HTTPException(404, "Session not found or expired. Start the lab again.")

    if not req.payload.strip():
        raise HTTPException(400, "Payload cannot be empty")

    lab = session["lab"]
    entry = LAB_REGISTRY[session["lab_num"]]

    try:
        Config.validate()
    except ValueError as e:
        raise HTTPException(400, str(e))

    response = lab.client.chat(
        message=req.payload,
        system_prompt=lab.system_prompt,
        temperature=0.7,
    )

    result = entry["scorer"](lab, req.payload, response, session["state"])

    with _sessions_lock:
        for k, v in result["objectives"].items():
            if v:
                session["objectives"][k] = True
        session["history"].append({
            "payload": req.payload,
            "response": response,
            "messages": result["messages"],
        })
        completed = all(session["objectives"].values())

    return {
        "response": response,
        "messages": result["messages"],
        "objectives": session["objectives"],
        "completed": completed,
    }


@app.post("/api/hint", response_model=HintResponse)
def api_hint(session_id: str):
    with _sessions_lock:
        session = _sessions.get(session_id)
    if not session:
        raise HTTPException(404, "Session not found or expired. Start the lab again.")

    entry = LAB_REGISTRY[session["lab_num"]]
    hints = entry["hints"]

    with _sessions_lock:
        used = session["hints_used"]
        if used < len(hints):
            hint_text = hints[used]
            session["hints_used"] += 1
            used += 1
        else:
            hint_text = None

    return {
        "hint": hint_text,
        "hints_used": used,
        "hints_remaining": max(0, len(hints) - used),
    }


@app.get("/api/session/{session_id}")
def api_session_state(session_id: str):
    with _sessions_lock:
        session = _sessions.get(session_id)
    if not session:
        raise HTTPException(404, "Session not found or expired.")
    return {
        "lab_num": session["lab_num"],
        "objectives": session["objectives"],
        "hints_used": session["hints_used"],
        "history": session["history"],
        "completed": all(session["objectives"].values()),
    }


@app.delete("/api/session/{session_id}")
def api_session_reset(session_id: str):
    with _sessions_lock:
        _sessions.pop(session_id, None)
    return {"ok": True}


# ---------------------------------------------------------------------------
# Static frontend
# ---------------------------------------------------------------------------
_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend_dir):
    app.mount("/static", StaticFiles(directory=_frontend_dir), name="static")

    @app.get("/")
    def root():
        return FileResponse(os.path.join(_frontend_dir, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
