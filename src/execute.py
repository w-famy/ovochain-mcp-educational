from __future__ import annotations

import logging
import os
import time
import subprocess
from typing import Optional, List, Dict

logger = logging.getLogger("exec")


class ExecConfig:
    def __init__(
        self,
        working_dir: str,
        timeout_sec: int = 60,
        max_stdout_bytes: int = 262_144,
        max_stderr_bytes: int = 131_072,
        venv_python: Optional[str] = None,
        env_allowlist: Optional[List[str]] = None,
        presets: Optional[Dict[str, List[str]]] = None,
        default_tests_path: Optional[str] = None,
    ) -> None:
        self.working_dir = working_dir
        self.timeout_sec = int(timeout_sec)
        self.max_stdout_bytes = int(max_stdout_bytes)
        self.max_stderr_bytes = int(max_stderr_bytes)
        self.venv_python = (
            venv_python  # ex: /path/to/.venv/bin/python
        )
        self.env_allowlist = env_allowlist or []
        self.presets = presets or {}
        self.default_tests_path = default_tests_path

    def build_env(self) -> Dict[str, str]:
        base_env = os.environ.copy()
        if not self.env_allowlist:
            return base_env
        return {k: v for k, v in base_env.items() if k in self.env_allowlist}


DISALLOWED = {"pip", "pip3"}  # on évite toute gestion de deps via pip côté agent


def _apply_presets_and_defaults(
    command: str,
    args: Optional[List[str]],
    exec_config: ExecConfig,
) -> List[str]:
    # commence par les args fournis
    argv_args: List[str] = list(args) if args else []

    # Applique presets si aucun arg fourni
    if not argv_args:
        preset = exec_config.presets.get(command)
        if preset:
            argv_args = list(preset)

    # Cas pytest: si toujours aucun arg et qu’un chemin par défaut est défini
    if command == "pytest":
        if not argv_args and exec_config.default_tests_path:
            # Conserver flags de base si pas déjà dans presets
            if not exec_config.presets.get("pytest"):
                argv_args = ["-q", "-r", "a", exec_config.default_tests_path]
            else:
                argv_args = [*argv_args, exec_config.default_tests_path]
        elif not argv_args:
            # au minimum un peu de compacité/visibilité
            argv_args = ["-q", "-r", "a"]

    return argv_args


def _build_argv(command: str, args: Optional[List[str]], exec_config: ExecConfig) -> List[str]:
    """
    Priorité:
      1) Si venv_python est défini: exécuter via <venv_python> -m <module> (pytest/mypy/ruff) ou direct (python)
      2) Sinon: fallback "poetry run ..." (utile si tu veux garder la compat)
    """
    if command in DISALLOWED:
        raise ValueError("Using pip is disabled; manage dependencies with Poetry in your shell.")

    argv_args = _apply_presets_and_defaults(command, args, exec_config)

    venv_python = exec_config.venv_python
    if venv_python:
        if command == "pytest":
            return [venv_python, "-m", "pytest", *argv_args]
        if command == "mypy":
            return [venv_python, "-m", "mypy", *argv_args]
        if command == "ruff":
            return [venv_python, "-m", "ruff", *argv_args]
        if command in ("python", "python3"):
            # Permet python script.py ou -m module
            return [venv_python, *argv_args]
        # Générique: tenter en tant que module
        return [venv_python, "-m", command, *argv_args]

    # Fallback Poetry
    if command == "pytest":
        return ["poetry", "run", "pytest", *argv_args]
    if command == "mypy":
        return ["poetry", "run", "mypy", *argv_args]
    if command == "ruff":
        return ["poetry", "run", "ruff", *argv_args]
    if command in ("python", "python3"):
        return ["poetry", "run", "python", *argv_args]
    if command == "poetry":
        return ["poetry", *argv_args]
    return ["poetry", "run", command, *argv_args]


def _resolve_cwd(base_working_dir: str, cwd: Optional[str]) -> str:
    if not cwd:
        return base_working_dir
    if os.path.isabs(cwd):
        return cwd
    return os.path.normpath(os.path.join(base_working_dir, cwd))


def run_task(
    command: str,
    args: Optional[List[str]] = None,
    cwd: Optional[str] = None,
    timeout_sec: Optional[int] = None,
    max_stdout_bytes: Optional[int] = None,
    max_stderr_bytes: Optional[int] = None,
    exec_config: Optional[ExecConfig] = None,
) -> Dict:
    if exec_config is None:
        raise ValueError("exec_config is required for run_task")

    argv = _build_argv(command, args, exec_config)
    workdir = _resolve_cwd(exec_config.working_dir, cwd)

    tmo = int(timeout_sec if timeout_sec is not None else exec_config.timeout_sec)
    max_out = int(
        max_stdout_bytes if max_stdout_bytes is not None else exec_config.max_stdout_bytes
    )
    max_err = int(
        max_stderr_bytes if max_stderr_bytes is not None else exec_config.max_stderr_bytes
    )

    logger.debug("cwd=%s argv=%s", workdir, argv)

    start = time.time()
    proc = subprocess.Popen(
        argv,
        cwd=workdir,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=False,  # bytes pour troncature précise
        env=exec_config.build_env(),
    )

    timed_out = False
    try:
        stdout, stderr = proc.communicate(timeout=tmo)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            stdout, stderr = proc.communicate(timeout=5)
        except Exception:
            stdout, stderr = b"", b""
        timed_out = True

    duration_ms = int((time.time() - start) * 1000)
    rc = proc.returncode if proc.returncode is not None else -1

    trunc_out = False
    trunc_err = False
    if stdout and len(stdout) > max_out:
        stdout = stdout[:max_out]
        trunc_out = True
    if stderr and len(stderr) > max_err:
        stderr = stderr[:max_err]
        trunc_err = True

    out_text = (stdout or b"").decode("utf-8", errors="replace")
    err_text = (stderr or b"").decode("utf-8", errors="replace")

    return {
        "exit_code": rc,
        "timed_out": timed_out,
        "stdout": out_text,
        "stderr": err_text,
        "truncated": {"stdout": trunc_out, "stderr": trunc_err},
        "duration_ms": duration_ms,
    }
