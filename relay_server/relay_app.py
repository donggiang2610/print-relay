# Giống bản trong PrintShareServer — chỉ đặt ở đây để deploy riêng.
from __future__ import annotations
import uuid
import time
import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, UploadFile, HTTPException, Header, Body
from fastapi.responses import FileResponse

app = FastAPI(title="Print Relay", version="2.0")
DATA_DIR = Path(tempfile.gettempdir()) / "PrintRelayData"
DATA_DIR.mkdir(parents=True, exist_ok=True)
ROOMS: dict[str, dict[str, Any]] = {}
MAX_FILE = 50 * 1024 * 1024


def _cleanup_room(code: str) -> None:
    r = ROOMS.get(code)
    if not r:
        return
    if time.time() - r.get("created", 0) > 86400:
        for j in r.get("jobs", []):
            try:
                Path(j["path"]).unlink(missing_ok=True)
            except Exception:
                pass
        ROOMS.pop(code, None)


def _new_code() -> str:
    import random
    import string
    for _ in range(20):
        c = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if c not in ROOMS:
            return c
    return uuid.uuid4().hex[:6].upper()


@app.post("/api/room")
def create_room(body: dict | None = Body(default=None)):
    code = ""
    if body and isinstance(body.get("code"), str):
        code = body["code"].strip().upper()
    if not code:
        code = _new_code()
    if code in ROOMS:
        raise HTTPException(409, "Mã phòng đã tồn tại.")
    secret = uuid.uuid4().hex
    ROOMS[code] = {"secret": secret, "jobs": [], "created": time.time()}
    return {"room_code": code, "host_secret": secret}


@app.post("/api/room/{room_code}/upload")
async def upload_job(room_code: str, file: UploadFile = File(...), x_client_name: str | None = Header(None, alias="X-Client-Name")):
    room_code = room_code.strip().upper()
    _cleanup_room(room_code)
    r = ROOMS.get(room_code)
    if not r:
        raise HTTPException(404, "Không có phòng.")
    if not file.filename:
        raise HTTPException(400, "Thiếu file")
    suffix = Path(file.filename).suffix or ".bin"
    job_id = uuid.uuid4().hex
    path = DATA_DIR / f"{job_id}{suffix}"
    try:
        content = await file.read()
        if len(content) > MAX_FILE:
            raise HTTPException(413, "File quá lớn")
        path.write_bytes(content)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))
    r["jobs"].append({
        "id": job_id, "filename": file.filename, "path": str(path),
        "created": time.time(), "client_name": (x_client_name or "")[:80],
    })
    return {"ok": True, "job_id": job_id}


@app.get("/api/host/{host_secret}/next")
def host_next(host_secret: str):
    for code, r in list(ROOMS.items()):
        if r.get("secret") != host_secret:
            continue
        for j in r["jobs"]:
            if not j.get("done"):
                return {"room_code": code, "job_id": j["id"], "filename": j["filename"], "client_name": j.get("client_name", "")}
        return {"wait": True}
    raise HTTPException(403, "Secret không hợp lệ.")


@app.get("/api/host/{host_secret}/file/{job_id}")
def host_download(host_secret: str, job_id: str):
    for r in ROOMS.values():
        if r.get("secret") != host_secret:
            continue
        for j in r["jobs"]:
            if j["id"] == job_id and not j.get("done"):
                p = Path(j["path"])
                if not p.is_file():
                    j["done"] = True
                    raise HTTPException(410, "Hết hạn.")
                return FileResponse(str(p), filename=j["filename"])
    raise HTTPException(404, "Không tìm thấy.")


@app.post("/api/host/{host_secret}/ack/{job_id}")
def host_ack(host_secret: str, job_id: str):
    for r in ROOMS.values():
        if r.get("secret") != host_secret:
            continue
        for j in r["jobs"]:
            if j["id"] == job_id:
                j["done"] = True
                try:
                    Path(j["path"]).unlink(missing_ok=True)
                except Exception:
                    pass
                return {"ok": True}
    raise HTTPException(404, "Không tìm thấy.")


@app.get("/health")
def health():
    return {"ok": True}
