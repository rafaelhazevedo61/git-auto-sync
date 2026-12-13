"""Git inspection and explicit fast-forward updates."""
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


def safe_pull(path: str, branch: str = "main") -> str:
    def guard():
        info = inspect_repository(path)
        if info["branch"] != branch:
            raise ValueError("Pull bloqueado: branch ativa diferente de " + branch)
        if info["dirty"] or _git(path, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"):
            raise ValueError("Pull bloqueado: alterações locais pendentes")
        for marker in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "sequencer"):
            marker_path = Path(_git(path, "rev-parse", "--git-path", marker))
            if not marker_path.is_absolute():
                marker_path = Path(path) / marker_path
            if marker_path.exists():
                raise ValueError("Pull bloqueado: operação Git em andamento")
    guard()
    _git(path, "check-ref-format", "refs/heads/" + branch)
    remote_ref = "refs/remotes/origin/" + branch
    _git(path, "fetch", "--no-tags", "--no-recurse-submodules", "--no-auto-maintenance",
         "origin", "+refs/heads/" + branch + ":" + remote_ref)
    target = _git(path, "rev-parse", remote_ref)
    guard()
    ahead, behind = map(int, _git(path, "rev-list", "--left-right", "--count",
                                  "HEAD..." + target).split())
    if ahead and behind:
        raise ValueError("Pull bloqueado: histórico divergente")
    if not behind:
        return "Atualizado · Sem novidades" if not ahead else f"{ahead} commit(s) à frente · Sem pull"
    _git(path, "-c", "merge.autostash=false", "-c", "submodule.recurse=false",
         "merge", "--ff-only", "--no-autostash", target)
    return f"Atualizado · Pull concluído ({behind} commit(s))"
