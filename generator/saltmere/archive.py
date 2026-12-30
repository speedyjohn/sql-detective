"""Builds the archive, checks every case and writes both files the page needs."""

import json
import re
import sqlite3
from pathlib import Path

from .case import Case
from .cases import CASES
from .routine import live
from .schema import TABLES
from .small_matters import report_all
from .town import found_town

SEED = 1998
PERSON_ID = re.compile(r"R-\d{3}")


class BrokenCase(Exception):
    pass


def build(seed: int = SEED) -> sqlite3.Connection:
    town = found_town(seed)
    for case in CASES:
        case.plant(town)
    report_all(town)
    live(town)

    db = sqlite3.connect(":memory:")
    rows = town.tables()
    for table in TABLES:
        db.execute(table.ddl)
        marks = ", ".join("?" * len(table.columns))
        db.executemany(f"INSERT INTO {table.name} VALUES ({marks})", rows[table.name])
    db.commit()
    for case in CASES:
        culprit(db, case)
    return db


def people_in(db: sqlite3.Connection, sql: str) -> set[str]:
    """Ids of all people a query returns, in whatever column."""
    return {
        value
        for row in db.execute(sql)
        for value in row
        if isinstance(value, str) and PERSON_ID.fullmatch(value)
    }


def culprit(db: sqlite3.Connection, case: Case) -> str:
    """The one person all clues agree on. Every case has to have exactly one."""
    suspects = set.intersection(*(people_in(db, step.sql) for step in case.steps if step.is_clue))
    if len(suspects) != 1 or people_in(db, case.solution) != suspects:
        raise BrokenCase(f"{case.slug}: the clues lead to {sorted(suspects) or 'nobody'}")
    return suspects.pop()


def describe() -> dict:
    """Everything about the tables and the cases that is not in the archive itself."""
    return {
        "tables": [
            {
                "name": table.name,
                "note": table.note,
                "columns": [{"name": column.name, "note": column.note} for column in table.columns],
            }
            for table in TABLES
        ],
        "cases": [
            {
                "slug": case.slug,
                "title": case.title,
                "skill": case.skill,
                "story": case.story,
                "starter": case.starter,
                "steps": [
                    {"hint": step.hint, "sql": step.sql, "isClue": step.is_clue} for step in case.steps
                ],
                "solution": case.solution,
                "epilogue": case.epilogue,
            }
            for case in CASES
        ],
    }


def describe_json() -> str:
    return json.dumps(describe(), indent=2, ensure_ascii=False) + "\n"


def write(db: sqlite3.Connection, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "saltmere.db"
    path.unlink(missing_ok=True)
    db.execute("VACUUM INTO ?", (str(path),))
    (folder / "cases.json").write_text(describe_json(), encoding="utf-8")
