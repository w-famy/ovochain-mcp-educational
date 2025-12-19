from __future__ import annotations

from fastapi import APIRouter, Depends

from ..config import AppState, get_app_state
from ..models import (
    GitAddRequest,
    GitBranchRequest,
    GitCheckoutRequest,
    GitCommitRequest,
    GitDiffRequest,
    GitLogRequest,
    GitMergeRequest,
    GitPullRequest,
    GitPushRequest,
    GitResetRequest,
    GitRevertRequest,
    GitStashRequest,
    GitStatusRequest,
    GitTagRequest,
)

router = APIRouter(prefix="/git")


@router.post("/status")
async def git_status(req: GitStatusRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.status()


@router.post("/add")
async def git_add(req: GitAddRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.add(req.files)


@router.post("/commit")
async def git_commit(req: GitCommitRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.commit(req.message)


@router.post("/push")
async def git_push(req: GitPushRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.push(req.remote, req.branch)


@router.post("/pull")
async def git_pull(req: GitPullRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.pull(req.remote, req.branch)


@router.post("/log")
async def git_log(req: GitLogRequest, *, state: AppState = Depends(get_app_state)):
    return state.git.log(req.max_count)


@router.post("/branch/list")
async def git_branch_list(*, state: AppState = Depends(get_app_state)):
    return state.git.branch_list()


@router.post("/branch/create")
async def git_branch_create(req: GitBranchRequest, state: AppState = Depends(get_app_state)):
    return state.git.branch_create(req.name)


@router.post("/branch/delete")
async def git_branch_delete(req: GitBranchRequest, state: AppState = Depends(get_app_state)):
    return state.git.branch_delete(req.name, req.force)


@router.post("/checkout")
async def git_checkout(req: GitCheckoutRequest, state: AppState = Depends(get_app_state)):
    return state.git.checkout(req.branch, req.create)


@router.post("/diff")
async def git_diff(req: GitDiffRequest, state: AppState = Depends(get_app_state)):
    return state.git.diff(req.target, req.cached)


@router.post("/merge")
async def git_merge(req: GitMergeRequest, state: AppState = Depends(get_app_state)):
    return state.git.merge(req.branch, req.no_ff)


@router.post("/stash")
async def git_stash(req: GitStashRequest, state: AppState = Depends(get_app_state)):
    return state.git.stash(req.action, req.message)


@router.post("/remote/list")
async def git_remote_list(state: AppState = Depends(get_app_state)):
    return state.git.remote_list()


@router.post("/tag/list")
async def git_tag_list(state: AppState = Depends(get_app_state)):
    return state.git.tag_list()


@router.post("/tag/create")
async def git_tag_create(req: GitTagRequest, state: AppState = Depends(get_app_state)):
    return state.git.tag_create(req.name, req.message)


@router.post("/reset")
async def git_reset(req: GitResetRequest, state: AppState = Depends(get_app_state)):
    return state.git.reset(req.mode, req.target)


@router.post("/revert")
async def git_revert(req: GitRevertRequest, state: AppState = Depends(get_app_state)):
    return state.git.revert(req.commit)
