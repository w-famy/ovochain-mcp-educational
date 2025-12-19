from __future__ import annotations

import logging
from pathlib import Path

import yaml

from .execute import ExecConfig
from .modules.execution import ExecutionModule
from .modules.filesystem import FilesystemModule
from .modules.git import GitModule
from .security import SecurityGuard

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config.yaml"


class AppState:
    def __init__(self) -> None:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f) or {}

        self.security = SecurityGuard(self.config)
        self.fs = FilesystemModule(self.config, self.security)
        self.exec = ExecutionModule(self.config, self.security)
        self.git = GitModule(self.config, self.security)

        exec_section = self.config.get("execution", {}) or {}

        exec_timeout = int(exec_section.get("timeout", 60))
        exec_workdir = exec_section.get("workdir", str(self.security.workspace_root))
        exec_max_stdout = int(exec_section.get("max_stdout_bytes", 262_144))
        exec_max_stderr = int(exec_section.get("max_stderr_bytes", 131_072))
        exec_venv_python = exec_section.get("venv_python")
        exec_env_allowlist = exec_section.get("env_allowlist", [])
        exec_presets = exec_section.get("presets", {})
        exec_default_tests_path = exec_section.get("default_tests_path")

        log_level = exec_section.get("log_level")
        if log_level:
            try:
                logging.getLogger().setLevel(getattr(logging, log_level.upper()))
            except Exception:
                pass

        self.exec_cfg = ExecConfig(
            working_dir=exec_workdir,
            timeout_sec=exec_timeout,
            max_stdout_bytes=exec_max_stdout,
            max_stderr_bytes=exec_max_stderr,
            venv_python=exec_venv_python,
            env_allowlist=exec_env_allowlist,
            presets=exec_presets,
            default_tests_path=exec_default_tests_path,
        )

        self.allowed_commands = set(exec_section.get("allowed_commands", []))


_app_state: AppState | None = None


def get_app_state() -> AppState:
    global _app_state
    if _app_state is None:
        _app_state = AppState()
    return _app_state
