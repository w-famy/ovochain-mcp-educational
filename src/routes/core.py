from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, PlainTextResponse

from ..config import AppState, get_app_state
from ..manifest import get_manifest

router = APIRouter()


@router.get("/")
async def root_get():
    return JSONResponse(
        {
            "name": "mcp_ovocore_test",
            "version": "0.2.0",
            "description": "Local FastMCP PoC for OVOCHAIN development support",
            "endpoints": {
                "manifest": "/mcp/manifest",
                "docs": "/mcp/docs",
                "health": "/health",
            },
        }
    )


@router.get("/health")
async def health():
    return JSONResponse({"status": "ok"})


@router.get("/mcp/manifest")
async def manifest(state: AppState = Depends(get_app_state)):
    return JSONResponse(get_manifest(state))


@router.get("/.well-known/mcp/manifest")
async def manifest_well_known(state: AppState = Depends(get_app_state)):
    return JSONResponse(get_manifest(state))


@router.get("/mcp/docs", response_class=PlainTextResponse)
async def docs():
    return """
MCP PoC - Documentation

Endpoints disponibles:
- GET  /                     : Info serveur
- GET  /health               : Health check
- GET  /mcp/manifest         : Manifest complet
- GET  /mcp/docs             : Cette documentation
- POST /mcp/initialize       : Initialisation MCP
- GET  /mcp/events           : SSE keepalive
- POST /rpc                  : JSON-RPC 2.0

Modules:
- filesystem: read_file, write_file, search, find_file
- execution: run
- git: status, add, commit, push, pull, log, branch_*, checkout, diff, merge, stash, remote_list, tag_*, reset, revert

Voir /mcp/manifest pour les détails complets.
"""
