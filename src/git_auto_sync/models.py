"""Immutable repository settings and validation."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Repository:
    id: int
    path: str
    branch: str
    enabled: bool = True
    interval_seconds: int = 30

    @property
    def name(self) -> str:
        return Path(self.path).name


def validate_interval(seconds: int) -> int:
    if not isinstance(seconds, int) or isinstance(seconds, bool) or not 10 <= seconds <= 3600:
        raise ValueError("Intervalo deve estar entre 10 e 3600 segundos.")
    return seconds


def validate_branch(branch: str) -> str:
    if not branch or not branch.strip() or branch.startswith("-") or any(c.isspace() for c in branch):
        raise ValueError("Informe uma branch Git válida, sem espaços.")
    return branch.strip()
