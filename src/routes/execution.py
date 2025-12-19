from __future__ import annotations

from fastapi import APIRouter, Depends

from ..config import AppState, get_app_state
from ..models import ExecRequest

router = APIRouter(prefix="/exec")


@router.post("/run")
async def exec_run(req: ExecRequest, state: AppState = Depends(get_app_state)):
    result = await state.exec.run(req.command, req.args, req.timeout)
    return result
