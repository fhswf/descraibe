"""app.py – FastAPI web application for the Audiodeskription pipeline."""
from __future__ import annotations

import json
import re
import logging
import os
import queue
import errno
import hashlib
import shutil
import threading
import time
import uuid
import urllib.request

from dotenv import load_dotenv
load_dotenv()
import asyncio
import uvicorn
from pathlib import Path
from typing import Any, Dict, Literal, Optional

import pandas as pd
from fastapi import FastAPI, Request, Form, UploadFile, File, HTTPException, Body
from fastapi.responses import JSONResponse, StreamingResponse, FileResponse, RedirectResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware
from authlib.integrations.starlette_client import OAuth, OAuthError
from joserfc import jwt
from joserfc.jwk import KeySet

import sys
sys.path.insert(0, str(Path(__file__).parent))

from event_bus import BusEvent, event_bus
from backend import session_manager as sm
from backend.pipeline.gpt_model_config import (
    available_models as _available_gpt_models,
    config_path as _gpt_config_path,
    default_model as _default_gpt_model,
    load_available_models as _load_available_models,
)
from backend.pipeline.persons import review_artifacts, stage_state, attribute_state, review_state
from backend.pipeline.persons.config import TRACKING_INTERVAL_SECONDS, SIMILARITY_THRESHOLD, MAX_IMAGES_PER_PERSON, validate_parameter
from db.store import DataStore

# Pipeline modules are imported lazily inside route handlers to avoid
# forcing GPU/ML dependencies to be installed just to start the server.

# ── App setup ──────────────────────────────────────────────────────────────────

app = FastAPI(title="Audiodeskription API", docs_url=None)


class ClientErrorReport(BaseModel):
    kind: Literal["uncaught_error", "unhandled_rejection", "react_error"]
    message: str = Field(min_length=1, max_length=2000)
    stack: Optional[str] = Field(default=None, max_length=8000)
    source: Optional[str] = Field(default=None, max_length=512)
    line: Optional[int] = Field(default=None, ge=0, le=1_000_000)
    column: Optional[int] = Field(default=None, ge=0, le=1_000_000)
    page: Optional[str] = Field(default=None, max_length=512)
    component_stack: Optional[str] = Field(default=None, max_length=4000)

ERR_UNKNOWN_JOB = "Unknown job"

# Uvicorn's production startup does not call main(). Configure a backend
# stderr handler when none exists, then make job logging available to workers.
if not logging.getLogger().handlers:
    logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# The production container starts this module through Uvicorn rather than
# main(), so install the per-job handler during app import as well.
sm.setup_job_logging()


@app.middleware("http")
async def log_job_request_timing(request: Request, call_next):
    path = request.url.path
    should_log = path == "/api/system_info" or path.startswith("/api/jobs/")
    if should_log:
        logger.info("Request started: %s %s", request.method, path)
    started_at = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        if should_log:
            logger.exception("Request failed: %s %s after %.3fs", request.method, path,
                             time.perf_counter() - started_at)
        raise
    if should_log:
        logger.info("Request finished: %s %s status=%s duration=%.3fs", request.method, path,
                    response.status_code, time.perf_counter() - started_at)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Limit upload size (default 2 GB – videos can be large).
_max_mb = int(os.environ.get("MAX_UPLOAD_MB", 2048))
# FastAPI uses starlette.requests.Request, which streams large files automatically.

_SUMMARY_STREAMS: list[dict[str, Any]] = []
_SSE_LOCK = threading.Lock()
_LATEST_PROGRESS_BY_JOB: Dict[str, dict] = {}
_WORKERS: Dict[str, dict[str, Any]] = {}
_WORKER_LOCK = threading.Lock()
_WORKER_MONITOR_STARTED = False
_WORKER_STALE_SECONDS = float(os.environ.get("AD_WORKER_STALE_SECONDS", 30))
_WORKER_MONITOR_INTERVAL_SECONDS = float(os.environ.get("AD_WORKER_MONITOR_INTERVAL_SECONDS", 5))

_STORAGE_ERROR_ERRNOS = {
    errno.ENOSPC,
    errno.EDQUOT,
    errno.EFBIG,
}

_OIDC_ISSUER_URL = os.environ.get("OIDC_ISSUER_URL", "").strip()
_OIDC_CLIENT_ID = os.environ.get("OIDC_CLIENT_ID", "").strip()
_OIDC_CLIENT_SECRET = os.environ.get("OIDC_CLIENT_SECRET", "").strip()
_OIDC_SCOPES = os.environ.get("OIDC_SCOPES", "openid profile email").strip() or "openid profile email"
_OIDC_REDIRECT_URI = os.environ.get("OIDC_REDIRECT_URI", "").strip()
_OIDC_ENABLED = bool(_OIDC_ISSUER_URL and _OIDC_CLIENT_ID and _OIDC_CLIENT_SECRET)
_SESSION_SECRET = os.environ.get("OIDC_SESSION_SECRET", "").strip() or os.environ.get("SESSION_SECRET", "").strip() or "change-me-please"
_SESSION_SECURE = os.environ.get("OIDC_COOKIE_SECURE", "false").lower() in {"1", "true", "yes", "on"}
_USER_CONFIG_DIR = Path(os.environ.get("AD_USER_CONFIG_DIR", "") or (os.environ.get("AD_JOBS_DIR", "/tmp/ad_jobs") + "/users"))
_OIDC_ID_TOKEN_COOKIE = os.environ.get("OIDC_ID_TOKEN_COOKIE_NAME", "oidc_id_token").strip() or "oidc_id_token"
_JWKS_CACHE: dict[str, Any] = {"expires_at": 0.0, "key_set": None}
_JWKS_CACHE_TTL_SECONDS = 3600.0
_DATABASE_URL = os.environ.get("AD_DATABASE_URL", "").strip()
_DATASTORE = DataStore(_DATABASE_URL, _USER_CONFIG_DIR, logger)

oauth = OAuth()
if _OIDC_ENABLED:
    if _SESSION_SECRET == "change-me-please":
        logger.warning("OIDC is enabled, but OIDC_SESSION_SECRET/SESSION_SECRET is not set.")
    oauth.register(
        name="oidc",
        server_metadata_url=f"{_OIDC_ISSUER_URL.rstrip('/')}/.well-known/openid-configuration",
        client_id=_OIDC_CLIENT_ID,
        client_secret=_OIDC_CLIENT_SECRET,
        client_kwargs={"scope": _OIDC_SCOPES},
    )

app.add_middleware(
    SessionMiddleware,
    secret_key=_SESSION_SECRET,
    same_site="lax",
    https_only=_SESSION_SECURE,
)


def _progress_payload(
    step: str,
    message: str,
    current: int | float | None = None,
    total: int | float | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "step": step,
        "message": message,
    }
    if current is not None:
        payload["current"] = current
    if total is not None:
        payload["total"] = total
    if details:
        payload["schema_version"] = 2
        payload.update(details)
    return payload


