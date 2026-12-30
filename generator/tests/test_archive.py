import re
import sqlite3
from datetime import datetime, timedelta
from itertools import pairwise

from saltmere.archive import describe_json, people_in
from saltmere.cases import CASES
from saltmere.cli import DATA
from saltmere.schema import TABLES


def test_the_files_in_the_repository_are_up_to_date(db):
    saved = sqlite3.connect(DATA / "saltmere.db")
    assert list(saved.iterdump()) == list(db.iterdump()), "run `saltmere` and commit the result"
    assert (DATA / "cases.json").read_text(encoding="utf-8") == describe_json()


def test_all_references_lead_somewhere(db):
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_names_are_unique(db):
    assert db.execute("SELECT COUNT(*) - COUNT(DISTINCT name) FROM people").fetchone() == (0,)


def test_only_copied_cards_are_in_two_places_at_once(db):
    copied = people_in(db, CASES[3].steps[1].sql)
    events = db.execute(
        "SELECT person_id, stop_id, at FROM rides UNION ALL SELECT person_id, place_id, at FROM payments "
        "ORDER BY person_id, at"
    ).fetchall()
    for (person, place, at), (next_person, next_place, next_at) in pairwise(events):
        if person == next_person and place != next_place and person not in copied:
            assert datetime.fromisoformat(next_at) - datetime.fromisoformat(at) >= timedelta(minutes=10)


def test_nobody_leaves_a_building_through_the_wall(db):
    events = "SELECT person_id, at FROM rides UNION ALL SELECT person_id, at FROM payments"
    inside = f"SELECT * FROM visits JOIN ({events}) USING (person_id) WHERE at > came_in AND at < went_out"
    assert db.execute(inside).fetchall() == []


def test_plain_hyphens_only(db):
    text = describe_json() + "\n".join(db.iterdump())
    assert not re.search("[\u2013\u2014]", text)


def test_every_table_has_rows(db):
    for table in TABLES:
        assert db.execute(f"SELECT COUNT(*) FROM {table.name}").fetchone()[0] > 0
