from __future__ import annotations
import logging
import os
from pathlib import Path
from typing import Set

logger = logging.getLogger("security")

class SecurityGuard:
    def __init__(self, config: dict) -> None:
        self.workspace_root = Path(config["workspace"]["root"]).resolve()
        sec = config.get("security", {}) or {}
        
        # Chemins explicitement interdits (ex: /etc, /usr)
        self.deny_paths = [Path(p).expanduser().resolve() for p in sec.get("deny_paths", [])]
        
        self.max_file_size = int(sec.get("max_file_size_mb", 5)) * 1024 * 1024
        self.follow_symlinks = bool(sec.get("follow_symlinks", False))
        self.restrict_to_workspace = bool(sec.get("restrict_to_workspace", True))
        
        # Liste noire de fichiers/dossiers sensibles (relatifs ou absolus)
        # Par défaut, on protège toujours les secrets classiques
        self.sensitive_patterns: Set[str] = set(sec.get("sensitive_patterns", [])) | {
            ".env", ".env.*",  # Variables d'env
            "*.pem", "*.key", "id_rsa*",  # Clés SSH/TLS
            ".git/*",  # Meta-données Git (sauf via module git)
            "config.yaml", "pyproject.toml"  # Config du serveur lui-même
        }
        
        self.ignore_dirs = set(sec.get("ignore_dirs", [".git", "__pycache__", "venv", ".venv", "node_modules"]))
        
        if not self.workspace_root.exists():
            logger.warning(f"Workspace root {self.workspace_root} does not exist. Creating it.")
            self.workspace_root.mkdir(parents=True, exist_ok=True)

    def _check_sensitive(self, path: Path) -> None:
        """Vérifie si le fichier n'est pas dans la liste des patterns sensibles."""
        name = path.name
        for pattern in self.sensitive_patterns:
            # Simple fnmatch-like check could be added if needed, 
            # here we do basic exact match or prefix check for safety
            import fnmatch
            if fnmatch.fnmatch(name, pattern):
                logger.warning(f"Access denied to sensitive file pattern: {path}")
                raise PermissionError(f"Access to sensitive file '{name}' is forbidden.")

    def ensure_in_workspace(self, path: Path) -> Path:
        """
        Garantit que le chemin final pointe bien à l'intérieur du workspace.
        Résout les liens symboliques si configuré, sinon vérifie le chemin lexical.
        """
        # 1. Expand user (~)
        p = Path(os.path.expanduser(str(path)))

        # 2. Resolve path (absolutisation + resolution symlinks si existants)
        try:
            if self.follow_symlinks:
                resolved = p.resolve()
            else:
                # Si on ne suit pas les symlinks, on veut le chemin absolu mais 
                # sans résoudre le lien final s'il pointe dehors.
                # Cependant, resolve() le fait par défaut.
                # Pour une sécu stricte : on résout tout et on vérifie la destination.
                resolved = p.resolve()
        except Exception:
            # Si le fichier n'existe pas encore (cas write), resolve() fonctionne sur le parent
            resolved = p.absolute()

        # 3. Vérification du confinement
        if self.restrict_to_workspace:
            # Utilisation de is_relative_to (Python 3.9+) pour une vérification robuste
            if not resolved.is_relative_to(self.workspace_root):
                logger.error(f"Security Alert: Path traversal attempt: {resolved}")
                raise PermissionError(f"Access denied: Path escapes workspace root ({self.workspace_root})")

        # 4. Vérification des chemins explicitement interdits
        for denied in self.deny_paths:
            if resolved.is_relative_to(denied):
                logger.error(f"Security Alert: Access to denied path: {resolved}")
                raise PermissionError("Access denied: Path is in deny_list")

        # 5. Vérification des fichiers sensibles
        self._check_sensitive(resolved)

        return resolved

    def ensure_writable(self, path: Path) -> Path:
        p = self.ensure_in_workspace(path)
        # Check supplémentaire : on n'écrit pas à la racine si bloqué (optionnel)
        return p

    def ensure_readable(self, path: Path) -> Path:
        return self.ensure_in_workspace(path)

    def check_size_limit(self, data: bytes) -> None:
        if len(data) > self.max_file_size:
            raise PermissionError(f"Payload size ({len(data)} bytes) exceeds limit ({self.max_file_size} bytes)")
