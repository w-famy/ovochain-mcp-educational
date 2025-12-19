import subprocess
from typing import Dict, Any, Optional, List

class GitModule:
    def __init__(self, config: dict, security: Any) -> None:
        self.config = config
        self.security = security
        self.workspace_root = security.workspace_root
    
    def _run_git_command(self, args: List[str], cwd: Optional[str] = None) -> Dict[str, Any]:
        """Exécute une commande git et retourne le résultat structuré"""
        try:
            cmd = ["git"] + args
            result = subprocess.run(
                cmd,
                cwd=cwd or self.workspace_root,
                capture_output=True,
                text=True,
                check=False
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout.strip(),
                "error": result.stderr.strip(),
                "exit_code": result.returncode
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "exit_code": -1
            }
    
    def status(self) -> Dict[str, Any]:
        return self._run_git_command(["status", "--porcelain"])
    
    def add(self, files: Optional[List[str]] = None) -> Dict[str, Any]:
        if files:
            return self._run_git_command(["add"] + files)
        else:
            return self._run_git_command(["add", "."])
    
    def commit(self, message: str) -> Dict[str, Any]:
        return self._run_git_command(["commit", "-m", message])
    
    def push(self, remote: str = "origin", branch: Optional[str] = None) -> Dict[str, Any]:
        args = ["push", remote]
        if branch:
            args.append(branch)
        return self._run_git_command(args)
    
    def pull(self, remote: str = "origin", branch: Optional[str] = None) -> Dict[str, Any]:
        args = ["pull", remote]
        if branch:
            args.append(branch)
        return self._run_git_command(args)
    
    def log(self, max_count: int = 10) -> Dict[str, Any]:
        return self._run_git_command(["log", f"-{max_count}", "--oneline"])
    
    def branch_list(self) -> Dict[str, Any]:
        return self._run_git_command(["branch", "-a"])
    
    def branch_create(self, name: str) -> Dict[str, Any]:
        return self._run_git_command(["branch", name])

    def branch_delete(self, name: str, force: bool = False) -> Dict[str, Any]:
        flag = "-D" if force else "-d"
        return self._run_git_command(["branch", flag, name])
    
    def checkout(self, branch: str, create: bool = False) -> Dict[str, Any]:
        args = ["checkout"]
        if create:
            args.append("-b")
        args.append(branch)
        return self._run_git_command(args)
    
    def diff(self, target: Optional[str] = None, cached: bool = False) -> Dict[str, Any]:
        args = ["diff"]
        if cached:
            args.append("--cached")
        if target:
            args.append(target)
        return self._run_git_command(args)

    def merge(self, branch: str, no_ff: bool = False) -> Dict[str, Any]:
        args = ["merge"]
        if no_ff:
            args.append("--no-ff")
        args.append(branch)
        return self._run_git_command(args)

    def stash(self, action: str = "push", message: Optional[str] = None) -> Dict[str, Any]:
        args = ["stash", action]
        if action == "push" and message:
            args.extend(["-m", message])
        return self._run_git_command(args)

    def remote_list(self) -> Dict[str, Any]:
        return self._run_git_command(["remote", "-v"])

    def tag_list(self) -> Dict[str, Any]:
        return self._run_git_command(["tag"])

    def tag_create(self, name: str, message: Optional[str] = None) -> Dict[str, Any]:
        args = ["tag", name]
        if message:
            args.extend(["-m", message])
        return self._run_git_command(args)

    def reset(self, mode: str = "mixed", target: str = "HEAD") -> Dict[str, Any]:
        return self._run_git_command(["reset", f"--{mode}", target])

    def revert(self, commit: str) -> Dict[str, Any]:
        return self._run_git_command(["revert", "--no-edit", commit])