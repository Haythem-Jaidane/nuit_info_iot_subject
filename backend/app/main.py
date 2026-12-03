from __future__ import annotations

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .controllers.api_controller import ApiController
from .controllers.stream_controller import StreamController
from .routes.api_routes import create_api_router
from .routes.stream_routes import create_stream_router
from .services.runtime import TwinRuntime

load_dotenv()
runtime = TwinRuntime()


@asynccontextmanager
async def lifespan(app: FastAPI):
    tasks = await runtime.start()
    try:
        yield
    finally:
        await runtime.stop(tasks)


app = FastAPI(
    title="Universe Digital Twin",
    description="A fictional, MQTT-backed timeline, position, and biometric layer for humanity from 2006 to 2046.",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(create_api_router(ApiController(runtime)))
app.include_router(create_stream_router(StreamController(runtime)))