def _push_progress(
    job_id: str,
    step: str,
    message: str,
    current: int | float | None = None,
    total: int | float | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    _push(job_id, "progress", _progress_payload(step, message, current, total, details))
    _touch_worker_progress(job_id, message, current, total)


def _mark_step_running(job_id: str, step: str, message: str) -> None:
    sm.set_status(job_id, "running", message)
    _push_progress(job_id, step, message, 0, 100)


def _touch_worker_progress(
    job_id: str,
    message: str,
    current: int | float | None = None,
    total: int | float | None = None,
) -> None:
    now = time.monotonic()
    with _WORKER_LOCK:
        worker = _WORKERS.get(job_id)
        if not worker:
            return
        worker["last_progress_at"] = now
        worker["last_notice_at"] = now
        worker["last_message"] = message
        worker["last_current"] = current
        worker["last_total"] = total


def _ensure_worker_monitor() -> None:
    global _WORKER_MONITOR_STARTED
    with _WORKER_LOCK:
        if _WORKER_MONITOR_STARTED:
            return
        _WORKER_MONITOR_STARTED = True

    threading.Thread(target=_worker_monitor_loop, name="ad-worker-monitor", daemon=True).start()


def _start_worker(job_id: str, step: str, target) -> None:
    _ensure_worker_monitor()

    def supervised_target():
        try:
            target()
        finally:
            with _WORKER_LOCK:
                worker = _WORKERS.get(job_id)
                if worker and worker.get("thread") is threading.current_thread():
                    worker["finished_at"] = time.monotonic()

    thread = threading.Thread(target=supervised_target, name=f"ad-{step}-{job_id[:8]}", daemon=True)
    now = time.monotonic()
    with _WORKER_LOCK:
        _WORKERS[job_id] = {
            "thread": thread,
            "step": step,
            "started_at": now,
            "last_progress_at": now,
            "last_notice_at": now,
            "last_message": "queued",
            "last_current": 0,
            "last_total": 100,
            "finished_at": None,
        }
    thread.start()


def _start_person_worker(job_id: str, step: str, target, *, cancel_token=None, progress=None) -> bool:
    """Run person-stage coordinators through a bounded application pool."""
    from backend.pipeline.persons.work_pool import submit_stage

    _ensure_worker_monitor()
    now = time.monotonic()
    worker = {
        "thread": None, "future": None, "step": step,
        "cancel_token": cancel_token, "progress": progress,
        "started_at": now, "last_progress_at": now, "last_notice_at": now,
        "last_message": "queued", "last_current": 0, "last_total": 100,
        "finished_at": None,
    }

    def supervised_target():
        try:
            target()
        finally:
            with _WORKER_LOCK:
                if _WORKERS.get(job_id) is worker:
                    worker["finished_at"] = time.monotonic()

    with _WORKER_LOCK:
        _WORKERS[job_id] = worker
        future = submit_stage(supervised_target)
        if future is None:
            if _WORKERS.get(job_id) is worker:
                _WORKERS.pop(job_id, None)
            return False
        worker["future"] = future
    return True


def _worker_monitor_loop() -> None:
    while True:
        time.sleep(_WORKER_MONITOR_INTERVAL_SECONDS)
        now = time.monotonic()
        with _WORKER_LOCK:
            items = list(_WORKERS.items())

        for job_id, worker in items:
            thread = worker.get("thread")
            future = worker.get("future")
            step = worker.get("step")
            job = sm.get_job(job_id)
            status = job.get("status") if job else None

            if status != "running":
                with _WORKER_LOCK:
                    current = _WORKERS.get(job_id)
                    if current is worker:
                        _WORKERS.pop(job_id, None)
                continue

            if ((thread is not None and not thread.is_alive())
                    or (future is not None and future.done())):
                sm.set_status(job_id, "error", f"{step} worker stopped unexpectedly")
                _push(job_id, "error", {
                    "step": step,
                    "message": f"{step} worker stopped unexpectedly. Check the job log for details.",
                })
                with _WORKER_LOCK:
                    current = _WORKERS.get(job_id)
                    if current is worker:
                        _WORKERS.pop(job_id, None)
                continue

            last_progress_at = float(worker.get("last_progress_at") or now)
            last_notice_at = float(worker.get("last_notice_at") or last_progress_at)
            if now - last_progress_at < _WORKER_STALE_SECONDS or now - last_notice_at < _WORKER_STALE_SECONDS:
                continue

            current = worker.get("last_current")
            total = worker.get("last_total")
            base_message = worker.get("last_message") or "Still running"
            elapsed = int(now - last_progress_at)
            with _WORKER_LOCK:
                current_worker = _WORKERS.get(job_id)
                if current_worker is worker:
                    current_worker["last_notice_at"] = now
            _push(
                job_id,
                "progress",
                _progress_payload(
                    step,
                    f"{base_message} (still running, no new progress for {elapsed}s)",
                    current,
                    total,
                ),
            )


def _push(job_id: str, event: str, data: Any) -> None:
    if event == "progress":
        _LATEST_PROGRESS_BY_JOB[job_id] = data
        sm.update_job(job_id, progress=data)

    event_bus.publish(f"job:{job_id}", event, data)
    _push_summary_update(job_id)


def _push_summary_update(job_id: str) -> None:
    with _SSE_LOCK:
        subscribers = list(_SUMMARY_STREAMS)

    for subscriber in subscribers:
        if job_id in subscriber["job_ids"]:
            subscriber["queue"].put(job_id)


def _latest_progress_for_job(job_id: str, job: dict) -> Optional[dict]:
    if job.get("status") != "running":
        return None
    return _LATEST_PROGRESS_BY_JOB.get(job_id) or job.get("progress")


def _job_sidecar_snapshot(job_id: str) -> Optional[dict]:
    job = sm.get_job(job_id, refresh_person_review=False)
    job_dir = Path(job["job_dir"]) if job and job.get("job_dir") else Path(os.environ.get("AD_JOBS_DIR", "/tmp/ad_jobs")) / job_id
    sidecar_path = job_dir / "job.json"
    if not sidecar_path.exists():
        return None
    try:
        return json.loads(sidecar_path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _stable_json_key(data: Any) -> str:
    return json.dumps(data, sort_keys=True, default=str, ensure_ascii=False)


def _sse_message(item: BusEvent) -> str:
    payload = {"event": item.event, "data": item.data}
    return f"id: {item.seq}\ndata: {json.dumps(payload)}\n\n"


def _job_summary_payload(job_id: str) -> Optional[dict]:
    # Summaries contain only cached scalar job metadata. Refreshing the person
    # review here can parse large CSV artifacts from an async SSE loop.
    job = sm.get_job(job_id, refresh_person_review=False)
    if not job:
        return None

    return {
        "job_id": job_id,
        "status": job.get("status"),
        "video_path": job.get("video_path"),
        "original_video_filename": job.get("original_video_filename"),
        "latest_progress": _latest_progress_for_job(job_id, job),
    }


def _format_bytes(num_bytes: int | None) -> str:
    if num_bytes is None:
        return "unknown"

    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(num_bytes)
    unit_idx = 0
    while value >= 1024 and unit_idx < len(units) - 1:
        value /= 1024
        unit_idx += 1

    precision = 0 if value >= 10 or unit_idx == 0 else 1
    return f"{value:.{precision}f} {units[unit_idx]}"


def _disk_usage_for(path: Path) -> dict[str, Any]:
    probe = path
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent

    usage = shutil.disk_usage(probe)
    return {
        "path": str(probe),
        "total_bytes": usage.total,
        "used_bytes": usage.used,
        "free_bytes": usage.free,
        "free": _format_bytes(usage.free),
    }


def _upload_os_error_response(exc: OSError, job_path: Path, phase: str) -> JSONResponse:
    disk = _disk_usage_for(job_path)
    if exc.errno in _STORAGE_ERROR_ERRNOS:
        return JSONResponse(
            {
                "error": (
                    f"Upload failed while {phase}: backend storage is full or the upload exceeds the "
                    f"filesystem quota. Free space on {disk['path']}: {disk['free']}."
                ),
                "code": "backend_storage_full",
                "phase": phase,
                "errno": exc.errno,
                "free_bytes": disk["free_bytes"],
                "storage_path": disk["path"],
            },
            status_code=507,
        )

    if isinstance(exc, PermissionError):
        return JSONResponse(
            {
                "error": f"Upload failed while {phase}: backend cannot write to {job_path}.",
                "code": "backend_storage_permission_denied",
                "phase": phase,
                "errno": exc.errno,
                "storage_path": str(job_path),
            },
            status_code=500,
        )

    return JSONResponse(
        {
            "error": f"Upload failed while {phase}: {exc.strerror or str(exc)}",
            "code": "backend_storage_error",
            "phase": phase,
            "errno": exc.errno,
            "storage_path": str(job_path),
        },
        status_code=500,
    )


def _safe_video_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if 1 < len(suffix) <= 12 and suffix[1:].replace("-", "").replace("_", "").isalnum():
        return suffix
    return ".mp4"


def _original_upload_filename(filename: str) -> str:
    return str(filename).replace("\\", "/").split("/")[-1] or "video"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _oidc_ready() -> bool:
    return _OIDC_ENABLED


def _oidc_metadata() -> dict[str, Any]:
    well_known = f"{_OIDC_ISSUER_URL.rstrip('/')}/.well-known/openid-configuration"
    with urllib.request.urlopen(well_known, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Invalid OIDC metadata response")
    return payload


def _oidc_jwks() -> Any:
    now = time.time()
    cached = _JWKS_CACHE.get("key_set")
    if cached is not None and now < float(_JWKS_CACHE.get("expires_at", 0.0)):
        return cached

    metadata = _oidc_metadata()
    jwks_uri = str(metadata.get("jwks_uri", "")).strip()
    if not jwks_uri:
        raise ValueError("OIDC metadata does not contain jwks_uri")

    with urllib.request.urlopen(jwks_uri, timeout=10) as response:
        jwks_payload = json.loads(response.read().decode("utf-8"))
    key_set = KeySet.import_key_set(jwks_payload)
    _JWKS_CACHE["key_set"] = key_set
    _JWKS_CACHE["expires_at"] = now + _JWKS_CACHE_TTL_SECONDS
    return key_set


def _claims_to_user(claims: dict[str, Any]) -> Optional[dict[str, Any]]:
    subject = str(claims.get("sub", "")).strip()
    if not subject:
        return None
    return {
        "sub": subject,
        "iss": str(claims.get("iss", "")).strip(),
        "name": str(claims.get("name", "")).strip() or None,
        "email": str(claims.get("email", "")).strip() or None,
        "preferred_username": str(claims.get("preferred_username", "")).strip() or None,
        "picture": str(claims.get("picture", "")).strip() or None,
    }


def _validate_id_token(id_token: str) -> Optional[dict[str, Any]]:
    if not id_token:
        return None

    key_set = _oidc_jwks()
    claims = jwt.decode(
        id_token,
        key_set,
    ).claims
    jwt.JWTClaimsRegistry(
        leeway=60,
        iss={"essential": True, "value": _OIDC_ISSUER_URL},
        aud={"essential": True, "value": _OIDC_CLIENT_ID},
        exp={"essential": True},
        iat={"essential": True},
        sub={"essential": True},
    ).validate(claims)
    return _claims_to_user(claims)


def _current_user(request: Request) -> Optional[dict[str, Any]]:
    raw_token = request.cookies.get(_OIDC_ID_TOKEN_COOKIE, "")
    if not raw_token:
        return None
    try:
        return _validate_id_token(raw_token)
    except Exception:
        return None


def _require_current_user(request: Request) -> dict[str, Any]:
    if not _oidc_ready():
        raise HTTPException(status_code=404, detail="OIDC login is not configured")
    user = _current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def _read_user_config(user: dict[str, Any]) -> dict[str, Any]:
    payload = _DATASTORE.get_user_config(user)
    return payload if isinstance(payload, dict) else {}


def _write_user_config(user: dict[str, Any], config: dict[str, Any]) -> int:
    return _DATASTORE.put_user_config(user, config)


# ── Prompt auto-loader (GPT_PROMPTS_DIR) ──────────────────────────────────────

def _find_prompts_dir() -> str:
    """Return the configured prompt directory, if one is available."""
    prompts_dir = os.environ.get("GPT_PROMPTS_DIR", "")
    if prompts_dir:
        return prompts_dir
    for candidate in (
        Path("/app/config/prompts"),
        Path(__file__).parent.parent / "config" / "prompts",
    ):
        if candidate.exists() and candidate.is_dir():
            return str(candidate)
    return ""

def _load_prompts_from_dir(prompts_dir: str) -> tuple[str, str] | None:
    """Load and assemble prompt files from a directory.

    Reads:
      system_instruction.txt  (required)
      ad_rules.txt            (required)
      user_instruction.txt    (required)
      few_shots.txt           (optional)

    Assembles:
      SYSTEM_FINAL = system_instruction
                   + "\n\n# Audiodeskription – Regeln\n" + ad_rules
                   + "\n\n# Few-Shots / Beispiele\n"    + few_shots (if non-empty)
      USER_BASE    = user_instruction

    Returns (system_final, user_base), or None if any required file is missing/empty.
    """
    d = Path(prompts_dir)
    required = ["system_instruction.txt", "ad_rules.txt", "user_instruction.txt"]
    texts: dict[str, str] = {}
    for fname in required:
        p = d / fname
        if not p.exists():
            return None
        txt = p.read_text(encoding="utf-8").strip()
        if not txt:
            return None
        texts[fname] = txt

    system_final = (
        texts["system_instruction.txt"]
        + "\n\n# Audiodeskription – Regeln\n"
        + texts["ad_rules.txt"]
    )

    few_shots_path = d / "few_shots.txt"
    if few_shots_path.exists():
        shots = few_shots_path.read_text(encoding="utf-8").strip()
        if shots:
            system_final += "\n\n# Few-Shots / Beispiele\n" + shots

    user_base = texts["user_instruction.txt"]
    return system_final.strip(), user_base.strip()

def _load_raw_prompts_from_dir(prompts_dir: str) -> dict[str, str]:
    """Load individual prompt files without assembling them for the frontend UI."""
    d = Path(prompts_dir)
    res = {}
    for fname in ["system_instruction.txt", "ad_rules.txt", "user_instruction.txt", "few_shots.txt"]:
        p = d / fname
        if p.exists():
            txt = p.read_text(encoding="utf-8").strip()
            if txt:
                res[fname.replace(".txt", "")] = txt
    return res


# ── Health check (K8s liveness / readiness probe) ─────────────────────────────

@app.get("/api/ping")
def ping():
    return {"status": "ok"}


@app.post("/api/client-errors")
def report_client_error(report: ClientErrorReport):
    logger.error(
        "Frontend client error kind=%s page=%r message=%r source=%r line=%s column=%s stack=%r component_stack=%r",
        report.kind,
        report.page,
        report.message,
        report.source,
        report.line,
        report.column,
        report.stack,
        report.component_stack,
    )
    return {"ok": True}


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
    )


@app.get("/api/auth/status")
def auth_status(request: Request):
    user = _current_user(request)
    return {
        "enabled": _oidc_ready(),
        "authenticated": bool(user),
        "user": user if user else None,
    }


@app.get("/api/auth/login")
async def auth_login(request: Request, next: str = "/"):
    if not _oidc_ready():
        raise HTTPException(status_code=404, detail="OIDC login is not configured")

    next_path = next if next.startswith("/") else "/"
    request.session["post_login_redirect"] = next_path

    redirect_uri = _OIDC_REDIRECT_URI or str(request.url_for("auth_callback"))
    return await oauth.oidc.authorize_redirect(request, redirect_uri)


@app.get("/api/auth/callback")
async def auth_callback(request: Request):
    if not _oidc_ready():
        raise HTTPException(status_code=404, detail="OIDC login is not configured")

    try:
        token = await oauth.oidc.authorize_access_token(request)
        user = token.get("userinfo") or await oauth.oidc.parse_id_token(request, token)
    except OAuthError as exc:
        raise HTTPException(status_code=401, detail=f"OIDC login failed: {exc.error}") from exc

    id_token = str(token.get("id_token", "")).strip()
    if not user or not str(user.get("sub", "")).strip() or not id_token:
        raise HTTPException(status_code=401, detail="OIDC login failed: missing subject claim")

    redirect_to = request.session.pop("post_login_redirect", "/")
    if not isinstance(redirect_to, str) or not redirect_to.startswith("/"):
        redirect_to = "/"
    response = RedirectResponse(url=redirect_to, status_code=303)

    max_age: Optional[int] = None
    try:
        claims = jwt.decode(id_token, _oidc_jwks()).claims
        exp = int(claims.get("exp", 0))
        now = int(time.time())
        if exp > now:
            max_age = exp - now
    except Exception:
        max_age = 3600

    response.set_cookie(
        _OIDC_ID_TOKEN_COOKIE,
        id_token,
        httponly=True,
        secure=_SESSION_SECURE,
        samesite="lax",
        max_age=max_age,
        path="/",
    )
    return response


@app.post("/api/auth/logout")
def auth_logout(request: Request):
    request.session.clear()
    response = JSONResponse({"ok": True})
    response.delete_cookie(_OIDC_ID_TOKEN_COOKIE, path="/")
    return response


@app.get("/api/user/config")
def get_user_config(request: Request):
    user = _require_current_user(request)
    payload = _read_user_config(user)
    config = payload.get("config")
    if not isinstance(config, dict):
        config = {}

    return {
        "config": config,
        "updated_at": payload.get("updated_at"),
    }


@app.put("/api/user/config")
def put_user_config(request: Request, body: dict = Body(default={})):
    user = _require_current_user(request)
    incoming = body.get("config") if isinstance(body, dict) and isinstance(body.get("config"), dict) else body
    if not isinstance(incoming, dict):
        raise HTTPException(status_code=400, detail="Invalid config payload")

    encoded = json.dumps(incoming, ensure_ascii=False, default=str)
    if len(encoded.encode("utf-8")) > 1_000_000:
        raise HTTPException(status_code=413, detail="Config payload too large (max 1 MB)")

    updated_at = _write_user_config(user, incoming)
    return {"ok": True, "updated_at": updated_at}


@app.get("/api/user/presets")
def list_user_presets(request: Request):
    user = _require_current_user(request)
    presets = _DATASTORE.list_presets(user)
    return {"presets": presets}


@app.post("/api/user/presets")
def create_user_preset(request: Request, body: dict = Body(default={})):
    user = _require_current_user(request)
    incoming = body.get("preset") if isinstance(body, dict) and isinstance(body.get("preset"), dict) else body
    if not isinstance(incoming, dict):
        raise HTTPException(status_code=400, detail="Invalid preset payload")

    try:
        preset = _DATASTORE.create_preset(user, incoming)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not create preset: {exc}") from exc
    return {"preset": preset}


@app.put("/api/user/presets/{preset_id}")
def update_user_preset(request: Request, preset_id: str, body: dict = Body(default={})):
    user = _require_current_user(request)
    incoming = body.get("preset") if isinstance(body, dict) and isinstance(body.get("preset"), dict) else body
    if not isinstance(incoming, dict):
        raise HTTPException(status_code=400, detail="Invalid preset payload")

    try:
        preset = _DATASTORE.update_preset(user, preset_id, incoming)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not update preset: {exc}") from exc
    if not preset:
        raise HTTPException(status_code=404, detail="Preset not found")
    return {"preset": preset}


@app.delete("/api/user/presets/{preset_id}")
def delete_user_preset(request: Request, preset_id: str):
    user = _require_current_user(request)
    try:
        deleted = _DATASTORE.delete_preset(user, preset_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not delete preset: {exc}") from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Preset not found")
    return {"ok": True}



# ── Upload ─────────────────────────────────────────────────────────────────────

@app.get("/api/system_info")
def system_info():
    """Return backend system information, such as GPU availability, default prompts and available models."""
    gpu_available = False
    try:
        import torch
        gpu_available = torch.cuda.is_available()
    except ImportError:
        pass

    defaults = {}
    prompts_dir = _find_prompts_dir()

    if prompts_dir:
        defaults = _load_raw_prompts_from_dir(prompts_dir)

    available_models = _available_gpt_models()
    if not available_models:
        available_models = [{"env": "default", "model": _default_gpt_model()}]

    return {
        "gpu_available": gpu_available,
        "default_prompts": defaults,
        "available_models": available_models,
    }
@app.post("/api/jobs")
async def create_job():
    job_id = sm.create_job()
    return {"job_id": job_id}

@app.get("/api/jobs/{job_id}/upload_status")
def upload_status(job_id: str, filename: str = None):
    if not job_id or not filename:
        return JSONResponse({"error": "Missing job_id or filename"}, status_code=400)

    job_path = sm.job_dir(job_id)
    if not job_path:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    part_file = job_path / "upload.part"
    if part_file.exists():
        return {"uploaded_bytes": part_file.stat().st_size}
    
    return {"uploaded_bytes": 0}

@app.post("/api/jobs/{job_id}/video")
async def upload_chunk(
    job_id: str,
    filename: str = Form(...),
    chunkIndex: int = Form(0),
    totalChunks: int = Form(1),
    totalBytes: int = Form(0),
    chunk: UploadFile = File(...)
):
    from pipeline import video_utils
    
    if not job_id or not filename:
        return JSONResponse({"error": "Missing job_id or filename"}, status_code=400)
    
    if not chunk:
        return JSONResponse({"error": "No chunk data provided"}, status_code=400)

    if totalChunks < 1 or chunkIndex < 0 or chunkIndex >= totalChunks:
        return JSONResponse(
            {
                "error": f"Invalid upload chunk index {chunkIndex} for {totalChunks} total chunks.",
                "code": "invalid_upload_chunk",
            },
            status_code=400,
        )

    max_upload_bytes = _max_mb * 1024 * 1024
    if totalBytes and totalBytes > max_upload_bytes:
        return JSONResponse(
            {
                "error": (
                    f"Upload is too large: {_format_bytes(totalBytes)} exceeds the backend limit "
                    f"of {_format_bytes(max_upload_bytes)}. Increase MAX_UPLOAD_MB to allow this file."
                ),
                "code": "upload_too_large",
                "max_upload_mb": _max_mb,
                "max_upload_bytes": max_upload_bytes,
                "total_bytes": totalBytes,
            },
            status_code=413,
        )

    job_path = sm.job_dir(job_id)
    if not job_path:
         return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    original_filename = _original_upload_filename(filename)
    part_file = job_path / "upload.part"

    # Append the chunk
    try:
        with open(part_file, "ab") as f:
            # We process in chunks to avoid blowing up memory
            while True:
                data = await chunk.read(1024 * 1024)
                if not data:
                    break
                f.write(data)
    except OSError as exc:
        return _upload_os_error_response(exc, job_path, "writing upload chunk")

    # If it's the final chunk
    if chunkIndex == totalChunks - 1:
        # Rename part to a stable, processing-safe filename derived from content.
        try:
            video_sha256 = _sha256_file(part_file)
            video_path = job_path / f"video-{video_sha256}{_safe_video_extension(original_filename)}"
            part_file.rename(video_path)
        except OSError as exc:
            return _upload_os_error_response(exc, job_path, "finalizing uploaded file")
        
        try:
            stats = video_utils.get_video_stats(str(video_path))
        except Exception as exc:
            return JSONResponse(
                {
                    "error": f"Upload completed, but the backend could not read video metadata: {exc}",
                    "code": "video_metadata_failed",
                    "video_path": str(video_path),
                },
                status_code=422,
            )

        try:
            if isinstance(stats, dict):
                stats["filename"] = original_filename
                stats["stored_filename"] = video_path.name
            sm.update_job(
                job_id,
                video_path=str(video_path),
                original_video_filename=original_filename,
                video_sha256=video_sha256,
                video_stats=stats,
            )
        except OSError as exc:
            return _upload_os_error_response(exc, job_path, "persisting job metadata")
        return {"job_id": job_id, "stats": stats, "complete": True}

    return {"success": True, "complete": False}


# ── VAD Pauses ─────────────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/vad")
def run_vad(job_id: str, body: dict = Body(default={})):
    from pipeline import vad_pauses
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    if not job.get("video_path"):
        return JSONResponse({"error": "No video uploaded"}, status_code=400)

    params = {
        "threshold": float(body.get("threshold", 0.5)),
        "min_speech_duration_ms": int(body.get("min_speech_duration_ms", 1500)),
        "min_silence_duration_ms": int(body.get("min_silence_duration_ms", 400)),
        "speech_pad_ms": int(body.get("speech_pad_ms", 50)),
        "min_pause_duration_s": float(body.get("min_pause_duration_s", 0.3)),
    }

    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "vad", "VAD detection started")

            def cb(msg, cur=None, total=None):
                _push_progress(job_id, "vad", msg, cur, total)

            audio_path = str(Path(sm.job_dir(job_id)) / "audio.wav")
            pauses_df, speech_df, srt_str = vad_pauses.extract_pauses(
                job["video_path"], audio_path=audio_path, progress_cb=cb, **params
            )
            sm.update_job(job_id,
                          audio_path=audio_path,
                          pauses_df=pauses_df,
                          speech_df=speech_df,
                          pauses_srt=srt_str,
                          slots_df=None,
                          quality_report=None,
                          scene_images=None,
                          slot_map_df=None,
                          gpt_records_broadcast=None,
                          gpt_records_directors=None,
                          final_mp4_path=None)
            sm.set_status(job_id, "idle")
            _push(job_id, "vad_done", {
                "pauses_count": len(pauses_df),
                "pauses": pauses_df.to_dict(orient="records"),
            })
        except Exception as exc:
            logger.exception("VAD worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "vad", "message": str(exc)})

    _mark_step_running(job_id, "vad", "VAD queued…")
    _start_worker(job_id, "vad", run)
    return {"status": "started"}


# ── Transcription ──────────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/transcribe")
def run_transcribe(job_id: str, body: dict = Body(default={})):
    from pipeline import transcription as trans_mod, vad_pauses
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    vad_speech_df = job.get("speech_df")
    speech_intervals = None
    if (
        isinstance(vad_speech_df, pd.DataFrame)
        and {"start_s", "end_s"}.issubset(vad_speech_df.columns)
    ):
        speech_intervals = [
            (float(start), float(end))
            for start, end in vad_speech_df[["start_s", "end_s"]].itertuples(index=False, name=None)
        ]

    params = {
        "model_size": body.get("model_size", "turbo"),
        "language": body.get("language", "de"),
        # Accept the old key from cached clients while exposing the new
        # Silero-only control in the current UI.
        "use_silero_gate": bool(body.get("use_silero_gate", body.get("use_fw_vad", True))),
        "word_timestamps": bool(body.get("word_timestamps", True)),
        "silero_threshold": float(body.get("silero_threshold", 0.70)),
        "silero_min_speech_s": float(body.get("silero_min_speech_s", 0.45)),
        "silero_min_silence_s": float(body.get("silero_min_silence_s", 0.55)),
        "clamp_to_vad": bool(body.get("clamp_to_vad", True)),
    }

    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "transcribe", "Extracting audio…")

            video_path = job["video_path"]
            cached_audio_path = job.get("audio_path")
            audio_path = cached_audio_path if cached_audio_path and Path(cached_audio_path).exists() else str(Path(sm.job_dir(job_id)) / "audio.wav")

            video_stats = job.get("video_stats", {})
            total_duration = video_stats.get("duration_s", 0)

            def cb_extract(msg, cur=None, total=None):
                _push_progress(job_id, "transcribe", msg, cur, total)

            vad_pauses.extract_audio(
                video_path,
                audio_path,
                sample_rate_hz=16000,
                total_duration_s=total_duration,
                progress_cb=cb_extract,
            )
            sm.update_job(job_id, audio_path=audio_path)

            _push_progress(job_id, "transcribe", "Running Whisper…", 0, 100)

            def cb(msg, cur=None, total=None):
                _push_progress(job_id, "transcribe", msg, cur, total)

            seg_df, srt_str, meta = trans_mod.transcribe(
                audio_path, progress_cb=cb, 
                total_duration_s=total_duration,
                speech_intervals=speech_intervals,
                **params
            )
            sm.update_job(job_id,
                          segments_df=seg_df,
                          transcript_srt=srt_str,
                          transcript_meta=meta,
                          slots_df=None,
                          quality_report=None,
                          scene_images=None,
                          slot_map_df=None,
                          gpt_records_broadcast=None,
                          gpt_records_directors=None,
                          final_mp4_path=None)
            sm.set_status(job_id, "idle")
            _push(job_id, "transcribe_done", {
                "segment_count": len(seg_df),
                "metadata": meta,
                "segments": seg_df.to_dict(orient="records"),
            })
        except Exception as exc:
            logger.exception("Transcription worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "transcribe", "message": str(exc)})

    _mark_step_running(job_id, "transcribe", "Transcription queued…")
    _start_worker(job_id, "transcribe", run)
    return {"status": "started"}


# ── Upload existing SRT ────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/srt")
async def upload_srt(job_id: str, srt: UploadFile = File(...)):
    from pipeline import transcription as trans_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    if not srt:
        return JSONResponse({"error": "No SRT file"}, status_code=400)

    srt_path = sm.job_dir(job_id) / "uploaded_transcript.srt"
    
    with open(srt_path, "wb") as f:
        data = await srt.read()
        f.write(data)

    try:
        seg_df = trans_mod.load_srt_as_df(str(srt_path))
        sm.update_job(job_id, segments_df=seg_df,
                      transcript_srt=srt_path.read_text(encoding="utf-8"),
                      transcript_meta={"source": "uploaded"})
        return {"segment_count": len(seg_df),
                "segments": seg_df.to_dict(orient="records")}
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


# ── AD Slots ───────────────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/slots")
def run_slots(job_id: str, body: dict = Body(default={})):
    from pipeline import ad_slots as slots_mod
    job = sm.get_job(job_id)
    if not job or job.get("pauses_df") is None:
        return JSONResponse({"error": "Pauses not available. Run VAD first."}, status_code=400)

    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "slots", "Converting pauses to slots…")

            pauses_df: pd.DataFrame = job["pauses_df"]
            speech_df = job.get("segments_df")  # whisper transcript
            if speech_df is None:
                speech_df = pd.DataFrame(columns=["start_s","end_s"])

            slots_df = slots_mod.pauses_to_slots(
                pauses_df,
                min_slot_s=float(body.get("min_slot_s", 1.0)),
                pad_in_s=float(body.get("pad_in_s", 0.0)),
                pad_out_s=float(body.get("pad_out_s", 0.0)),
                speech_df=speech_df if body.get("filter_whisper", False) else None,
                whisper_overlap_eps_s=float(body.get("whisper_overlap_eps_s",
                                                      body.get("whisper_overlap_threshold", 0.05))),
            )

            _push_progress(job_id, "slots", "Evaluating quality…", 75, 100)
            qr = slots_mod.quality_report(
                pauses_df,
                speech_df,
                slots_df,
            )

            sm.update_job(job_id, 
                          slots_df=slots_df, 
                          quality_report=qr,
                          scene_images=None,
                          slot_map_df=None,
                          gpt_records_broadcast=None,
                          gpt_records_directors=None,
                          final_mp4_path=None)
            sm.set_status(job_id, "idle")
            _push_progress(job_id, "slots", "Slot generation complete.", 100, 100)
            _push(job_id, "slots_done", {
                "slot_count": len(slots_df),
                "slots": slots_df.to_dict(orient="records"),
                "quality": qr,
            })
        except Exception as exc:
            logger.exception("Slot generation worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "slots", "message": str(exc)})

    _mark_step_running(job_id, "slots", "Slot generation queued…")
    _start_worker(job_id, "slots", run)
    return {"status": "started"}


# ── Image Extraction ───────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/images")
def run_images(job_id: str, body: dict = Body(default={})):
    from pipeline import image_extraction as img_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    if job.get("slots_df") is None:
        return JSONResponse({"error": "Slots not available. Run slot generation first."}, status_code=400)

    try:
        sm.begin_image_stage(job_id)
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)

    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "images", "Starting scene detection…")

            job_path = sm.job_dir(job_id)
            frames_dir = str(job_path / "frames")
            gap_dir = str(job_path / "gapfill")

            extractor = img_mod.MidframeExtractor(
                output_dir=frames_dir,
                threshold=float(body.get("threshold", 24.0)),
                min_scene_length=int(body.get("min_scene_length", 20)),
                blur_threshold=float(body.get("blur_threshold", 80.0)),
                short_scene_s=float(body.get("short_scene_s", 3.0)),
            )

            def cb_scene(msg: str, current: int | None = None, total: int | None = None):
                message = str(msg or "")
                lower_message = message.lower()
                is_detection = (
                    lower_message.startswith("detecting scenes")
                    or lower_message.startswith("scene detection")
                )
                if is_detection:
                    base = 5
                    span = 30
                else:
                    base = 35
                    span = 35

                if total:
                    percent = base + round((max(0, min(current or 0, total)) / total) * span)
                else:
                    percent = base
                _push_progress(job_id, "images", msg, percent, 100)

            scene_images, scene_timestamps = extractor.process_video(
                job["video_path"],
                window_start_s=float(body.get("window_start_s", 0.0)),
                window_end_s=float(body.get("window_end_s", 0)) or None,
                progress_cb=cb_scene,
            )

            _push_progress(job_id, "images", "Gapfill for AD slots…", 70, 100)
            slots_df: pd.DataFrame = job["slots_df"]

            def cb_gapfill(msg: str, current: int | None = None, total: int | None = None):
                if total:
                    percent = 70 + round((max(0, min(current or 0, total)) / total) * 30)
                else:
                    percent = 70
                _push_progress(job_id, "images", msg, percent, 100)

            all_images, slot_map_df = img_mod.gapfill_images_for_ad_slots(
                video_path=job["video_path"],
                ad_slots_df=slots_df,
                existing_images=scene_images,
                output_dir=gap_dir,
                blur_threshold=float(body.get("blur_threshold", 80.0)),
                progress_cb=cb_gapfill,
            )

            sm.update_job(job_id,
                          scene_images=all_images,
                          scene_cut_frames=extractor.scene_cut_frames,
                          slot_map_df=slot_map_df,
                          gpt_records_broadcast=None,
                          gpt_records_directors=None,
                          final_mp4_path=None)
            sm.set_status(job_id, "idle")
            _push_progress(job_id, "images", "Image extraction complete.", 100, 100)
            _push(job_id, "images_done", {
                "scene_count": len(scene_images),
                "total_images": len(all_images),
                "slots_mapped": len(slot_map_df),
                "slot_map": slot_map_df.to_dict(orient="records"),
            })
        except Exception as exc:
            logger.exception("Image extraction worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "images", "message": str(exc)})

    _mark_step_running(job_id, "images", "Image extraction queued…")
    _start_worker(job_id, "images", run)
    return {"status": "started"}


# Attribute extraction is independent of the existing AD input and prompts.
@app.post("/api/jobs/{job_id}/person-analysis/attributes")
def run_attribute_stage(job_id: str, body: dict = Body(default={})):
    try:
        max_images = validate_parameter("max_images", body.get("max_images", MAX_IMAGES_PER_PERSON))
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    try:
        attribute_state.source(job['job_dir'])
        sm.begin_person_stage(job_id, 'attributes')
    except review_artifacts.ReviewError as exc:
        return JSONResponse({'error': str(exc)}, status_code=exc.status)

    from backend.pipeline.persons.work_pool import CancellationToken, WorkCancelled
    cancel_token = CancellationToken()
    progress = _PersonStageProgress(job_id, 'attributes')

    def run():
        sm.job_id_var.set(job_id)
        try:
            from backend.pipeline.persons.attribute_stage import run_attributes
            result = run_attributes(job['video_path'], job['job_dir'],
                progress, max_images=max_images, cancel_token=cancel_token)
            sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
            sm.set_status(job_id, 'idle')
            _push(job_id, 'attributes_done', {'stage_version': result['version']})
        except WorkCancelled:
            _finish_person_cancellation(job_id, 'attributes', progress)
        except Exception as exc:
            logger.exception("Attribute analysis worker failed for job %s", job_id)
            sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
            sm.set_status(job_id, 'error', str(exc))
            _push(job_id, 'error', {'step': 'attributes', 'message': str(exc)})
    _mark_step_running(job_id, 'attributes', 'Attribute starten …')
    if not _start_person_worker(job_id, 'attributes', run, cancel_token=cancel_token, progress=progress):
        sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
        sm.set_status(job_id, 'idle', 'Personenanalyse-Warteschlange ist ausgelastet.')
        return JSONResponse({'error': 'Personenanalyse-Warteschlange ist ausgelastet.'}, status_code=429)
    return {'status': 'started'}


@app.get("/api/jobs/{job_id}/person-analysis/attributes")
def get_attributes(job_id: str):
    job = sm.get_job(job_id)
    if not job:
        raise HTTPException(404, ERR_UNKNOWN_JOB)
    try:
        return attribute_state.snapshot(job['job_dir'])
    except review_artifacts.ReviewError as exc:
        return JSONResponse({'error': str(exc)}, status_code=exc.status)


@app.patch("/api/jobs/{job_id}/person-analysis/attribute-review")
def save_attribute_review(job_id: str, body: dict = Body(...)):
    if not sm.get_job(job_id):
        return JSONResponse({'error': ERR_UNKNOWN_JOB}, status_code=404)
    try:
        result = sm.mutate_attribute_review(job_id, body)
        _push(job_id, 'attributes_updated', {'version': result['version']})
        return result
    except review_artifacts.ReviewError as exc:
        return JSONResponse({'error': str(exc)}, status_code=exc.status)


@app.get("/api/jobs/{job_id}/person-analysis/attributes/{version}/images/{crop_id}")
def get_attribute_image(job_id: str, version: str, crop_id: int):
    job = sm.get_job(job_id)
    if not job:
        raise HTTPException(404, ERR_UNKNOWN_JOB)
    try:
        return FileResponse(attribute_state.image_file(job['job_dir'], version, crop_id), media_type='image/jpeg')
    except review_artifacts.ReviewError as exc:
        raise HTTPException(exc.status, str(exc)) from exc


# ── Person Analysis ─────────────────────────────────────────────────────────────

class _PersonStageProgress:
    """Throttle and persist aggregate person-task progress for SSE clients."""

    def __init__(self, job_id: str, phase: str):
        self.job_id = job_id
        self.phase = phase
        self.run_id = str(uuid.uuid4())
        self._lock = threading.Lock()
        self._last_emit = 0.0
        self._last_phase = None
        self._status = "running"
        self._last_progress = None

    def __call__(self, message, current=None, total=None):
        _push_progress(self.job_id, self.phase, message, current, total)

    def with_details(self, message, current=None, total=None, details=None):
        details = dict(details or {})
        details.setdefault("run_id", self.run_id)
        phase = details.get("phase")
        workers = details.get("workers") or {}
        now = time.monotonic()
        with self._lock:
            details["status"] = self._status
            self._last_progress = (message, current, total, dict(details))
            force = (
                self._status != "running"
                or
                phase != self._last_phase
                or bool(workers.get("failed"))
                or (total is not None and current is not None and current >= total)
            )
            if not force and now - self._last_emit < 0.25:
                return
            self._last_emit = now
            self._last_phase = phase
            _push_progress(self.job_id, self.phase, message, current, total, details)

    def request_cancellation(self):
        with self._lock:
            if self._status == "cancelled":
                return
            self._status = "cancelling"
            message, current, total, details = self._last_progress or (
                "Abbrechen wird ausgeführt …", 0, 1, {"phase": "cancelling"},
            )
            details = dict(details)
            details["run_id"] = self.run_id
            details["status"] = "cancelling"
            self._last_progress = ("Abbrechen wird ausgeführt …", current, total, details)
            self._last_emit = time.monotonic()
            _push_progress(
                self.job_id, self.phase, "Abbrechen wird ausgeführt …", current, total, details,
            )

    def finish_cancellation(self):
        with self._lock:
            self._status = "cancelled"
            message, current, total, details = self._last_progress or (
                "Personenschritt abgebrochen.", 0, 1, {"phase": "cancelled"},
            )
            details = dict(details)
            details.update({"run_id": self.run_id, "status": "cancelled", "phase": "cancelled"})
            self._last_progress = ("Personenschritt abgebrochen.", current, total, details)
            self._last_emit = time.monotonic()
            _push_progress(
                self.job_id, self.phase, "Personenschritt abgebrochen.", current, total, details,
            )


def _finish_person_cancellation(job_id: str, step: str, progress: _PersonStageProgress | None) -> None:
    message = "Personenschritt abgebrochen. Vorherige Ergebnisse bleiben erhalten."
    sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
    sm.set_status(job_id, "idle", message)
    if progress is not None:
        progress.finish_cancellation()
    _push(job_id, "cancelled", {"step": step, "message": message})


@app.post("/api/jobs/{job_id}/person-analysis/cancel")
def cancel_person_stage(job_id: str):
    from backend.pipeline.persons.work_pool import CancellationToken

    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    if job.get("status") != "running":
        return JSONResponse({"error": "Kein Personenschritt läuft gerade."}, status_code=409)

    with _WORKER_LOCK:
        worker = _WORKERS.get(job_id)
        if not worker or worker.get("step") not in {"tracking", "identities", "attributes"}:
            return JSONResponse({"error": "Kein abbrechbarer Personenschritt gefunden."}, status_code=409)
        cancel_token = worker.get("cancel_token")
        if not isinstance(cancel_token, CancellationToken):
            return JSONResponse({"error": "Dieser Prozessschritt kann nicht abgebrochen werden."}, status_code=409)
        if not cancel_token.request_cancel():
            return JSONResponse({"error": "Der Prozessschritt veröffentlicht bereits seine Ergebnisse."}, status_code=409)

        step = worker["step"]
        progress = worker.get("progress")
        future = worker.get("future")
        cancelled_before_start = future is not None and future.cancel()
        if cancelled_before_start and _WORKERS.get(job_id) is worker:
            _WORKERS.pop(job_id, None)

    if cancelled_before_start:
        _finish_person_cancellation(job_id, step, progress)
        return {"status": "cancelled"}

    if progress is not None:
        progress.request_cancellation()
    return JSONResponse({"status": "cancelling"}, status_code=202)


def _start_person_stage(job_id: str, phase: str, body: dict | None = None):
    started_at = time.perf_counter()
    logger.info("Received %s start request for job %s", phase, job_id)
    body = body or {}
    parameter = "tracking_interval_seconds" if phase == "tracking" else "similarity_threshold"
    default = TRACKING_INTERVAL_SECONDS if phase == "tracking" else SIMILARITY_THRESHOLD
    try:
        value = validate_parameter(parameter, body.get(parameter, default))
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)
    job = sm.get_job(job_id, refresh_person_review=False)
    logger.info("Loaded job state for %s start request in %.3fs", phase, time.perf_counter() - started_at)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    if not job.get("video_path"):
        return JSONResponse({"error": "Video not available."}, status_code=400)
    try:
        if phase == "identities" and not stage_state.status(job["job_dir"])["tracking_ready"]:
            raise review_artifacts.ReviewError("Bitte zuerst Tracking ausführen.", 409)
        sm.begin_person_stage(job_id, phase)
        logger.info("Reserved job for %s in %.3fs", phase, time.perf_counter() - started_at)
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)

    from backend.pipeline.persons.work_pool import CancellationToken, WorkCancelled
    cancel_token = CancellationToken()
    progress = _PersonStageProgress(job_id, phase)

    def run():
        sm.job_id_var.set(job_id)
        try:
            from backend.pipeline.persons.tracking_stage import run_tracking
            from backend.pipeline.persons.identity_stage import run_identities
            (run_tracking if phase == "tracking" else run_identities)(
                job["video_path"], job["job_dir"], progress,
                **{parameter: value}, cancel_token=cancel_token,
            )
            sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
            sm.set_status(job_id, "idle")
            _push(job_id, f"{phase}_done", {"stage_version": stage_state.status(job["job_dir"])["tracking_revision" if phase == "tracking" else "identity_revision"]})
        except WorkCancelled:
            _finish_person_cancellation(job_id, phase, progress)
        except Exception as exc:
            logger.exception("%s worker failed for job %s", phase, job_id)
            sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": phase, "message": str(exc)})
    _mark_step_running(job_id, phase, "Personenschritt gestartet …")
    if not _start_person_worker(job_id, phase, run, cancel_token=cancel_token, progress=progress):
        sm.update_job(job_id, persons_analysis_running=False, persons_phase=None)
        sm.set_status(job_id, "idle", "Personenanalyse-Warteschlange ist ausgelastet.")
        logger.warning("Could not queue %s for job %s; person-stage queue is full", phase, job_id)
        return JSONResponse({"error": "Personenanalyse-Warteschlange ist ausgelastet."}, status_code=429)
    logger.info("Queued %s for job %s; request setup took %.3fs", phase, job_id, time.perf_counter() - started_at)
    return {"status": "started"}


