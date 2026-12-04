from __future__ import annotations

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .controllers.api_controller import ApiController
from .controllers.persistence_controller import PersistenceController
from .controllers.stream_controller import StreamController
from .routes.api_routes import create_api_router
from .routes.persistence_routes import create_persistence_router
from .routes.stream_routes import create_stream_router
from .services.runtime import TwinRuntime

load_dotenv()
runtime = TwinRuntime()


@asynccontextmanager
async def lifespan(app: FastAPI):
    tasks = []
    try:
        await runtime.initialize()
        tasks = await runtime.start()
        yield
    finally:
        if tasks:
            await runtime.stop(tasks)
        await runtime.database.close()


app = FastAPI(
    title="Universe Digital Twin",
    description="A fictional, MQTT-backed timeline, position, and biometric layer for humanity from 2006 to 2046.",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "https://venerable-kitten-ab8503.netlify.app,http://localhost:3000,http://51.79.172.179:3000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(create_api_router(ApiController(runtime)))
app.include_router(create_persistence_router(PersistenceController(runtime)))
app.include_router(create_stream_router(StreamController(runtime)))
