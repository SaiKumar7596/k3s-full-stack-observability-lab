import asyncio
import json
import logging
import os
import random
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, make_asgi_app

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor


# -----------------------------
# OpenTelemetry configuration
# -----------------------------

resource = Resource.create({
    "service.name": "fastapi-observability-app"
})

provider = TracerProvider(resource=resource)

otlp_exporter = OTLPSpanExporter(
    endpoint=os.getenv(
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "http://otel-collector.monitoring.svc.cluster.local:4317"
    ),
    insecure=True,
)

provider.add_span_processor(
    BatchSpanProcessor(otlp_exporter)
)

trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)


# -----------------------------
# JSON logging configuration
# -----------------------------

class JSONFormatter(logging.Formatter):
    def format(self, record):
        span = trace.get_current_span()
        context = span.get_span_context()

        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": (
                format(context.trace_id, "032x")
                if context.is_valid else None
            ),
            "span_id": (
                format(context.span_id, "016x")
                if context.is_valid else None
            ),
        }

        return json.dumps(log_data)


handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())

logger = logging.getLogger("observability-app")
logger.setLevel(logging.INFO)
logger.handlers.clear()
logger.addHandler(handler)
logger.propagate = False


# -----------------------------
# Prometheus metrics
# -----------------------------

REQUEST_COUNT = Counter(
    "app_requests_total",
    "Total application requests",
    ["method", "endpoint", "status"]
)

REQUEST_DURATION = Histogram(
    "app_request_duration_seconds",
    "Application request duration",
    ["endpoint"]
)


# -----------------------------
# FastAPI application
# -----------------------------

app = FastAPI(
    title="Full Stack Observability Demo",
    version="1.0"
)

app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):

    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.perf_counter()

    try:
        response = await call_next(request)
        status = response.status_code
        return response

    except Exception:
        status = 500
        logger.exception("Unhandled application exception")
        raise

    finally:
        duration = time.perf_counter() - start_time

        REQUEST_COUNT.labels(
            request.method,
            request.url.path,
            str(status)
        ).inc()

        REQUEST_DURATION.labels(
            request.url.path
        ).observe(duration)


# -----------------------------
# Application endpoints
# -----------------------------

@app.get("/")
async def home():
    logger.info("Home endpoint accessed")
    return {"message": "FastAPI observability application is running"}


@app.get("/health")
async def health():
    logger.info("Health check successful")
    return {"status": "healthy"}


@app.get("/work")
async def perform_work():

    with tracer.start_as_current_span("business-operation"):

        processing_time = random.uniform(0.2, 1.5)

        logger.info("Business operation started")

        await asyncio.sleep(processing_time)

        logger.info(
            "Business operation completed",
            extra={"processing_time": processing_time}
        )

        return {
            "message": "Business operation completed",
            "processing_time": round(processing_time, 2)
        }


@app.get("/error")
async def generate_error():

    logger.error("Simulated application error")

    return JSONResponse(
        status_code=500,
        content={"error": "Simulated application failure"}
    )


# Automatically create request traces for FastAPI endpoints.
FastAPIInstrumentor.instrument_app(app)
