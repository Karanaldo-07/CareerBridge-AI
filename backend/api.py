from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from .analysis import Analysis, Plan, analyze, make_plan
from .catalog import DATA
from .evaluate import evaluate
from .resume import MAX_BYTES, MAX_CHARS, parse_pdf, parse_text
from .skills import ALIASES

app = FastAPI(title="CareerBridge AI", docs_url=None, redoc_url=None)


@app.exception_handler(RequestValidationError)
async def invalid_fields(request, exc):
    error = exc.errors()[0]
    field = ".".join(str(k) for k in error["loc"][1:])
    return JSONResponse({"detail": f"{field or 'Input'} — {error['msg']}"}, status_code=422)


@app.exception_handler(ValueError)
async def invalid_input(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=422)


@app.middleware("http")
async def private_response(request: Request, call_next):
    if request.method == "POST":
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Use the local application."}, status_code=403)
        size = request.headers.get("content-length", "")
        limit = MAX_BYTES if request.url.path == "/parse" else 1024 * 1024
        if not size.isdigit() or int(size) > limit:
            return JSONResponse({"detail": "Input is too large or has no size."}, status_code=413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.post("/parse")
async def parse(request: Request):
    mime = request.headers.get("content-type", "").split(";")[0].lower()
    raw = await request.body()
    if mime == "application/pdf":
        return await run_in_threadpool(parse_pdf, raw)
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
    return analyze(payload)


@app.post("/plan")
def plan(payload: Plan):
    return make_plan(payload)


@app.get("/evaluation")
def evaluation():
    import json
    path = DATA / "evaluation.json"
    if not path.exists():
        path = DATA / "synthetic-results.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else evaluate([])


dist = DATA.parent / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="client")