@app.post("/api/jobs/{job_id}/person-analysis/tracking")
def run_tracking_stage(job_id: str, body: dict = Body(default={})):
    return _start_person_stage(job_id, "tracking", body)


@app.post("/api/jobs/{job_id}/person-analysis/identities")
def run_identity_stage(job_id: str, body: dict = Body(default={})):
    return _start_person_stage(job_id, "identities", body)


@app.get("/api/jobs/{job_id}/person-analysis/tracking")
def get_face_review(job_id: str):
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    try:
        return stage_state.face_snapshot(job["job_dir"])
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.patch("/api/jobs/{job_id}/person-analysis/face-review")
def save_face_review(job_id: str, body: dict = Body(...)):
    if not sm.get_job(job_id):
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    try:
        result = sm.mutate_face_review(job_id, body)
        _push(job_id, "persons_updated", {"face_review_version": result["version"]})
        return result
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.get("/api/jobs/{job_id}/persons")
def get_persons(job_id: str, include_similarities: bool = False):
    """Return a compact person list; track details are loaded when a dialog opens."""
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    if job.get("persons_analysis_running"):
        return JSONResponse({"error": "Personenanalyse läuft noch."}, status_code=409)
    if job.get("person_review_error"):
        return JSONResponse({"error": job["person_review_error"]}, status_code=409)
    if job.get("person_review"):
        # get_job() refreshes this projection when the artifact signature changes.
        # Reuse it for normal list loads instead of parsing the tracking and crop
        # artifacts a second time. Similarities remain an explicit, on-demand cost.
        result = job["person_review"]
        if include_similarities:
            try:
                result = review_state.current(job["job_dir"], include_similarities=True)
            except review_artifacts.ReviewError as exc:
                return JSONResponse({"error": str(exc)}, status_code=exc.status)
        if result["version"] != job["person_review"].get("version"):
            return JSONResponse({"error": "Der Personenstand wurde geändert. Bitte neu laden."}, status_code=409)
        person_fields = (
            "person_id", "name", "function", "appearances_count", "first_seen_ts",
            "last_seen_ts", "representative_crop_id", "profile_crop_id",
        )
        summary = {
            "persons": [{key: person[key] for key in person_fields if key in person} for person in result["persons"]],
            # The page only needs counts. Full tracks are fetched from the dedicated
            # per-person/unassigned endpoints when the user opens track management.
            "tracks_count": len(result["tracks"]),
            "unassigned_tracks_count": len(result["unassigned_tracks"]),
            **{key: value for key, value in result.items() if key in (
                "version", "analysis_id", "review_available", "excluded_face_observations", "identities_stale",
            )},
        }
        if include_similarities:
            summary["person_similarities"] = result["person_similarities"]
        response = _review_response(job_id, summary)
        # The browser surfaces a warning when sync fails, but does not consume
        # the internal sync status value.
        response.pop("database_sync", None)
        return response

    return {"persons": []}


