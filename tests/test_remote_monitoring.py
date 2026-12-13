import subprocess

from git_auto_sync.git_service import remote_status


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


def test_remote_commit_does_not_change_local_files(tmp_path):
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
    head = git(local, "rev-parse", "HEAD")
    assert remote_status(str(local), "main").startswith("Atualizado")
    (source / "file.txt").write_text("second")
    git(source, "commit", "-am", "second")
    assert remote_status(str(local), "main").startswith("1 commit(s) pendente(s)")
    assert git(local, "rev-parse", "HEAD") == head
    assert (local / "file.txt").read_text() == "first"
    (local / "file.txt").write_text("local edit")
    assert "Alterações locais pendentes" in remote_status(str(local), "main")
    assert (local / "file.txt").read_text() == "local edit"
