"""Read-only Git inspection. Automatic pull is intentionally a later milestone."""
import os
import shutil
import subprocess
from pathlib import Path


def git_installed() -> bool:
    return shutil.which("git") is not None


def _git(folder: str, *args: str) -> str:
    command = ["git", "-C", folder, *args]
    try:
        completed = subprocess.run(
        command, text=True, capture_output=True, check=False, timeout=30,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "Never"},
        encoding="utf-8", errors="replace",
    )
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Tempo limite do Git excedido.") from exc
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


def remote_status(path: str, branch: str) -> str:
    info = inspect_repository(path)
    _git(path, "check-ref-format", "refs/heads/" + branch)
    if info["branch"] != branch:
        return "Branch diferente: " + str(info["branch"])
    # Fetch only the configured branch; never update the checked-out branch.
    remote_ref = "refs/remotes/origin/" + branch
    _git(path, "fetch", "--no-tags", "--no-recurse-submodules", "--no-auto-maintenance",
         "origin", "+refs/heads/" + branch + ":" + remote_ref)
    ahead, behind = map(int, _git(path, "rev-list", "--left-right", "--count",
                                  "HEAD..." + remote_ref).split())
    state = (f"Divergente: {ahead} local(is), {behind} remoto(s)" if ahead and behind
             else f"{behind} commit(s) pendente(s)" if behind
             else f"{ahead} commit(s) à frente" if ahead else "Atualizado")
    return state + (" · Alterações locais pendentes" if info["dirty"] else " · Área limpa")