_REVIEW_DB_LOCK = threading.Lock()


def _review_response(job_id: str, result: dict) -> dict:
    """Optional PostgreSQL projection; the durable JSON remains authoritative."""
    response = dict(result)
    if _DATASTORE.enabled:
        # Requests can finish out of order. Always mirror the latest projection
        # inside this lock so an older request cannot overwrite a newer save.
        with _REVIEW_DB_LOCK:
            latest = (sm.get_job(job_id) or {}).get("person_review")
            synced = bool(latest) and _DATASTORE.store_persons(job_id, latest["persons"])
        response["database_sync"] = "synced" if synced else "pending"
        if not synced:
            response["warning"] = "Personenstand ist lokal gespeichert; die Datenbank-Synchronisierung steht noch aus."
    return response


def _review_change(job_id: str, operation: str, body: dict):
    try:
        result = sm.mutate_person_review(job_id, body.get("version"), operation, body)
        response = _review_response(job_id, result)
        _push(job_id, "persons_updated", {"persons_count": len(result["persons"]), "version": result["version"]})
        return response
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.post("/api/jobs/{job_id}/track-assignments")
def assign_tracks(job_id: str, body: dict = Body(...)):
    if not sm.get_job(job_id):
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    return _review_change(job_id, "assign", body)


def _review_job(job_id: str) -> dict:
    job = sm.get_job(job_id)
    if not job:
        raise HTTPException(404, ERR_UNKNOWN_JOB)
    if job.get("persons_analysis_running"):
        raise HTTPException(409, "Personenanalyse läuft noch.")
    if job.get("person_review_error") or not job.get("person_review"):
        raise HTTPException(409, job.get("person_review_error") or "Track-Daten sind noch nicht verfügbar.")
    return job


