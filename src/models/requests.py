from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class ReadRequest(BaseModel):
    path: str


class WriteRequest(BaseModel):
    path: str
    content: str
    create_dirs: bool = True


class SearchRequest(BaseModel):
    root: str
    query: str
    regex: bool = False
    max_results: int = 200


class ExecRequest(BaseModel):
    command: str
    args: List[str] = []
    timeout: Optional[int] = None


class FindRequest(BaseModel):
    filename: str
    root: str = ""
    max_results: int = 50


class GitStatusRequest(BaseModel):
    pass


class GitAddRequest(BaseModel):
    files: Optional[List[str]] = None


class GitCommitRequest(BaseModel):
    message: str


class GitPushRequest(BaseModel):
    remote: str = "origin"
    branch: Optional[str] = None


class GitPullRequest(BaseModel):
    remote: str = "origin"
    branch: Optional[str] = None


class GitLogRequest(BaseModel):
    max_count: int = 10


class GitBranchRequest(BaseModel):
    name: str
    force: bool = False


class GitCheckoutRequest(BaseModel):
    branch: str
    create: bool = False


class GitDiffRequest(BaseModel):
    target: Optional[str] = None
    cached: bool = False


class GitMergeRequest(BaseModel):
    branch: str
    no_ff: bool = False


class GitStashRequest(BaseModel):
    action: str = "push"
    message: Optional[str] = None


class GitTagRequest(BaseModel):
    name: str
    message: Optional[str] = None


class GitResetRequest(BaseModel):
    mode: str = "mixed"
    target: str = "HEAD"


class GitRevertRequest(BaseModel):
    commit: str
