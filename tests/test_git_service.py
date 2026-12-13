import subprocess

import pytest

from git_auto_sync.git_service import inspect_repository


def test_inspect_clean_and_dirty_repo(tmp_path):
    folder = tmp_path / "repo"
    folder.mkdir()
    subprocess.run(["git", "init", "-b", "main", str(folder)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(folder), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(folder), "config", "user.name", "Test"], check=True)
    (folder / "file.txt").write_text("ok")
    subprocess.run(["git", "-C", str(folder), "add", "file.txt"], check=True)
    subprocess.run(["git", "-C", str(folder), "commit", "-m", "initial"], check=True, capture_output=True)
    assert inspect_repository(str(folder)) == {"branch": "main", "dirty": False}
    (folder / "untracked.txt").write_text("new")
    assert inspect_repository(str(folder))["dirty"] is True
