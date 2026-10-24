# ai-generated: 60% - Lab 3 request metrics drafted by AI
from __future__ import annotations

import time

from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Histogram, generate_latest
from starlette.types import ASGIApp, Message, Receive, Scope, Send

REGISTRY = CollectorRegistry()
REQUEST_DURATION = Histogram(
    "http_server_request_duration_seconds",
    "Duration of HTTP server requests in seconds.",
    ("http_request_method", "http_route", "http_response_status_code"),
    buckets=(
        0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.12, 0.135, 0.15, 0.165,
        0.18, 0.2, 0.25, 0.5, 0.75, 1, 2.5, 5, 7.5, 10,
    ),
    registry=REGISTRY,
)


class RequestMetricsMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path") == "/metrics":
            await self.app(scope, receive, send)
            return

        started_at = time.perf_counter()
        status_code = 500
        observed = False

        async def send_and_observe(message: Message) -> None:
            nonlocal status_code, observed
            if message["type"] == "http.response.start":
                status_code = message["status"]

            await send(message)

            if (
                message["type"] == "http.response.body"
                and not message.get("more_body", False)
                and not observed
            ):
                route = scope.get("route")
                route_template = getattr(route, "path", None) or "unmatched"
                REQUEST_DURATION.labels(
                    http_request_method=scope.get("method", ""),
                    http_route=route_template,
                    http_response_status_code=str(status_code),
                ).observe(time.perf_counter() - started_at)
                observed = True

        await self.app(scope, receive, send_and_observe)


def metrics_response() -> Response:
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)
