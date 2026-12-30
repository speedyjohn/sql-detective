from ..case import Case, Step
from ..town import Person, Town, moment

ATLASES = (
    "The Great Atlas of the North",
    "School Atlas, 1961",
    "Atlas of Harbours",
    "Star Atlas for Sailors",
)


def plant(town: Town) -> None:
    rng = town.rng
    shops = [place for place in town.places if place.kind == "shop"]

    def spend_fifties(person: Person, count: int, amounts: tuple[float, float]) -> None:
        for number, shop in enumerate(rng.sample(shops, count)):
            at = moment(4 + number % 4, f"{9 + number}:{rng.randint(10, 50)}")
            town.pay(person, shop, at, rng.randint(*(int(amount * 2) for amount in amounts)) / 2, 50)

    culprit = town.pick(lambda p: p.job == "writer", name="Casimir Vane")
    spend_fifties(culprit, 9, (1.5, 9))
    for title in ATLASES[:3]:
        town.add("loans", culprit.id, title, "1998-10-19", None)

    # As many shops and as little spent, but their library books are in order.
    for count in (7, 8):
        spend_fifties(town.pick(), count, (2, 9))
    tidy = town.pick()
    spend_fifties(tidy, 7, (2, 9))
    town.add("loans", tidy.id, ATLASES[3], "1998-10-05", "1998-10-26")

    # Nine times the same cafe, and seven shops with honest prices.
    regular = town.pick()
    for number in range(9):
        town.pay(regular, town.place("Cafe Pelican"), moment(2 + number, "10:05"), 4.5, 50)
    town.add("loans", regular.id, ATLASES[3], "1998-10-12", None)
    big_spender = town.pick()
    spend_fifties(big_spender, 7, (30, 48))
    town.add("loans", big_spender.id, ATLASES[2], "1998-09-30", None)

    librarian = town.pick(lambda p: p.job == "librarian")
    grocer = town.pick(lambda p: p.job == "grocer")
    town.report(
        moment(8, "11:15"),
        town.place("Town Hall", "office"),
        "fraud",
        "False 50 crown notes are turning up all over town, one shop at a time. The trick is "
        "simple: buy something for less than 10 crowns, pay with a false fifty, walk out with real change. "
        "By now it has worked in at least seven different shops, and we think it is always the same person.",
        [
            (
                grocer,
                "One lemon. Who buys one lemon with a fifty? The paper felt old, like the empty page "
                "at the end of a book.",
            ),
            (
                librarian,
                "Good old paper with nothing printed on it? The end pages of an atlas. "
                "Come to think of it, some of our atlases never came back.",
            ),
        ],
    )


CASE = Case(
    slug="atlas",
    title="One lemon, please",
    skill="GROUP BY, HAVING, NULL",
    story=(
        "Sunday, 8 November. The bank has counted the takings of the week, and some of the fifties are home-made.",
        "One purchase with a big note means nothing, people do it every day. The same person doing it "
        "in shop after shop is another matter.",
        "Single rows will not help you this time. Count them.",
    ),
    starter=(
        "SELECT places.name AS shop, COUNT(*) AS payments, SUM(amount) AS crowns\n"
        "FROM payments\nJOIN places ON places.id = payments.place_id\n"
        "GROUP BY places.id\nORDER BY crowns DESC;"
    ),
    steps=(
        Step(
            "The report was filed on 8 November. Two people know something about the paper.",
            "SELECT reports.text AS report, statements.text AS statement\nFROM reports\n"
            "JOIN statements ON statements.report_id = reports.id\nWHERE reports.text LIKE '%false fifty%';",
        ),
        Step(
            "Take the payments under 10 crowns made with a 50, and count the different shops for each person. "
            "Some people simply like the same cafe.",
            "SELECT person_id, COUNT(DISTINCT place_id) AS shops\nFROM payments\n"
            "WHERE paid_with = 50 AND amount < 10\nGROUP BY person_id\n"
            "HAVING COUNT(DISTINCT place_id) >= 7\nORDER BY shops DESC;",
            True,
        ),
        Step(
            "Who still has an atlas at home? A book that is not back has NULL in returned_on, "
            "and NULL is found with IS, not with =.",
            "SELECT person_id, title, taken_on\nFROM loans\nWHERE title LIKE '%atlas%' AND returned_on IS NULL;",
            True,
        ),
    ),
    solution=(
        "SELECT people.id, people.name, COUNT(DISTINCT payments.place_id) AS shops\nFROM payments\n"
        "JOIN people ON people.id = payments.person_id\nWHERE paid_with = 50 AND amount < 10\n"
        "  AND people.id IN (\n    SELECT person_id FROM loans\n"
        "    WHERE title LIKE '%atlas%' AND returned_on IS NULL\n  )\n"
        "GROUP BY people.id\nHAVING shops >= 7;"
    ),
    epilogue=(
        "Casimir Vane has been writing a novel about a forger for eleven years. His publisher asked for "
        "more realism.",
        "The atlases are back without their end pages. The book comes out in spring, and the first chapter "
        "is said to be very convincing.",
    ),
    plant=plant,
)
