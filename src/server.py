from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from .config import AppState
from .routes import (
    core_router,
    execution_router,
    filesystem_router,
    git_router,
    rpc_router,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("server")

app = FastAPI(title="MCP PoC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

state = AppState()


@app.middleware("http")
async def inject_state(request: Request, call_next):
    request.state.app_state = state
    response = await call_next(request)
    return response


def get_state(request: Request) -> AppState:
    return request.state.app_state


app.include_router(core_router)
app.include_router(filesystem_router)
app.include_router(execution_router)
app.include_router(git_router)
app.include_router(rpc_router)
