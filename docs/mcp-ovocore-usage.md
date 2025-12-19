# Documentation d'utilisation de MCP-OVOCORE

## Présentation

MCP-OVOCORE est un serveur MCP (Model Context Protocol) qui permet de piloter un serveur distant à distance sans avoir besoin d'accéder directement au code interne. Il expose des outils sécurisés pour interagir avec le système de fichiers, exécuter des commandes et gérer des dépôts Git.

## Configuration

### Configuration DeepAgent

```json
{
    "workbench.colorTheme": "Abacus Dark",
    "mcp": {
        "servers": {
            "mcp_ovocore_test": {
                "url": "http://localhost:8000/"
            }
        }
    },
    "workbench.statusBar.visible": false
}
```

### Configuration du serveur

Le serveur utilise un fichier `config.yaml` qui définit :
- **Workspace**: Répertoires de travail autorisés
- **Git**: Configuration du dépôt Git
- **Execution**: Commandes autorisées et limites de sécurité
- **Security**: Chemins interdits et restrictions
- **Code Analysis**: Patterns de détection automatique

## Outils disponibles

### Système de fichiers

#### `fs_read_file`
Lit le contenu d'un fichier texte UTF-8.

**Paramètres:**
- `path` (string): Chemin du fichier à lire

**Exemple cURL:**
```bash
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"fs_read_file","arguments":{"path":"README.md"}}}' | jq
```

#### `fs_write_file`
Écrit un fichier texte UTF-8 de manière atomique.

**Paramètres:**
- `path` (string): Chemin du fichier à écrire
- `content` (string): Contenu du fichier
- `create_dirs` (bool, optionnel): Crée les répertoires parents si nécessaire

**Exemple cURL:**
```bash
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"fs_write_file","arguments":{"path":"tmp/test.txt","content":"hello","create_dirs":true}}}' | jq
```

#### `fs_search`
Recherche du texte dans de petits fichiers texte.

**Paramètres:**
- `root` (string): Répertoire de départ
- `query` (string): Texte à rechercher
- `regex` (bool, optionnel): Utiliser une expression régulière
- `max_results` (int, optionnel): Nombre maximum de résultats

**Exemple cURL:**
```bash
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":12,"method":"tools/call","params":{"name":"fs_search","arguments":{"root":".","query":"pytest"}}}' | jq
```

#### `fs_find_file`
Recherche de fichiers par nom ou pattern glob.

**Paramètres:**
- `filename` (string): Nom du fichier ou motif glob à rechercher
- `root` (string, optionnel): Répertoire de départ
- `max_results` (int, optionnel): Nombre maximum de résultats

**Exemple cURL:**
```bash
# Rechercher tous les .proto
curl -s -X POST 'http://localhost:8000/fs/find' \
  -H 'Content-Type: application/json' \
  -d '{"filename":"*.proto"}' | jq

# Rechercher tout ce qui contient "core" dans le nom
curl -s -X POST 'http://localhost:8000/fs/find' \
  -H 'Content-Type: application/json' \
  -d '{"filename":"*core*"}' | jq
```

### Exécution de commandes

#### `exec_run`
Exécute une commande autorisée dans le workspace.

**Paramètres:**
- `command` (string): Commande à exécuter
- `args` (array, optionnel): Arguments de la commande
- `timeout` (int, optionnel): Timeout en secondes

#### `exec_run_poetry`
Exécute une commande via l'interpréteur Python du venv (pytest/mypy/ruff/python).

**Paramètres:**
- `command` (string): Commande à exécuter
- `args` (array, optionnel): Arguments de la commande
- `cwd` (string, optionnel): Répertoire de travail
- `max_stdout_bytes` (int, optionnel): Limite de sortie stdout
- `max_stderr_bytes` (int, optionnel): Limite de sortie stderr
- `timeout` (int, optionnel): Timeout en secondes

**Exemple cURL:**
```bash
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":13,"method":"tools/call","params":{"name":"exec_run_poetry","arguments":{"command":"pytest"}}}' | jq
```

### Gestion Git

#### `git_add`
Ajoute des fichiers à la staging area.

**Paramètres:**
- `files` (array): Liste des fichiers à ajouter

#### `git_branch_create`
Crée une nouvelle branche.

**Paramètres:**
- `name` (string): Nom de la branche

#### `git_checkout`
Change de branche.

**Paramètres:**
- `branch` (string): Nom de la branche
- `create` (bool, optionnel): Crée la branche si elle n'existe pas

#### `git_commit`
Crée un commit avec message.

**Paramètres:**
- `message` (string): Message du commit

#### `git_status`
Vérifie l'état du dépôt git.

#### `git_push`
Pousse les commits vers le dépôt distant.

**Paramètres:**
- `branch` (string, optionnel): Branche à pousser
- `remote` (string, optionnel): Distant à utiliser

#### `git_pull`
Récupère les changements distants.

**Paramètres:**
- `branch` (string, optionnel): Branche à récupérer
- `remote` (string, optionnel): Distant à utiliser

## Sécurité

### Restrictions
- **Workspace limité**: Toutes les opérations sont confinées au workspace configuré
- **Chemins interdits**: Accès bloqué aux répertoires sensibles (.ssh, /etc, .gnupg, etc.)
- **Commandes autorisées**: Seules les commandes whitelisted peuvent être exécutées
- **Taille de fichier limite**: Maximum 5MB par fichier
- **Timeout**: 60 secondes par défaut pour les exécutions

### Commandes autorisées
- `pytest`
- `mypy`
- `ruff`
- `python`
- `git`

## Architecture

Le serveur est basé sur FastAPI et expose deux types d'endpoints :

1. **Endpoints REST** (`/fs/*`, `/git/*`, `/exec/*`) pour les opérations directes
2. **Endpoint RPC** (`/rpc`) pour la compatibilité MCP standard

### Structure des routes
- `/fs/*`: Opérations sur le système de fichiers
- `/git/*`: Opérations Git
- `/exec/*`: Exécution de commandes
- `/rpc`: Interface JSON-RPC pour les clients MCP

## Cas d'usage typiques

### 1. Développement distant
```bash
# Lire un fichier de configuration
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"fs_read_file","arguments":{"path":"config.yaml"}}}' | jq

# Exécuter les tests
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"exec_run_poetry","arguments":{"command":"pytest"}}}' | jq
```

### 2. Recherche de code
```bash
# Rechercher tous les fichiers Python
curl -s -X POST 'http://localhost:8000/fs/find' \
  -H 'Content-Type: application/json' \
  -d '{"filename":"*.py"}' | jq

# Rechercher du contenu spécifique
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"fs_search","arguments":{"root":".","query":"FastMCP"}}}' | jq
```

### 3. Gestion de projet
```bash
# Créer une branche de fonctionnalité
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"git_branch_create","arguments":{"name":"feature/new-feature"}}}' | jq

# Ajouter et committer les changements
curl -s -X POST http://localhost:8000/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"git_add","arguments":{"files":["."],"message":"Add new feature"}}}' | jq
```

## Conclusion

MCP-OVOCORE fournit une interface sécurisée et complète pour piloter un serveur de développement à distance. Il combine la flexibilité de FastAPI avec la standardisation du protocole MCP, tout en maintenant des garde-fous de sécurité robustes.

L'architecture modulaire permet d'étendre facilement les fonctionnalités et l'intégration avec les clients MCP standards en fait un outil idéal pour l'IA-assisted development à distance.