import re
from collections import deque
from threading import BoundedSemaphore
from time import monotonic

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from .analysis import Analysis, Plan, analyze, make_plan
from .catalog import DATA
from .evaluate import evaluate
from .metrics import Aggregate
from .pdf_worker import read_pdf
from .resume import MAX_BYTES, MAX_CHARS, ResumeError, parse_text
from .skills import ALIASES

app = FastAPI(title="CareerBridge AI", docs_url=None, openapi_url=None, redoc_url=None)
_slots = BoundedSemaphore(4)
# One loopback user per process. No addresses, tokens or profile data are retained.
_recent: deque[float] = deque(maxlen=180)


def allow_post(now):
    while _recent and _recent[0] <= now - 60:
        _recent.popleft()
    if len(_recent) >= _recent.maxlen:
        return False
    _recent.append(now)
    return True


_local = re.compile(r"(?:127\.0\.0\.1|localhost|\[::1\])(?::[0-9]{1,5})?")
_headers = {
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Content-Security-Policy": (
        "default-src 'self'; object-src 'none'; base-uri 'none'; "
        "frame-ancestors 'none'; form-action 'none'"
    ),
}


def error(message, code=422):
    return JSONResponse({"detail": message}, status_code=code)


@app.exception_handler(RequestValidationError)
async def invalid_fields(request, exc):
    issue = exc.errors()[0]
    if issue["type"] in {"extra_forbidden", "json_invalid"}:
        return error("Check the request fields and JSON format.")
    field = ".".join(str(k) for k in issue["loc"][1:])
    return error(f"{field or 'Input'} — {issue['msg']}")


@app.exception_handler(ResumeError)
async def invalid_resume(request, exc):
    return error(str(exc))


@app.middleware("http")
async def private_response(request: Request, call_next):
    response = await local_request(request, call_next)
    response.headers.update(_headers)
    return response


async def local_request(request, call_next):
    host = request.headers.get("host", "").lower()
    origin = request.headers.get("origin")
    if not _local.fullmatch(host):
        return error("Use a loopback address.", 400)
    if origin and origin != f"{request.url.scheme}://{host}":
        return error("Use the local application.", 403)
    if request.method != "POST":
        return await call_next(request)
    if request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
        return error("Use the local application.", 403)
    size = request.headers.get("content-length", "")
    limit = MAX_BYTES if request.url.path == "/parse" else 1024 * 1024
    if not re.fullmatch("[0-9]{1,10}", size) or int(size) > limit:
        return error("Input is too large or has no size.", 413)
    if request.url.path in {"/analyze", "/plan"} and (
        request.headers.get("content-type", "").split(";")[0].lower()
        != "application/json"
    ):
        return error("Provide JSON.", 415)
    if not allow_post(monotonic()):
        return error("Request limit reached. Wait a minute and retry.", 429)
    if not _slots.acquire(blocking=False):
        return error("The local service is busy. Try again shortly.", 429)
    try:
        return await call_next(request)
    finally:
        _slots.release()


@app.post("/parse")
async def parse(request: Request):
    mime = request.headers.get("content-type", "").split(";")[0].lower()
    raw = await request.body()
    if mime == "application/pdf":
        return await run_in_threadpool(read_pdf, raw)
    if mime == "text/plain":
        if len(raw) > MAX_CHARS * 4:
            raise HTTPException(413, "Paste at most 50,000 characters.")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(422, "Paste UTF-8 text or choose a PDF.") from None
        return await run_in_threadpool(parse_text, text)
    raise HTTPException(415, "Provide PDF or plain text.")


@app.get("/skills")
def skills():
    return sorted(ALIASES)


@app.post("/analyze")
def analysis(payload: Analysis):
    try:
        return analyze(payload)
    except ValidationError:
        raise HTTPException(422, "Check the reviewed profile and vacancy.") from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@app.post("/plan")
def plan(payload: Plan):
    try:
        return make_plan(payload)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@app.get("/evaluation", response_model=Aggregate, response_model_exclude_unset=True)
def evaluation():
    path = DATA / "evaluation.json"
    if not path.exists():
        path = DATA / "synthetic-results.json"
    if not path.exists():
        return evaluate([])
    try:
        if path.stat().st_size > 16_384:
            raise ValueError
        return Aggregate.model_validate_json(path.read_bytes())
    except (OSError, ValueError):
        raise HTTPException(
            503, "Evaluation unavailable. Check the local aggregate report."
        ) from None


dist = DATA.parent / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="client")
