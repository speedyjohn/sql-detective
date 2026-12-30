from datetime import timedelta

from ..case import Case, Step
from ..town import Town, moment

# Where the card was really used, and where its copy turned up a moment later.
SIGHTINGS = (
    (7, "10:42", "Tin Street", "Lighthouse Road", 1),
    (8, "15:20", "North Gate", "Station", 2),
    (9, "12:13", "Fish Quay", "Tin Street", 1),
    (10, "19:35", "Linden Park", "School Hill", 0),
    (10, "21:08", "Cannery Row", "Mill Lane", 2),
    (12, "11:51", "School Hill", "Cannery Row", 1),
    (13, "20:27", "Station", "Fish Quay", 2),
)

DOUBLES = (
    "SELECT person_id FROM (\n"
    "    SELECT person_id, stop_id, at,\n"
    "      LAG(stop_id) OVER card AS last_stop,\n"
    "      LAG(at) OVER card AS last_at\n"
    "    FROM rides\n"
    "    WINDOW card AS (PARTITION BY person_id ORDER BY at)\n"
    "  )\n"
    "  WHERE stop_id <> last_stop\n"
    "    AND unixepoch(at) - unixepoch(last_at) < 180"
)
SHARED_CLERK = (
    f"WITH copied AS (\n  {DOUBLES}\n)\n"
    "SELECT served_by, COUNT(DISTINCT person_id) AS copied_cards\nFROM payments\n"
    "WHERE person_id IN (SELECT person_id FROM copied)\nGROUP BY served_by\n"
    "HAVING copied_cards = (SELECT COUNT(DISTINCT person_id) FROM copied);"
)


def plant(town: Town) -> None:
    rng = town.rng
    kiosk, bakery = town.place("Station Kiosk"), town.place("Nord Bakery")
    culprit = town.pick(lambda p: p.works_at == kiosk.id, name="Odette Pym")
    baker = town.pick(lambda p: p.works_at == bakery.id)

    for number, (day, time, real, copy, delay) in enumerate(SIGHTINGS):
        victim = town.pick(lambda p: p.job not in ("fisher", "retired"))
        at = moment(day, time)
        town.ride(victim, real, at)
        town.ride(victim, copy, at + timedelta(minutes=delay))
        paid_at = moment(2 + number % 5, f"{9 + number}:{rng.randint(10, 50)}")
        town.pay(victim, kiosk, paid_at, rng.randint(2, 16) / 2, 10, culprit)
        # Almost everyone buys bread from the same baker, but one victim does not.
        if number != 3:
            town.pay(victim, bakery, paid_at + timedelta(minutes=30), rng.randint(4, 20) / 2, 10, baker)

    # Cards held to the reader twice. Annoying, but only one tram.
    for day, time, street in (
        (5, "10:07", "Market Square"),
        (9, "20:21", "Town Hall"),
        (11, "13:00", "Fish Quay"),
    ):
        clumsy = town.pick()
        for minutes in (0, 1):
            town.ride(clumsy, street, moment(day, time) + timedelta(minutes=minutes))

    driver = town.pick(lambda p: p.job == "tram driver")
    inspector = town.pick(lambda p: p.job == "accountant")
    town.report(
        moment(14, "09:05"),
        town.place("Tram Depot"),
        "fraud",
        "Somebody is copying tram cards and selling the copies. A copy looks like the real card to us, so on paper "
        "its owner is suddenly in two places at once. The owners noticed nothing. Each of them must have handed "
        "their card and purse over a counter at some point, to the same pair of quick hands.",
        [
            (
                driver,
                "From one stop to the next takes me 3 minutes, never less. If a card gets on at two different stops "
                "faster than that, one of the two is a copy.",
            ),
            (
                inspector,
                "Some people hold their card to the reader twice at the same stop. "
                "That is not a crime, that is Monday.",
            ),
        ],
    )


CASE = Case(
    slug="twins",
    title="In two places at once",
    skill="Window functions, WITH",
    story=(
        "Saturday, 14 November. According to the tram company, several people in Saltmere have learned to be "
        "in two places at the same time.",
        "They have not. Their cards were copied by someone who had them in hand for a moment, "
        "at one of the tills in town.",
        "First find the cards that did the impossible. Then find the one person who served all of their owners.",
    ),
    starter=(
        "SELECT person_id, stop_id, at,\n  LAG(at) OVER (PARTITION BY person_id ORDER BY at) AS last_at\n"
        "FROM rides\nORDER BY person_id, at\nLIMIT 40;"
    ),
    steps=(
        Step(
            "The report comes from the tram depot. The driver tells you what is impossible, "
            "the accountant what is merely clumsy.",
            "SELECT reports.text AS report, statements.text AS statement\nFROM reports\n"
            "JOIN statements ON statements.report_id = reports.id\nWHERE reports.text LIKE '%tram cards%';",
        ),
        Step(
            "Put every ride next to the one before it on the same card. LAG does that. Then keep the pairs with "
            "different stops and less than 180 seconds between them. unixepoch() turns a time into seconds.",
            f"{DOUBLES.replace(chr(10) + '  ', chr(10))};",
        ),
        Step(
            "Those are the owners. In payments, served_by says who was at the till. Who served every single one "
            "of them? One baker comes close.",
            SHARED_CLERK,
            True,
        ),
    ),
    solution=SHARED_CLERK,
    epilogue=(
        "Odette Pym from the station kiosk, with a card reader under the counter between the mints and the matches.",
        "The tram company was so impressed that it hired her to build cards that cannot be copied. "
        "So far she has not managed to break them, and it annoys her.",
    ),
    plant=plant,
)