@app.get("/api/jobs/{job_id}/persons/{person_id}/tracks")
def get_person_tracks(job_id: str, person_id: int):
    result = _review_job(job_id)["person_review"]
    if not any(p["person_id"] == person_id for p in result["persons"]):
        raise HTTPException(404, "Person nicht gefunden.")
    return {
        "tracks": [_person_review_track(t) for t in result["tracks"] if t["person_id"] == person_id],
        "version": result["version"],
    }


@app.get("/api/jobs/{job_id}/tracks/unassigned")
def get_unassigned_tracks(job_id: str):
    result = _review_job(job_id)["person_review"]
    return {"tracks": [_person_review_track(t) for t in result["unassigned_tracks"]], "version": result["version"]}


def _person_review_track(track: dict) -> dict:
    """Fields used by person track dialogs; frame bounds are internal to tracking."""
    fields = (
        "track_id", "source_track_id", "scene_id", "is_split", "excluded", "person_id",
        "start_s", "end_s", "review_observation_count", "review_mode",
    )
    return {key: track[key] for key in fields if key in track}


@app.get("/api/jobs/{job_id}/tracks/{track_id}/crops")
def get_track_crops(job_id: str, track_id: int, limit: int = 8):
    """Representative cluster previews for the current track."""
    job = _review_job(job_id)
    try:
        data = review_artifacts.load_for_preview(job["job_dir"])
        snapshot = job["person_review"]
        return {"crops": data.review_crops(track_id, limit=max(1, min(limit, 24))), "analysis_id": data.analysis_id, "version": snapshot["version"]}
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.get("/api/jobs/{job_id}/person-crops/{crop_id}")
def get_person_crop(job_id: str, crop_id: int, analysis_id: str | None = None):
    job = _review_job(job_id)
    try:
        data = review_artifacts.load_for_preview(job["job_dir"])
        if analysis_id is not None and analysis_id != data.analysis_id:
            raise review_artifacts.ReviewError("Der Personencrop gehört zu einem anderen Trackingstand.", 409)
        return FileResponse(data.crop_file(crop_id), media_type="image/jpeg", headers={"Cache-Control": "no-cache"})
    except review_artifacts.ReviewError as exc:
        return JSONResponse({"error": str(exc)}, status_code=exc.status)


