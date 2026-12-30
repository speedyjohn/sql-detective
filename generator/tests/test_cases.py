import pytest

from saltmere.archive import BrokenCase, build, culprit, people_in
from saltmere.case import Case
from saltmere.cases import CASES

NAMES = {
    "goose": "Bertil Crook",
    "storm": "Signe Marlow",
    "atlas": "Casimir Vane",
    "twins": "Odette Pym",
    "ladder": "Wilma Thorne",
}
all_cases = pytest.mark.parametrize("case", CASES, ids=lambda case: case.slug)


@all_cases
def test_clues_lead_to_the_right_person(db, case: Case):
    name = db.execute("SELECT name FROM people WHERE id = ?", (culprit(db, case),)).fetchone()[0]
    assert name == NAMES[case.slug]
    assert name in case.epilogue[0]


@all_cases
def test_no_clue_can_be_skipped(db, case: Case):
    clues = [people_in(db, step.sql) for step in case.steps if step.is_clue]
    for skipped in range(len(clues) if len(clues) > 1 else 0):
        rest = [clue for number, clue in enumerate(clues) if number != skipped]
        assert len(set.intersection(*rest)) > 1


@all_cases
def test_every_query_finds_something(db, case: Case):
    for sql in (case.starter, *(step.sql for step in case.steps)):
        assert db.execute(sql).fetchall()


def test_careless_queries_find_too_many(db):
    """The traps the hints warn about are really there."""
    same_cafe = (
        "SELECT person_id FROM payments WHERE paid_with = 50 AND amount < 10 GROUP BY 1 HAVING COUNT(*) >= 7"
    )
    assert len(people_in(db, same_cafe)) > len(people_in(db, CASES[2].steps[1].sql))
    same_stop = CASES[3].steps[1].sql.replace("stop_id <> last_stop", "1")
    assert len(people_in(db, same_stop)) > len(people_in(db, CASES[3].steps[1].sql))


def test_a_case_without_one_culprit_is_refused(db):
    case = CASES[0]
    vague = Case(**{**vars(case), "steps": case.steps[:3]})
    with pytest.raises(BrokenCase, match="goose"):
        culprit(db, vague)


def test_the_same_seed_is_the_same_town(db):
    assert list(build().iterdump()) == list(db.iterdump())
