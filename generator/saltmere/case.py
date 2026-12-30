from collections.abc import Callable
from dataclasses import dataclass

from .town import Town


@dataclass(frozen=True)
class Step:
    """A hint and the query behind it. The ids that all clue queries return together are the culprit."""

    hint: str
    sql: str
    is_clue: bool = False


@dataclass(frozen=True)
class Case:
    slug: str
    title: str
    skill: str
    story: tuple[str, ...]
    starter: str
    steps: tuple[Step, ...]
    solution: str
    epilogue: tuple[str, ...]
    plant: Callable[[Town], None]