@app.post("/api/jobs/{job_id}/persons/merge")
def merge_persons(job_id: str, body: dict = Body(...)):
    """Merge source_person_id into target_person_id."""
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    return _review_change(job_id, "merge", body)


@app.post("/api/jobs/{job_id}/persons/{person_id}")
def update_person(job_id: str, person_id: int, body: dict = Body(...)):
    """Update a person's name and function."""
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    return _review_change(job_id, "metadata", {**body, "person_id": person_id})


@app.delete("/api/jobs/{job_id}/persons/{person_id}")
def delete_person(job_id: str, person_id: int, body: dict = Body(default={})):
    """Delete a person from the job."""
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    return _review_change(job_id, "delete", {**body, "source_person_id": person_id})


# ── GPT Description ────────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/gpt")
def run_gpt(job_id: str, body: dict = Body(default={})):
    from pipeline import gpt_description as gpt_mod, export as export_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
    if job.get("slots_df") is None:
        return JSONResponse({"error": "Slots not available"}, status_code=400)

    api_key = str(body.get("api_key") or os.environ.get("OPENAI_API_KEY", "")).strip()
    if not api_key:
        return JSONResponse({"error": "OpenAI API key required"}, status_code=400)

    system_prompt = body.get("system_prompt", "")
    user_prompt = body.get("user_prompt", "")
    prompts_dir = _find_prompts_dir()

    if not system_prompt or not user_prompt:
        if prompts_dir:
            loaded = _load_prompts_from_dir(prompts_dir)
            if loaded:
                if not system_prompt:
                    system_prompt = loaded[0]
                if not user_prompt:
                    user_prompt = loaded[1]

    cut = body.get("cut", "broadcast")
    raw_person_guidance_enabled = body.get("person_guidance_enabled", True)
    if isinstance(raw_person_guidance_enabled, bool):
        person_guidance_enabled = raw_person_guidance_enabled
    elif raw_person_guidance_enabled is None:
        person_guidance_enabled = True
    else:
        person_guidance_enabled = str(raw_person_guidance_enabled).strip().lower() not in {"", "0", "false", "no", "off"}
    person_guidance_prompt = (
        gpt_mod.load_person_guidance_prompt(prompts_dir)
        if person_guidance_enabled else ""
    )
    model_name = str(body.get("model") or "").strip() or _default_gpt_model()
    
    # O1/O3/GPT-5/GPT-6 models require temperature = 1.0 exactly
    raw_temp = float(body.get("temperature", 0.2))
    is_reasoning = model_name.startswith(("o1", "o3", "gpt-5", "gpt-6"))
    temperature = 1.0 if is_reasoning else raw_temp

    gpt_params = {
        "api_key": api_key,
        "model": model_name,
        "temperature": temperature,
        "max_tokens": int(body.get("max_tokens", 1024)),
        "detail": body.get("detail", "low"),
        "cut": cut,
        "syllables_per_second": float(body.get("syllables_per_second", 6.0)),
        "syl_safety_factor": float(body.get("syl_safety_factor", 0.85)),
        "max_rewrite_attempts": int(body.get("max_rewrite_attempts", 2)),
        "max_consecutive_gpt_errors": int(body.get(
            "max_consecutive_gpt_errors",
            os.environ.get("GPT_MAX_CONSECUTIVE_ERRORS", 3),
        )),
        "min_slot_s": float(body.get("min_slot_s", 0.5)),
        "transcript_window_before_s": float(body.get("transcript_window_before_s", 20.0)),
        "transcript_window_after_s": float(body.get("transcript_window_after_s", 5.0)),
        "transcript_context_max_chars": int(body.get("transcript_context_max_chars", 2000)),
        "previous_context_max_chars": int(body.get("previous_context_max_chars", 3000)),
        "person_guidance_enabled": person_guidance_enabled,
    }
    gpt_run_config = {k: v for k, v in gpt_params.items() if k != "api_key"}

    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "gpt", "Generating descriptions…")
            logger.info("Starting GPT description generation with config: %s", gpt_run_config)

            slots_df: pd.DataFrame = job["slots_df"]
            slot_map_df = job.get("slot_map_df")
            if slot_map_df is None:
                slot_map_df = pd.DataFrame()

            def cb(msg, cur, total):
                _push_progress(job_id, "gpt", msg, cur, total)

            records = gpt_mod.describe_slots(
                slots_df, slot_map_df,
                system_prompt, user_prompt,
                transcript_df=job.get("segments_df"),
                persons_df=job.get("persons_df"),
                person_guidance_prompt=person_guidance_prompt,
                progress_cb=cb,
                **gpt_params,
            )

            # Write output files
            run_folder = sm.job_dir(job_id) / "output"
            paths = export_mod.write_outputs(run_folder, records, cut)

            key = f"gpt_records_{cut}"
            job_config = job.get("config") or {}
            sm.update_job(job_id, **{key: records},
                          config={**job_config, "gpt": gpt_run_config},
                          output_paths={**job.get("output_paths", {}), **paths},
                          final_mp4_path=None)
            sm.set_status(job_id, "idle")
            _push_progress(job_id, "gpt", "Description generation complete.", 100, 100)
            _push(job_id, "gpt_done", {
                "total": len(records),
                "ok_count": sum(1 for r in records if r.get("ok") and not r.get("skipped")),
                "skip_count": sum(1 for r in records if r.get("skipped")),
                "error_count": sum(1 for r in records if not r.get("ok")),
                "model": model_name,
                "gpt_config": gpt_run_config,
                "output_files": list(paths.keys()),
                "records": records,
            })
        except Exception as exc:
            logger.exception("GPT generation worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "gpt", "message": str(exc)})

    _mark_step_running(job_id, "gpt", "GPT generation queued…")
    _start_worker(job_id, "gpt", run)
    return {"status": "started"}


@app.put("/api/jobs/{job_id}/texts")
def update_texts(job_id: str, body: dict = Body(...)):
    from pipeline import export as export_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    cut = body.get("cut", "broadcast")
    key = f"gpt_records_{cut}"
    records = job.get(key, [])
    
    if not records:
        return JSONResponse({"error": "No records found to update"}, status_code=400)

    updates = body.get("texts", {})
    if not updates:
        return JSONResponse({"error": "No text updates provided"}, status_code=400)

    # Apply updates
    for rec in records:
        s_id = str(rec.get("slot"))
        if s_id in updates:
            old_text = str(rec.get("text") or "")
            new_text = str(updates[s_id] or "")
            rec["text"] = new_text

            # A failed/skipped slot should only become usable AD text when the
            # user has actually supplied replacement content.
            if new_text.strip() and new_text != old_text:
                rec["ok"] = True
                rec["skipped"] = False
                rec["reason"] = ""
                rec.pop("error", None)

    try:
        # Re-export files with the new texts
        run_folder = sm.job_dir(job_id) / "output"
        paths = export_mod.write_outputs(run_folder, records, cut)

        # Update job state
        sm.update_job(job_id, **{key: records}, 
                      output_paths={**job.get("output_paths", {}), **paths})
        
        return {"status": "success", "updated_count": len(updates)}
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


@app.put("/api/jobs/{job_id}/slots")
def update_slots(job_id: str, body: dict = Body(...)):
    """Update slot timings and implicitly update corresponding gpt_records and output files."""
    from pipeline import export as export_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    slots_df = job.get("slots_df")
    if slots_df is None:
        return JSONResponse({"error": "No slots found to update"}, status_code=400)

    updates = body.get("slots", [])
    if not updates:
        return JSONResponse({"error": "No slot updates provided"}, status_code=400)

    # Check if updates is an array (the UI might send it wrapped in `{ slots: [...] }` or natively)
    if not isinstance(updates, list):
        keys = list(updates.keys())
        if keys and isinstance(updates[keys[0]], dict):
            # Dict mapping of slot ID -> string text maybe? No, this is for /slots
            pass
    cut = body.get("cut")
    if not cut:
        if job.get("gpt_records_broadcast"):
            cut = "broadcast"
        elif job.get("gpt_records_directors"):
            cut = "directors"
        else:
            cut = "broadcast" # default fallback
            
    key = f"gpt_records_{cut}"
    records = job.get(key, [])

    # Update slots_df inline
    # For a robust approach we can index by 'slot'
    slots_updated_count = 0
    records_updated_count = 0
    
    # Create quick lookups
    # It might be easier to iterate over the provided array
    for update in updates:
        s_id = update.get("slot")
        start_s = update.get("start_s")
        end_s = update.get("end_s")
        if s_id is None or start_s is None or end_s is None:
            continue
            
        # 1. Update slots_df
        # Check if the slot exists in the dataframe
        if "slot" in slots_df.columns:
            mask = slots_df["slot"] == s_id
            if mask.any():
                slots_df.loc[mask, "start_s"] = float(start_s)
                slots_df.loc[mask, "end_s"] = float(end_s)
                slots_updated_count += 1
        
        # 2. Update gpt_records if they exist
        if records:
            for rec in records:
                if str(rec.get("slot")) == str(s_id):
                    rec["start_s"] = float(start_s)
                    rec["end_s"] = float(end_s)
                    rec["duration_s"] = rec["end_s"] - rec["start_s"]
                    records_updated_count += 1
                    break

    try:
        paths = job.get("output_paths", {})
        # Only re-export if we have records to export
        if records:
            run_folder = sm.job_dir(job_id) / "output"
            new_paths = export_mod.write_outputs(run_folder, records, cut)
            paths.update(new_paths)

        # Update job state
        sm.update_job(job_id, slots_df=slots_df, **{key: records}, output_paths=paths)
        
        return {
            "status": "success", 
            "slots_updated": slots_updated_count,
            "records_updated": records_updated_count
        }
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)
# ── TTS & Export ──────────────────────────────────────────────────────────────

