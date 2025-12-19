from .core import router as core_router
from .execution import router as execution_router
from .filesystem import router as filesystem_router
from .git import router as git_router
from .rpc import router as rpc_router

__all__ = [
    "core_router",
    "filesystem_router",
    "execution_router",
    "git_router",
    "rpc_router",
]
