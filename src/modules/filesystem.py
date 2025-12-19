from __future__ import annotations
from pathlib import Path
from typing import List, Dict
import re
import fnmatch
from blake3 import blake3

from ..security import SecurityGuard


class FilesystemModule:
    def __init__(self, config: dict, security: SecurityGuard) -> None:
        self.config = config
        self.security = security
        self.workspace_root = Path(config["workspace"]["root"]).resolve()

    def _abs(self, p: str) -> Path:
        # support either "relative/..." or "/relative/..." paths inside workspace
        return self.workspace_root.joinpath(p.lstrip("/")).resolve()

    def read_file(self, rel_path: str) -> str:
        ap = self.security.ensure_readable(self._abs(rel_path))
        if not ap.is_file():
            raise FileNotFoundError(f"Not a file: {ap}")
        data = ap.read_bytes()
        self.security.check_size_limit(data)
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("File is not valid UTF-8 text")

    def write_file(self, rel_path: str, content: str, create_dirs: bool = True) -> Dict[str, str]:
        ap = self._abs(rel_path)
        if create_dirs:
            ap.parent.mkdir(parents=True, exist_ok=True)
        ap = self.security.ensure_writable(ap)
        data = content.encode("utf-8")
        self.security.check_size_limit(data)

        tmp = ap.with_suffix(ap.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(ap)

        h = blake3(data).hexdigest()
        return {"path": rel_path, "hash": h, "bytes": str(len(data))}
        return {"path": rel_path, "hash": h, "bytes": str(len(data))}

    def _is_ignored(self, p: Path) -> bool:
        # ignore directories configured (e.g., .git, .venv, __pycache__)
        parts = set(p.parts)
        return any(name in parts for name in self.security.ignore_dirs)

    # Recherche DANS LE CONTENU (conserve la sémantique existante)
    def search(
        self, rel_root: str, query: str, regex: bool = False, max_results: int = 200
    ) -> List[Dict[str, str]]:
        root = self.security.ensure_readable(self._abs(rel_root))
        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Not a directory: {root}")
        pat = re.compile(query) if regex else None
        results: List[Dict[str, str]] = []
        for p in root.rglob("*"):
            if len(results) >= max_results:
                break
            try:
                if not p.is_file():
                    continue
                if self._is_ignored(p):
                    continue
                # small-text heuristic for speed on shared folders
                data = p.read_bytes()
                if len(data) > 256 * 1024:
                    continue
                text = data.decode("utf-8", errors="ignore")
                hit = pat.search(text) if regex and pat else (query in text)
                if hit:
                    relp = str(p.relative_to(self.workspace_root))
                    results.append({"path": relp})
            except Exception:
                continue
        return results

    # Nouvelle: recherche par CHEMIN/NOM de fichier (pas par contenu)
    def find_file(
        self, filename: str, rel_root: str = "", max_results: int = 50
    ) -> List[Dict[str, str]]:
        """
        filename peut être:
          - exact: "core.proto"
          - glob basename: "*core*.proto"
          - glob chemin relatif: "**/proto/*core*.proto"
        Note: cette fonction matche sur les chemins relatifs au workspace_root.
        """
        root = self.security.ensure_readable(self._abs(rel_root or "."))
        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Not a directory: {root}")

        results: List[Dict[str, str]] = []
        is_glob = any(ch in filename for ch in ["*", "?", "[", "]", "\\[", "\\]"])
        contains_slash = "/" in filename or "\\" in filename

        for p in root.rglob("*"):
            if len(results) >= max_results:
                break
            try:
                if not p.is_file():
                    continue
                if self._is_ignored(p):
                    continue
                relp = p.relative_to(self.workspace_root).as_posix()
                name = p.name
                ok = False
                if is_glob:
                    # si motif contient un slash, matcher sur le relpath; sinon sur le basename
                    if contains_slash:
                        ok = fnmatch.fnmatch(relp, filename)
                    else:
                        ok = fnmatch.fnmatch(name, filename)
                else:
                    # match exact sur le basename
                    ok = name == filename
                if ok:
                    results.append({"path": relp})
            except Exception:
                continue
        return results
