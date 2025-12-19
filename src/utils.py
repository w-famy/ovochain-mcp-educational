from __future__ import annotations

import json
from typing import Any

from fastapi.responses import JSONResponse


def jsonrpc_result(id_val, result):
    return JSONResponse({"jsonrpc": "2.0", "id": id_val, "result": result})


def jsonrpc_error(id_val, code, message, data=None):
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return JSONResponse({"jsonrpc": "2.0", "id": id_val, "error": err})


def wrap_content_typed(name: str, tool_result: Any) -> dict:
    if name == "fs_read_file" and isinstance(tool_result, dict) and "content" in tool_result:
        text = tool_result["content"]
        return {"content": [{"type": "text", "text": text}]}
    text = json.dumps(tool_result, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": text}]}
