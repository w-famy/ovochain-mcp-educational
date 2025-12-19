from __future__ import annotations
from pathlib import Path
from typing import List, Dict, Optional
import os
import shlex
import subprocess

from ..security import SecurityGuard

class ExecutionModule:
    def __init__(self, config: dict, security: SecurityGuard) -> None:
        self.config = config
        self.security = security
        exec_cfg = config.get("execution", {}) or {}
        self.allowed_commands = set(exec_cfg.get("allowed_commands", []))
        self.workdir = Path(exec_cfg.get("workdir", config["workspace"]["root"])).resolve()
        self.timeout_default = int(exec_cfg.get("timeout", 30))
        # ensure workdir is inside workspace
        self.security.ensure_readable(self.workdir)

    def run(self, command: str, args: List[str], timeout: Optional[int] = None) -> Dict[str, str | int]:
        # security: only allow first token to be in allowlist
        # e.g., "poetry run pytest" -> first token "poetry" must be allowed
        tokens = shlex.split(command)
        if not tokens:
            raise ValueError("Empty command")
        first = tokens[0]
        if first not in self.allowed_commands:
            raise PermissionError(f"Command '{first}' not allowed")

        full_cmd = tokens + list(args)
        to = timeout if timeout is not None else self.timeout_default

        # Provide a minimal env: inherit but we could filter; we honor env_allowlist if set
        env_allow = set(self.config.get("execution", {}).get("env_allowlist", []))
        env: Optional[Dict[str, str]] = {}
        if env_allow:
            for k in env_allow:
                v = os.environ.get(k)
                if v is not None:
                    if env is not None:
                        env[k] = v
        else:
            env = None  # inherit all for simplicity if not configured

        try:
            proc = subprocess.run(
                full_cmd,
                cwd=str(self.workdir),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=to,
                check=False,
                text=True,
            )
            return {
                "cmd": " ".join(full_cmd),
                "exit_code": proc.returncode,
                "stdout": proc.stdout[-100_000:],  # cap to avoid huge payloads
                "stderr": proc.stderr[-100_000:],
            }
        except subprocess.TimeoutExpired as e:
            return {
                "cmd": " ".join(full_cmd),
                "exit_code": -1,
                "stdout": (e.stdout or "")[-100_000:] if isinstance(e.stdout, str) else "",
                "stderr": f"Timeout after {to}s. {(e.stderr or '')[-100_000:] if isinstance(e.stderr, str) else ''}",
            }