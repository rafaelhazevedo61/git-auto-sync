"""Read-only Git inspection. Automatic pull is intentionally a later milestone."""
import shutil
import subprocess
from pathlib import Path


def git_installed() -> bool:
    return shutil.which("git") is not None


def _git(folder: str, *args: str) -> str:
    command = ["git", "-C", folder, *args]
    completed = subprocess.run(
        command, text=True, capture_output=True, check=False, timeout=15,
        encoding="utf-8", errors="replace",
    )
    if completed.returncode != 0:
        raise ValueError(completed.stderr.strip() or "Falha ao executar Git.")
    return completed.stdout.strip()


def inspect_repository(path: str) -> dict[str, str | bool]:
    folder = Path(path).expanduser().resolve()
    if not folder.is_dir():
        raise ValueError("Diretório não encontrado.")
    root = Path(_git(str(folder), "rev-parse", "--show-toplevel")).resolve()
    if root != folder:
        raise ValueError("Selecione a pasta raiz do repositório Git.")
    current = _git(str(folder), "branch", "--show-current")
    dirty = bool(_git(str(folder), "status", "--porcelain"))
    return {"branch": current or "(detached HEAD)", "dirty": dirty}
