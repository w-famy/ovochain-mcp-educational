# NOTE D'AIDE POUR MCP-OVOCORE

## Rappel rapide des outils MCP disponibles

### Système de fichiers
- `fs_read_file(path)` - Lire un fichier
- `fs_write_file(path, content, create_dirs=true)` - Écrire un fichier (crée les répertoires automatiquement)
- `fs_search(root, query, regex=false, max_results=200)` - Rechercher du texte dans les fichiers
- `fs_find_file(filename, root="", max_results=50)` - Rechercher des fichiers par nom/pattern

### Exécution
- `exec_run(command, args=[], timeout=60)` - Exécuter une commande système
- `exec_run_poetry(command, args=[], cwd="", timeout=60)` - Exécuter via Python venv (pytest, mypy, ruff, python)

### Git
- `git_status()` - État du dépôt
- `git_add(files=[])` - Ajouter des fichiers
- `git_commit(message)` - Créer un commit
- `git_push(branch="", remote="origin")` - Pousser
- `git_pull(branch="", remote="origin")` - Récupérer
- `git_branch_create(name)` - Créer une branche
- `git_checkout(branch, create=false)` - Changer de branche
- `git_log(max_count=10)` - Historique
- `git_diff(target="", cached=false)` - Voir les différences
- `git_merge(branch, no_ff=false)` - Fusionner
- `git_reset(mode="mixed", target="HEAD")` - Reset
- `git_revert(commit)` - Annuler un commit
- `git_stash(action="push", message="")` - Gérer le stash
- `git_tag_create(name, message="")` - Créer un tag

## Points importants
- Le workspace est configuré dans config.yaml
- Les commandes sont sécurisées et limitées
- Les fichiers sont écrits de manière atomique
- Les répertoires sont créés automatiquement avec create_dirs=true
- Utiliser exec_run_poetry pour les commandes Python/pytest/mypy/ruff