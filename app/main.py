import time
from contextlib import asynccontextmanager
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

from fastapi import FastAPI
import sentry_sdk

from app.settings import settings

from app.ai.checkpointer_manager import checkpointer_manager
from app.ai.async_checkpointer_manager import async_checkpointer_manager
from app.ai.async_graph import build_async_graph
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.health import router as health_router
from app.core.logging import setup_logging
from app.core.metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
)
from app.core.telemetry import setup_telemetry


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await async_checkpointer_manager.get()
        app.state.async_graph = await build_async_graph()

        yield
    finally:
        app.state.async_graph = None

        await async_checkpointer_manager.close()
        checkpointer_manager.close()

        tracer_provider.shutdown()


setup_logging()

if settings.SENTRY_DSN:
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        traces_sample_rate=0.0,
    )

app = FastAPI(lifespan=lifespan)

tracer_provider = setup_telemetry(app)

# metrics middleware
@app.middleware("http")
async def prometheus_metrics_middleware(request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    duration = time.perf_counter() - start_time

    HTTP_REQUESTS_TOTAL.labels(
        method=request.method,
        endpoint=request.url.path,
        http_status=response.status_code,
    ).inc()

    HTTP_REQUEST_DURATION_SECONDS.labels(
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)

    return response

@app.get("/metrics", include_in_schema=False)
async def prometheus_metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(health_router)