@app.post("/api/jobs/{job_id}/tts")
def run_tts_export(job_id: str, body: dict = Body(default={})):
    from pipeline import tts_export as tts_mod
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)
        
    cut = body.get("cut", "broadcast")
    key = f"gpt_records_{cut}"
    records = job.get(key)
    
    if not records:
        return JSONResponse({"error": f"No GPT records found for cut '{cut}'. Run generation first."}, status_code=400)
        
    api_key = str(body.get("api_key") or os.environ.get("OPENAI_API_KEY", "")).strip()
    if not api_key:
        return JSONResponse({"error": "OpenAI API key required"}, status_code=400)
        
    voice = body.get("voice", "alloy")
    model = str(body.get("model") or "openai/tts-1-hd").strip()
    ducking_volume = float(body.get("ducking_volume", 0.4))
    
    def run():
        sm.job_id_var.set(job_id)
        try:
            _mark_step_running(job_id, "tts", "Generating TTS audio...")
            
            job_path = sm.job_dir(job_id)
            tts_dir = job_path / "tts"
            
            def cb_tts(msg, cur, total):
                _push_progress(job_id, "tts", msg, cur, total)
                
            tts_files = tts_mod.generate_tts(
                records=records,
                api_key=api_key,
                output_dir=tts_dir,
                voice=voice,
                model=model,
                progress_cb=cb_tts
            )
            
            _push_progress(job_id, "tts", "Mixing audio into MP4...", 0, 100)
            
            def cb_export(msg, cur, total):
                 _push_progress(job_id, "tts", msg, cur, total)
                 
            final_mp4_path = str(job_path / f"output_{cut}.mp4")
            
            tts_mod.mix_audio_and_export(
                video_path=job["video_path"],
                records=records,
                output_path=final_mp4_path,
                ducking_volume=ducking_volume,
                progress_cb=cb_export
            )
            
            paths = job.get("output_paths", {})
            paths["final_mp4"] = final_mp4_path
            
            sm.update_job(job_id, 
                          final_mp4_path=final_mp4_path,
                          output_paths=paths,
                          **{key: records})
            
            sm.set_status(job_id, "idle")
            _push_progress(job_id, "tts", "TTS export complete.", 100, 100)
            _push(job_id, "tts_done", {
                "tts_files_count": len(tts_files),
                "final_mp4": final_mp4_path,
                "model": model,
            })
            
        except Exception as exc:
            logger.exception("TTS export worker failed for job %s", job_id)
            sm.set_status(job_id, "error", str(exc))
            _push(job_id, "error", {"step": "tts", "message": str(exc)})
            
    _mark_step_running(job_id, "tts", "TTS export queued…")
    _start_worker(job_id, "tts", run)
    return {"status": "started"}


# ── SSE Progress Stream ────────────────────────────────────────────────────────

