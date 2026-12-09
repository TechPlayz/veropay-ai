import os
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.config import Settings, request_settings
from app.init_db import init_db
from app.limits import RateLimits
from app.routes import auth, chat, dashboard, fairness, intelligence, jobs, ocr, rides, route_info


BACKEND_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"


class RequestBoundary:
    def __init__(self, app, *, api):
        self.app = app
        self.api = api

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        settings = self.api.state.settings
        token = request_settings.set(settings)
        try:
            if scope["method"] in {"POST", "PUT", "PATCH"}:
                path = scope["path"].rstrip("/")
                maximum = (settings.upload_bytes + 64 * 1024
                           if path in {"/ocr/ride", "/ocr/vehicle"}
                           else 256 * 1024)
                body = bytearray()
                while True:
                    event = await receive()
                    if event["type"] == "http.disconnect":
                        return
                    chunk = event.get("body", b"")
                    if len(body) + len(chunk) > maximum:
                        response = JSONResponse({"detail": "Request body is too large."}, status_code=413)
                        await response(scope, receive, send)
                        return
                    body.extend(chunk)
                    if not event.get("more_body", False):
                        break

                original_receive = receive
                pending = True

                async def buffered_receive():
                    nonlocal pending
                    if pending:
                        pending = False
                        return {"type": "http.request", "body": bytes(body), "more_body": False}
                    return await original_receive()

                receive = buffered_receive
            async def private_send(message):
                if message["type"] == "http.response.start":
                    message["headers"] = [*message.get("headers", []), (b"cache-control", b"no-store")]
                await send(message)

            await self.app(scope, receive, private_send)
        finally:
            request_settings.reset(token)


def create_app(settings: Settings | None = None):
    if settings is None:
        load_dotenv(dotenv_path=BACKEND_ENV_PATH, override=False)
        configured = Settings.from_env(os.environ)
    else:
        configured = settings
    configured.validate()

    @asynccontextmanager
    async def lifespan(api):
        try:
            init_db(configured.database_path)
        except sqlite3.Error:
            raise RuntimeError("Could not initialize the configured SQLite database.") from None
        yield

    api = FastAPI(title="VeroPay API", version="1.0.0", lifespan=lifespan)
    api.state.settings = configured
    api.state.rate_limits = RateLimits()
    api.add_middleware(RequestBoundary, api=api)
    api.add_middleware(
        CORSMiddleware,
        allow_origins=list(configured.cors_origins),
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @api.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError):
        # Do not echo invalid input, passwords, document values, or validator context.
        errors = [
            {"loc": item["loc"][:1] if item["type"] == "extra_forbidden" else item["loc"],
             "msg": "Invalid value."}
            for item in exc.errors()
        ]
        return JSONResponse({"detail": errors}, status_code=422)

    for module in (auth, chat, dashboard, fairness, intelligence, jobs, ocr, rides, route_info):
        api.include_router(module.router)

    @api.get("/")
    def root():
        return {"message": "VeroPay API is running"}

    return api
