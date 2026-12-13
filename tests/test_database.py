import sqlite3

import pytest

from git_auto_sync.database import RepositoryStore


def test_create_list_remove(tmp_path):
    folder = tmp_path / "repo"
    folder.mkdir()
    store = RepositoryStore(tmp_path / "db.sqlite")
    identifier = store.add(str(folder), "main", 30)
    listed = store.list()
    assert len(listed) == 1
    assert listed[0].id == identifier
    assert listed[0].branch == "main"
    with pytest.raises(sqlite3.IntegrityError):
        store.add(str(folder))
    store.log("test event", identifier)
    store.remove(identifier)
    assert store.list() == []


def test_invalid_directory(tmp_path):
    store = RepositoryStore(tmp_path / "db.sqlite")
    with pytest.raises(ValueError):
        store.add(str(tmp_path / "missing"))
