from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, Body, Depends
from fastapi.responses import JSONResponse, StreamingResponse

from ..config import AppState, get_app_state
from ..execute import run_task as exec_run_task
from ..manifest import list_tools
from ..utils import jsonrpc_error, jsonrpc_result, wrap_content_typed

logger = logging.getLogger("server")

router = APIRouter()


def build_initialize_result(state: AppState, client_params: dict | None) -> dict:
    from ..manifest import get_manifest
    m = get_manifest(state)
    protocol_version = (client_params or {}).get("protocolVersion", "2025-03-26")
    return {
        "protocolVersion": protocol_version,
        "serverInfo": {"name": m["name"], "version": m["version"]},
        "capabilities": {"tools": {}},
        "manifestUrl": m["endpoints"]["manifest"]["path"],
        "documentationUrl": m["documentation"]["documentation_url"],
    }


async def mcp_tool_call(state: AppState, name: str, args: dict) -> dict:
    if name == "fs_find_file":
        results = state.fs.find_file(
            args["filename"],
            args.get("root", ""),
            max_results=int(args.get("max_results", 50)),
        )
        return {"results": results}

    if name == "fs_read_file":
        content = state.fs.read_file(args["path"])
        return {"path": args["path"], "content": content}

    if name == "fs_write_file":
        info = state.fs.write_file(
            args["path"],
            args["content"],
            create_dirs=bool(args.get("create_dirs", True)),
        )
        return info

    if name == "fs_search":
        results = state.fs.search(
            args["root"],
            args["query"],
            regex=bool(args.get("regex", False)),
            max_results=int(args.get("max_results", 200)),
        )
        return {"results": results}

    if name == "exec_run":
        out = state.exec.run(
            args["command"],
            args.get("args", []),
            timeout=args.get("timeout"),
        )
        return out

    if name == "exec_run_poetry":
        command = args.get("command")
        argv_args = args.get("args")
        cwd = args.get("cwd")
        timeout = args.get("timeout")
        max_stdout_bytes = args.get("max_stdout_bytes")
        max_stderr_bytes = args.get("max_stderr_bytes")

        if state.allowed_commands and command not in state.allowed_commands:
            allowed = ", ".join(sorted(state.allowed_commands))
            raise ValueError(f"Commande '{command}' non autorisée. Autorisées: {allowed}")

        result = exec_run_task(
            command=command,
            args=argv_args,
            cwd=cwd,
            timeout_sec=timeout,
            max_stdout_bytes=max_stdout_bytes,
            max_stderr_bytes=max_stderr_bytes,
            exec_config=state.exec_cfg,
        )
        return result

    # Git tools
    if name == "git_status":
        return state.git.status()

    if name == "git_add":
        return state.git.add(args.get("files", []))

    if name == "git_commit":
        return state.git.commit(args["message"])

    if name == "git_push":
        return state.git.push(args.get("remote"), args.get("branch"))

    if name == "git_pull":
        return state.git.pull(args.get("remote"), args.get("branch"))

    if name == "git_log":
        return state.git.log(args.get("max_count"))

    if name == "git_branch_list":
        return state.git.branch_list()

    if name == "git_branch_create":
        return state.git.branch_create(args["name"])

    if name == "git_branch_delete":
        return state.git.branch_delete(args["name"], args.get("force", False))

    if name == "git_checkout":
        return state.git.checkout(args["branch"], args.get("create", False))

    if name == "git_diff":
        return state.git.diff(args.get("target"), args.get("cached", False))

    if name == "git_merge":
        return state.git.merge(args["branch"], args.get("no_ff", False))

    if name == "git_stash":
        return state.git.stash(args.get("action"), args.get("message"))

    if name == "git_remote_list":
        return state.git.remote_list()

    if name == "git_tag_list":
        return state.git.tag_list()

    if name == "git_tag_create":
        return state.git.tag_create(args["name"], args.get("message"))

    if name == "git_reset":
        return state.git.reset(args.get("mode"), args.get("target"))

    if name == "git_revert":
        return state.git.revert(args["commit"])

    raise ValueError(f"Unknown tool: {name}")


@router.post("/mcp/initialize")
async def mcp_initialize(raw: dict = Body(default=None), state: AppState = Depends(get_app_state)):
    result = build_initialize_result(state, raw)
    return JSONResponse(result)


@router.get("/mcp/events")
async def mcp_events(state: AppState = Depends(get_app_state)):
    async def event_generator():
        while True:
            yield 'data: {"type":"keepalive"}\n\n'
            await asyncio.sleep(10)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/rpc")
async def rpc_handler(raw: dict = Body(default=None), state: AppState = Depends(get_app_state)):
    if not isinstance(raw, dict) or raw.get("jsonrpc") != "2.0":
        return jsonrpc_error(None, -32600, "Invalid Request")

    method = raw.get("method")
    id_val = raw.get("id")
    params = raw.get("params", {})

    if method == "initialize":
        res = build_initialize_result(state, params)
        return jsonrpc_result(id_val, res)

    if method == "tools/list":
        return jsonrpc_result(id_val, {"tools": list_tools()})

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})
        try:
            result = await mcp_tool_call(state, name, arguments)
            payload = wrap_content_typed(name, result)
            return jsonrpc_result(id_val, payload)
        except Exception as e:
            logger.exception("Tool error on %s", name)
            return jsonrpc_error(id_val, -32000, f"Tool error: {e}")

    if id_val is None:
        return JSONResponse({"jsonrpc": "2.0", "result": None})

    return jsonrpc_error(id_val, -32601, f"Method not found: {method}")


@router.post("/")
async def root_post(raw: dict = Body(default=None), state: AppState = Depends(get_app_state)):
    if isinstance(raw, dict) and raw.get("jsonrpc") == "2.0":
        return await rpc_handler(raw, state)
    return JSONResponse(build_initialize_result(state, raw if isinstance(raw, dict) else None))
