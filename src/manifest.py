from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .config import AppState


def get_manifest(state: AppState) -> dict:
    base_docs = "/mcp/docs"
    manifest = {
        "name": "mcp_ovocore_test",
        "version": "0.2.0",
        "description": "Local FastMCP PoC for OVOCHAIN development support",
        "endpoints": {
            "root_get": {"method": "GET", "path": "/"},
            "root_post": {"method": "POST", "path": "/"},
            "health": {"method": "GET", "path": "/health"},
            "fs_read": {"method": "POST", "path": "/fs/read"},
            "fs_write": {"method": "POST", "path": "/fs/write"},
            "fs_search": {"method": "POST", "path": "/fs/search"},
            "fs_find": {"method": "POST", "path": "/fs/find"},
            "exec_run": {"method": "POST", "path": "/exec/run"},
            "manifest": {"method": "GET", "path": "/mcp/manifest"},
            "docs": {"method": "GET", "path": base_docs},
            "initialize": {"method": "POST", "path": "/mcp/initialize"},
            "events": {"method": "GET", "path": "/mcp/events"},
            "rpc": {"method": "POST", "path": "/rpc"},
            "manifest_well_known": {
                "method": "GET",
                "path": "/.well-known/mcp/manifest",
            },
            "git_status": {"method": "POST", "path": "/git/status"},
            "git_add": {"method": "POST", "path": "/git/add"},
            "git_commit": {"method": "POST", "path": "/git/commit"},
            "git_push": {"method": "POST", "path": "/git/push"},
            "git_pull": {"method": "POST", "path": "/git/pull"},
            "git_log": {"method": "POST", "path": "/git/log"},
            "git_branch_list": {"method": "POST", "path": "/git/branch/list"},
            "git_branch_create": {"method": "POST", "path": "/git/branch/create"},
            "git_branch_delete": {"method": "POST", "path": "/git/branch/delete"},
            "git_checkout": {"method": "POST", "path": "/git/checkout"},
            "git_diff": {"method": "POST", "path": "/git/diff"},
            "git_merge": {"method": "POST", "path": "/git/merge"},
            "git_stash": {"method": "POST", "path": "/git/stash"},
            "git_remote_list": {"method": "POST", "path": "/git/remote/list"},
            "git_tag_list": {"method": "POST", "path": "/git/tag/list"},
            "git_tag_create": {"method": "POST", "path": "/git/tag/create"},
            "git_reset": {"method": "POST", "path": "/git/reset"},
            "git_revert": {"method": "POST", "path": "/git/revert"},
        },
        "modules": [
            {
                "name": "filesystem",
                "operations": [
                    {
                        "name": "read_file",
                        "http": {"method": "POST", "path": "/fs/read"},
                        "request_schema": {"path": "str"},
                        "response_schema": {"path": "str", "content": "str"},
                        "notes": "Lit un fichier texte UTF-8 dans le workspace",
                    },
                    {
                        "name": "write_file",
                        "http": {"method": "POST", "path": "/fs/write"},
                        "request_schema": {
                            "path": "str",
                            "content": "str",
                            "create_dirs": "bool?",
                        },
                        "response_schema": {
                            "path": "str",
                            "hash": "hex-str",
                            "bytes": "str",
                        },
                        "notes": "Écriture atomique avec hash BLAKE3.",
                    },
                    {
                        "name": "search",
                        "http": {"method": "POST", "path": "/fs/search"},
                        "request_schema": {
                            "root": "str",
                            "query": "str",
                            "regex": "bool?",
                            "max_results": "int?",
                        },
                        "response_schema": {"results": "List[{path:str}]"},
                        "notes": "Recherche dans le contenu des petits fichiers texte.",
                    },
                    {
                        "name": "find_file",
                        "http": {"method": "POST", "path": "/fs/find"},
                        "request_schema": {
                            "filename": "str",
                            "root": "str?",
                            "max_results": "int?",
                        },
                        "response_schema": {"results": "List[{path:str}]"},
                        "notes": (
                            "Recherche de fichier par nom ou pattern glob."
                            " Exemple: 'core.proto' ou '*core*.proto'."
                        ),
                    },
                ],
            },
            {
                "name": "execution",
                "operations": [
                    {
                        "name": "run",
                        "http": {"method": "POST", "path": "/exec/run"},
                        "request_schema": {
                            "command": "str",
                            "args": "list[str]?",
                            "timeout": "int?",
                        },
                        "response_schema": {
                            "cmd": "str",
                            "exit_code": "int",
                            "stdout": "str",
                            "stderr": "str",
                        },
                        "notes": "Exécute une commande autorisée dans le workspace.",
                    }
                ],
            },
            {
                "name": "git",
                "operations": [
                    {
                        "name": "status",
                        "http": {"method": "POST", "path": "/git/status"},
                        "request_schema": {},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Vérifie l'état du dépôt git",
                    },
                    {
                        "name": "add",
                        "http": {"method": "POST", "path": "/git/add"},
                        "request_schema": {"files": "list[str]?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Ajoute des fichiers à la staging area",
                    },
                    {
                        "name": "commit",
                        "http": {"method": "POST", "path": "/git/commit"},
                        "request_schema": {"message": "str"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Crée un commit avec message",
                    },
                    {
                        "name": "push",
                        "http": {"method": "POST", "path": "/git/push"},
                        "request_schema": {"remote": "str?", "branch": "str?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Pousse les commits vers le dépôt distant",
                    },
                    {
                        "name": "pull",
                        "http": {"method": "POST", "path": "/git/pull"},
                        "request_schema": {"remote": "str?", "branch": "str?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Récupère les changements distants",
                    },
                    {
                        "name": "log",
                        "http": {"method": "POST", "path": "/git/log"},
                        "request_schema": {"max_count": "int?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Affiche l'historique des commits",
                    },
                    {
                        "name": "branch_list",
                        "http": {"method": "POST", "path": "/git/branch/list"},
                        "request_schema": {},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Liste toutes les branches",
                    },
                    {
                        "name": "branch_create",
                        "http": {"method": "POST", "path": "/git/branch/create"},
                        "request_schema": {"name": "str"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Crée une nouvelle branche",
                    },
                    {
                        "name": "branch_delete",
                        "http": {"method": "POST", "path": "/git/branch/delete"},
                        "request_schema": {"name": "str", "force": "bool?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Supprime une branche",
                    },
                    {
                        "name": "checkout",
                        "http": {"method": "POST", "path": "/git/checkout"},
                        "request_schema": {"branch": "str", "create": "bool?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Change de branche",
                    },
                    {
                        "name": "diff",
                        "http": {"method": "POST", "path": "/git/diff"},
                        "request_schema": {"target": "str?", "cached": "bool?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Montre les différences",
                    },
                    {
                        "name": "merge",
                        "http": {"method": "POST", "path": "/git/merge"},
                        "request_schema": {"branch": "str", "no_ff": "bool?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Fusionne deux branches",
                    },
                    {
                        "name": "stash",
                        "http": {"method": "POST", "path": "/git/stash"},
                        "request_schema": {"action": "str?", "message": "str?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Gère le stash Git (push/pop/list).",
                    },
                    {
                        "name": "remote_list",
                        "http": {"method": "POST", "path": "/git/remote/list"},
                        "request_schema": {},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Liste les dépôts distants",
                    },
                    {
                        "name": "tag_list",
                        "http": {"method": "POST", "path": "/git/tag/list"},
                        "request_schema": {},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Liste les tags",
                    },
                    {
                        "name": "tag_create",
                        "http": {"method": "POST", "path": "/git/tag/create"},
                        "request_schema": {"name": "str", "message": "str?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Crée un tag annoté",
                    },
                    {
                        "name": "reset",
                        "http": {"method": "POST", "path": "/git/reset"},
                        "request_schema": {"mode": "str?", "target": "str?"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Annule des changements (reset).",
                    },
                    {
                        "name": "revert",
                        "http": {"method": "POST", "path": "/git/revert"},
                        "request_schema": {"commit": "str"},
                        "response_schema": {"success": "bool", "output": "str", "error": "str", "exit_code": "int"},
                        "notes": "Annule un commit spécifique",
                    },
                ],
            },
        ],
        "documentation": {
            "overview": base_docs,
            "documentation_url": base_docs,
            "logseq_guidelines": state.config.get("logseq", {}).get("guidelines_pages", []),
        },
        "security": {
            "workspace_root": str(state.security.workspace_root),
            "restrict_to_workspace": state.security.restrict_to_workspace,
            "ignore_dirs": list(state.security.ignore_dirs),
            "max_file_size_bytes": state.security.max_file_size,
        },
    }
    return manifest


def list_tools() -> list[dict]:
    return [
        {
            "name": "fs_read_file",
            "description": "Lire un fichier texte UTF-8 du workspace",
            "inputSchema": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
        {
            "name": "fs_write_file",
            "description": "Écrire un fichier texte UTF-8 de manière atomique",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "create_dirs": {"type": "boolean"},
                },
                "required": ["path", "content"],
            },
        },
        {
            "name": "fs_search",
            "description": "Recherche de texte dans de petits fichiers texte",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "root": {"type": "string"},
                    "query": {"type": "string"},
                    "regex": {"type": "boolean"},
                    "max_results": {"type": "integer"},
                },
                "required": ["root", "query"],
            },
        },
        {
            "name": "fs_find_file",
            "description": (
                "Recherche de fichier par nom ou pattern glob dans le workspace. "
                "Ex: 'core.proto' ou '*core*.proto'."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Nom du fichier ou motif glob à rechercher",
                    },
                    "root": {
                        "type": "string",
                        "description": "Répertoire de départ (facultatif)",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Nombre max de résultats (défaut: 50)",
                    },
                },
                "required": ["filename"],
            },
        },
        {
            "name": "exec_run",
            "description": "Exécuter une commande autorisée dans le workspace (module legacy)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "args": {"type": "array", "items": {"type": "string"}},
                    "timeout": {"type": "integer"},
                },
                "required": ["command"],
            },
        },
        {
            "name": "exec_run_poetry",
            "description": "Exécuter via l'interpréteur Python du venv (pytest/mypy/ruff/python)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "args": {"type": "array", "items": {"type": "string"}},
                    "cwd": {"type": "string"},
                    "timeout": {"type": "integer"},
                    "max_stdout_bytes": {"type": "integer"},
                    "max_stderr_bytes": {"type": "integer"},
                },
                "required": ["command"],
            },
        },
        {
            "name": "git_status",
            "description": "Vérifier l'état du dépôt git",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "git_add",
            "description": "Ajouter des fichiers à la staging area",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "files": {"type": "array", "items": {"type": "string"}},
                },
                "required": [],
            },
        },
        {
            "name": "git_commit",
            "description": "Créer un commit avec message",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                },
                "required": ["message"],
            },
        },
        {
            "name": "git_push",
            "description": "Pousser les commits vers le dépôt distant",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "remote": {"type": "string"},
                    "branch": {"type": "string"},
                },
                "required": [],
            },
        },
        {
            "name": "git_pull",
            "description": "Récupérer les changements distants",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "remote": {"type": "string"},
                    "branch": {"type": "string"},
                },
                "required": [],
            },
        },
        {
            "name": "git_log",
            "description": "Afficher l'historique des commits",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "max_count": {"type": "integer"},
                },
                "required": [],
            },
        },
        {
            "name": "git_branch_list",
            "description": "Lister toutes les branches",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "git_branch_create",
            "description": "Créer une nouvelle branche",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                },
                "required": ["name"],
            },
        },
        {
            "name": "git_branch_delete",
            "description": "Supprimer une branche",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "force": {"type": "boolean"},
                },
                "required": ["name"],
            },
        },
        {
            "name": "git_checkout",
            "description": "Changer de branche",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "branch": {"type": "string"},
                    "create": {"type": "boolean"},
                },
                "required": ["branch"],
            },
        },
        {
            "name": "git_diff",
            "description": "Montrer les différences",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "target": {"type": "string"},
                    "cached": {"type": "boolean"},
                },
                "required": [],
            },
        },
        {
            "name": "git_merge",
            "description": "Fusionner deux branches",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "branch": {"type": "string"},
                    "no_ff": {"type": "boolean"},
                },
                "required": ["branch"],
            },
        },
        {
            "name": "git_stash",
            "description": "Gérer le stash Git (push/pop/list)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "action": {"type": "string"},
                    "message": {"type": "string"},
                },
                "required": [],
            },
        },
        {
            "name": "git_remote_list",
            "description": "Lister les dépôts distants",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "git_tag_list",
            "description": "Lister les tags",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "git_tag_create",
            "description": "Créer un tag annoté",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "message": {"type": "string"},
                },
                "required": ["name"],
            },
        },
        {
            "name": "git_reset",
            "description": "Annuler des changements (reset)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "mode": {"type": "string"},
                    "target": {"type": "string"},
                },
                "required": [],
            },
        },
        {
            "name": "git_revert",
            "description": "Annuler un commit spécifique",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "commit": {"type": "string"},
                },
                "required": ["commit"],
            },
        },
    ]