@app.get("/api/jobs/{job_id}/stream")
async def status_stream(job_id: str, request: Request):
    async def generate():
        topic = f"job:{job_id}"
        last_event_id = request.headers.get("last-event-id", "")
        try:
            cursor = int(last_event_id) if last_event_id else 0
        except ValueError:
            cursor = 0

        # This stream only needs status/progress. Avoid refreshing person review
        # artifacts while running inside the event loop.
        job = sm.get_job(job_id, refresh_person_review=False)
        last_status = job.get("status") if job else None
        last_progress_key: Optional[str] = None
        if job:
            yield f"data: {json.dumps({'event': 'connected', 'status': job['status']})}\n\n"

        if cursor > 0:
            missed_events = event_bus.replay_after(topic, cursor)
            for item in missed_events:
                yield _sse_message(item)
                cursor = item.seq
                if item.event == "progress":
                    last_progress_key = _stable_json_key(item.data)
        elif job:
            latest_event = event_bus.latest(topic, "progress")
            if latest_event:
                yield _sse_message(latest_event)
                cursor = latest_event.seq
                last_progress_key = _stable_json_key(latest_event.data)
            else:
                latest_progress = _latest_progress_for_job(job_id, job)
                if latest_progress:
                    yield f"data: {json.dumps({'event': 'progress', 'data': latest_progress})}\n\n"
                    last_progress_key = _stable_json_key(latest_progress)
                latest_any_event = event_bus.latest(topic)
                if latest_any_event:
                    cursor = latest_any_event.seq

        loop = asyncio.get_running_loop()
        while True:
            if await request.is_disconnected():
                break
            try:
                # Use run_in_executor to avoid blocking the event loop
                new_events = await loop.run_in_executor(None, event_bus.wait_after, topic, cursor, 1.0)
                if new_events:
                    for item in new_events:
                        yield _sse_message(item)
                        cursor = item.seq
                        if item.event == "progress":
                            last_progress_key = _stable_json_key(item.data)
                else:
                    sidecar = await loop.run_in_executor(None, _job_sidecar_snapshot, job_id)
                    if not sidecar:
                        yield "data: {\"event\":\"ping\"}\n\n"
                        continue

                    status = sidecar.get("status")
                    progress = sidecar.get("progress")
                    progress_key = _stable_json_key(progress) if progress else None
                    if status != last_status:
                        last_status = status
                        yield f"data: {json.dumps({'event': 'job_status', 'data': {'status': status}})}\n\n"
                    elif status == "running" and progress and progress_key != last_progress_key:
                        last_progress_key = progress_key
                        yield f"data: {json.dumps({'event': 'progress', 'data': progress})}\n\n"
                    else:
                        yield "data: {\"event\":\"ping\"}\n\n"
            except Exception:
                pass

    return StreamingResponse(generate(), media_type="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/jobs/summary_stream")
async def job_summary_stream(request: Request, job_ids: str = ""):
    ids = [job_id.strip() for job_id in job_ids.split(",") if job_id.strip()]
    subscriber = {"job_ids": set(ids), "queue": queue.Queue()}

    def summaries_event() -> str:
        summaries = [
            summary
            for job_id in ids
            if (summary := _job_summary_payload(job_id)) is not None
        ]
        return f"event: summaries\ndata: {json.dumps(summaries)}\n\n"

    async def get_summaries_event(loop) -> str:
        started_at = time.perf_counter()
        event = await loop.run_in_executor(None, summaries_event)
        elapsed = time.perf_counter() - started_at
        if elapsed >= 1.0:
            logger.warning("Summary stream snapshot took %.3fs for %d jobs", elapsed, len(ids))
        return event

    async def generate():
        with _SSE_LOCK:
            _SUMMARY_STREAMS.append(subscriber)

        loop = asyncio.get_running_loop()
        try:
            yield await get_summaries_event(loop)
            while True:
                if await request.is_disconnected():
                    break

                try:
                    await loop.run_in_executor(None, subscriber["queue"].get, True, 2.0)
                except queue.Empty:
                    pass

                yield await get_summaries_event(loop)
                yield "event: ping\ndata: {}\n\n"
        finally:
            with _SSE_LOCK:
                if subscriber in _SUMMARY_STREAMS:
                    _SUMMARY_STREAMS.remove(subscriber)

    return StreamingResponse(generate(), media_type="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ── Results ────────────────────────────────────────────────────────────────────

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, request: Request):
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    # Return serialisable subset
    import math

    def make_serializable(df):
        if df is None:
            return None
        # Replace NaN with None
        df_clean = df.replace({float('nan'): None})
        return df_clean.to_dict(orient="records")

    segments = make_serializable(job.get("segments_df")) or []
    transcript_preview = "\n".join(
        str(segment.get("text", "")).strip()
        for segment in segments[:5]
        if str(segment.get("text", "")).strip()
    )
    video_path = job.get("video_path")
    video_cache_key = None
    if video_path and Path(video_path).exists():
        stat = Path(video_path).stat()
        video_cache_key = f"{stat.st_size}-{stat.st_mtime_ns}"

    out = {
        "job_id": job_id,
        "status": job.get("status"),
        "video_stats": job.get("video_stats"),
        "pauses_count": len(job["pauses_df"]) if job.get("pauses_df") is not None else 0,
        "transcript_segments_count": len(segments),
        "transcript_preview": transcript_preview,
        "slots_count": len(job["slots_df"]) if job.get("slots_df") is not None else 0,
        "images_count": len(job["scene_images"]) if job.get("scene_images") else 0,
        "persons_count": len(job["persons_df"]) if job.get("persons_df") is not None else 0,
        "persons_analyzed": bool((job.get("person_review") or {}).get("review_available")) and not job.get("person_review_error") and not job.get("persons_analysis_running"),
        "attribute_stage": attribute_state.status(job["job_dir"]),
        "persons_version": (job.get("person_review") or {}).get("version"),
        "unassigned_tracks_count": len((job.get("person_review") or {}).get("unassigned_tracks", [])),
        "person_stages": stage_state.status(job["job_dir"]) if not job.get("person_review_error") else {"error": job["person_review_error"]},
        
        # Timeline data
        "pauses": make_serializable(job.get("pauses_df")),
        "slots": make_serializable(job.get("slots_df")),
        "scenes": make_serializable(job.get("scenes_df")),
        "slot_map": job.get("slot_map_df").to_dict(orient="records") if (job.get("slot_map_df") is not None and not job.get("slot_map_df").empty) else None,
        "video_path": video_path,
        "original_video_filename": job.get("original_video_filename"),
        "video_sha256": job.get("video_sha256"),
        "video_cache_key": video_cache_key,
        
        "transcript_meta": job.get("transcript_meta"),
        "segments": segments,
        "quality_report": job.get("quality_report"),
        "config": job.get("config"),
        "output_paths": {**{k: Path(v).name for k, v in (job.get("output_paths") or {}).items()}, 
                         **({"log": sm.JOB_LOG_FILENAME} if Path(sm.job_dir(job_id) / sm.JOB_LOG_FILENAME).exists() else {})},
        "gpt_records": job.get("gpt_records_broadcast") or job.get("gpt_records_directors"),
        "final_mp4_path": job.get("final_mp4_path"),
        "links": build_hateoas_links(job, str(request.base_url)),
        "latest_progress": _latest_progress_for_job(job_id, job)
    }
    return out

@app.get("/api/jobs/{job_id}/summary")
def get_job_summary(job_id: str):
    summary = _job_summary_payload(job_id)
    if summary is None:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    return summary

def build_hateoas_links(job: dict, base_url: str):
    """Dynamically generate valid next actions for a single job."""
    base = base_url.rstrip("/")
    jid = job["job_id"]
    links = [
        {"rel": "self", "href": f"{base}/api/jobs/{jid}", "method": "GET"},
        {"rel": "stream", "href": f"{base}/api/jobs/{jid}/stream", "method": "GET"},
        {"rel": "upload-video", "href": f"{base}/api/jobs/{jid}/video", "method": "POST"},
        {"rel": "upload-srt", "href": f"{base}/api/jobs/{jid}/srt", "method": "POST"}
    ]
    if job.get("video_path"):
        links.append({"rel": "run-tracking", "href": f"{base}/api/jobs/{jid}/person-analysis/tracking", "method": "POST"})
        if stage_state.status(job["job_dir"])["tracking_ready"]:
            links.append({"rel": "run-identities", "href": f"{base}/api/jobs/{jid}/person-analysis/identities", "method": "POST"})
        links.append({"rel": "run-vad", "href": f"{base}/api/jobs/{jid}/vad", "method": "POST"})
        links.append({"rel": "run-transcribe", "href": f"{base}/api/jobs/{jid}/transcribe", "method": "POST"})
        
    if job.get("pauses_df") is not None:
        links.append({"rel": "run-slots", "href": f"{base}/api/jobs/{jid}/slots", "method": "POST"})
        
    if job.get("slots_df") is not None and job.get("video_path"):
        links.append({"rel": "run-images", "href": f"{base}/api/jobs/{jid}/images", "method": "POST"})

    if job.get("scene_images") is not None and len(job.get("scene_images", [])) > 0:
        links.append({"rel": "run-gpt", "href": f"{base}/api/jobs/{jid}/gpt", "method": "POST"})
        
    return links


# ── Download ───────────────────────────────────────────────────────────────────

@app.get("/api/jobs/{job_id}/downloads/{file_key}")
def download(job_id: str, file_key: str):
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    if file_key == "video":
        file_path = job.get("video_path")
    elif file_key == "log":
        file_path = str(Path(job["job_dir"]) / sm.JOB_LOG_FILENAME)
    else:
        paths = job.get("output_paths") or {}
        file_path = paths.get(file_key)
        
    if not file_path or not Path(file_path).exists():
        return JSONResponse({"error": "File not found"}, status_code=404)

    filename = Path(file_path).name
    if file_key == "video":
        return FileResponse(
            file_path,
            filename=filename,
            headers={"Cache-Control": "private, max-age=604800, immutable"},
            content_disposition_type="inline",
        )

    return FileResponse(file_path, filename=filename)


# ── TTS Audio Preview ──────────────────────────────────────────────────────────

@app.get("/api/jobs/{job_id}/tts/{slot_id}")
def preview_tts(job_id: str, slot_id: int):
    """Serve the per-slot TTS mp3 file for inline browser playback."""
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    job_path = sm.job_dir(job_id)
    audio_path = job_path / "tts" / f"slot_{slot_id}.mp3"
    if not audio_path.exists():
        return JSONResponse({"error": f"TTS file for slot {slot_id} not found"}, status_code=404)

    return FileResponse(str(audio_path), media_type="audio/mpeg", filename=audio_path.name)


# ── Image Preview ──────────────────────────────────────────────────────────────

@app.get("/api/jobs/{job_id}/images/{img_name:path}")
def preview_image(job_id: str, img_name: str):
    job = sm.get_job(job_id)
    if not job:
        return JSONResponse({"error": ERR_UNKNOWN_JOB}, status_code=404)

    job_path = sm.job_dir(job_id)
    # Restrict to frames / gapfill subdirs
    for subdir in ["frames", "gapfill"]:
        candidate = job_path / subdir / img_name
        if candidate.exists():
            return FileResponse(candidate, media_type="image/jpeg")

    return JSONResponse({"error": "Image not found"}, status_code=404)



# ── Run Server ─────────────────────────────────────────────────────────────────

def main():
    sm.setup_job_logging()
    graceful_timeout = int(os.environ.get("UVICORN_GRACEFUL_TIMEOUT", "1"))
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        timeout_graceful_shutdown=graceful_timeout,
    )

if __name__ == "__main__":
    main()
