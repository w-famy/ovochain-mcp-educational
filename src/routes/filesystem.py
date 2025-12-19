from __future__ import annotations

from fastapi import APIRouter, Depends

from ..config import get_app_state
from ..models import FindRequest, ReadRequest, SearchRequest, WriteRequest

router = APIRouter(prefix="/fs")


@router.post("/read")
async def fs_read(req: ReadRequest, state = Depends(get_app_state)):
    content = state.fs.read_file(req.path)
    return {"path": req.path, "content": content}


@router.post("/write")
async def fs_write(req: WriteRequest, state = Depends(get_app_state)):
    info = state.fs.write_file(req.path, req.content, req.create_dirs)
    return info


@router.post("/search")
async def fs_search(req: SearchRequest, state = Depends(get_app_state)):
    results = state.fs.search(req.root, req.query, req.regex, req.max_results)
    return {"results": results}


@router.post("/find")
async def fs_find(req: FindRequest, state = Depends(get_app_state)):
    results = state.fs.find_file(req.filename, req.root, req.max_results)
    return {"results": results}
