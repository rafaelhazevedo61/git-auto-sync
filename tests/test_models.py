import pytest

from git_auto_sync.models import validate_branch, validate_interval


def test_valid_intervals():
    assert validate_interval(30) == 30
    assert validate_interval(3600) == 3600


@pytest.mark.parametrize("value", [0, 9, 3601, True, "30"])
def test_invalid_intervals(value):
    with pytest.raises(ValueError):
        validate_interval(value)


@pytest.mark.parametrize("branch", ["", " -bad", "name with spaces"])
def test_invalid_branches(branch):
    with pytest.raises(ValueError):
        validate_branch(branch)


def test_branch():
    assert validate_branch("main") == "main"
