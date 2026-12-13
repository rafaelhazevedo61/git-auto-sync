import subprocess
import pytest
from git_auto_sync.git_service import safe_pull


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


@pytest.fixture
def repos(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "-b", "main")
    git(source, "config", "user.email", "test@example.com")
    git(source, "config", "user.name", "Test")
    (source / "file.txt").write_text("first")
    git(source, "add", ".")
    git(source, "commit", "-m", "first")
    local = tmp_path / "local"
    git(tmp_path, "clone", str(source), str(local))
    git(local, "config", "user.email", "test@example.com")
    git(local, "config", "user.name", "Test")
    (source / "file.txt").write_text("second")
    git(source, "commit", "-am", "second")
    return source, local


def test_fast_forward(repos):
    source, local = repos
    assert "Pull concluído" in safe_pull(str(local))
    assert git(local, "rev-parse", "HEAD") == git(source, "rev-parse", "HEAD")
    assert "Sem novidades" in safe_pull(str(local))


@pytest.mark.parametrize("scenario", ["dirty", "untracked", "branch", "diverged"])
def test_blocked(repos, scenario):
    _, local = repos
    if scenario == "dirty":
        (local / "file.txt").write_text("local")
    elif scenario == "untracked":
        (local / "new.txt").write_text("local")
    elif scenario == "branch":
        git(local, "checkout", "-b", "feature")
    else:
        (local / "file.txt").write_text("local")
        git(local, "commit", "-am", "local")
    head = git(local, "rev-parse", "HEAD")
    status = git(local, "status", "--porcelain")
    with pytest.raises(ValueError, match="Pull bloqueado"):
        safe_pull(str(local))
    assert git(local, "rev-parse", "HEAD") == head
    assert git(local, "status", "--porcelain") == status
