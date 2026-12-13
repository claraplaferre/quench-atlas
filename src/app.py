from pathlib import Path

from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import logging

import psycopg

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from src.database import get_connection
from src.services import (
    get_dataset_summary,
    get_magnets,
    get_magnet_details,
    get_model_results,
    get_anomaly_results,
    get_comparison_results,
)


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="QuenchAtlas API",
    description=(
        "Scientific data engineering and statistical "
        "analysis of synthetic superconducting "
        "magnet training experiments."
    ),
    version="0.1.0",
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)

@app.exception_handler(psycopg.Error)
async def database_error_handler(
    request: Request,
    exc: psycopg.Error,
):
    logger.error(
        "Database request failed: %s",
        type(exc).__name__,
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database service unavailable"
        },
    )


@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "application": "QuenchAtlas"
        },
    )

@app.get("/api/health")
def health():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

    return {
        "status": "healthy",
        "database": "connected",
    }


@app.get("/api/summary")
def summary():
    return get_dataset_summary()


@app.get("/api/magnets")
def magnets():
    return get_magnets()


@app.get("/api/magnets/{magnet_id}")
def magnet_details(magnet_id: str):
    details = get_magnet_details(magnet_id)

    if details is None:
        raise HTTPException(
            status_code=404,
            detail="Magnet not found",
        )

    return details


@app.get("/api/models")
def models():
    return get_model_results()


@app.get("/api/anomalies")
def anomalies():
    try:
        return get_anomaly_results()

    except ValueError as exc:
        logger.warning(
            "Anomaly analysis unavailable: %s",
            exc,
        )

        raise HTTPException(
            status_code=422,
            detail="Insufficient or unsuitable analytical data",
        ) from exc


@app.get("/api/comparison")
def comparison():
    try:
        return get_comparison_results()

    except ValueError as exc:
        logger.warning(
            "Laboratory comparison unavailable: %s",
            exc,
        )

        raise HTTPException(
            status_code=422,
            detail="Insufficient or unsuitable paired data",
        ) from exc
