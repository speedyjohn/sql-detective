from ..case import Case, Step
from ..town import DAYS, Town, moment

THIEF = "Otto Brand"
WENT_DARK = "21:10"
SCOUTING_DAYS = (2, 3, 4, 5, 6, 9, 10, 11)

TOGETHER = """SELECT partner.person_id, COUNT(DISTINCT date(partner.at)) AS days
FROM rides AS thief
JOIN rides AS partner
  ON partner.stop_id = thief.stop_id
  AND partner.at = thief.at
  AND partner.person_id <> thief.person_id
WHERE thief.person_id = (SELECT id FROM people WHERE name = 'Otto Brand')
GROUP BY partner.person_id
HAVING days >= 5"""
NEVER_CALLED = """SELECT id, name
FROM people
WHERE NOT EXISTS (
  SELECT 1
  FROM calls
  JOIN people AS thief ON thief.name = 'Otto Brand'
  WHERE (from_phone = thief.phone AND to_phone = people.phone)
    OR (from_phone = people.phone AND to_phone = thief.phone)
)"""
NO_ALIBI = """SELECT id, name
FROM people
WHERE NOT EXISTS (
  SELECT 1
  FROM visits
  WHERE person_id = people.id
    AND came_in <= '1998-11-12 21:10'
    AND went_out >= '1998-11-12 21:10'
)"""


def plant(town: Town) -> None:
    rng = town.rng
    evening = moment(12, "20:00"), moment(12, "22:30")

    thief = town.pick(lambda p: p.job == "electrician", name=THIEF, street="Tin Street")
    partner = town.pick(lambda p: p.job == "painter", name="Wilma Thorne")
    friend, colleague = town.pick(), town.pick(street="Tin Street")
    for person in (thief, partner):
        town.keep_free(person, *evening)
    town.keep_free(friend, *evening)
    town.visit(colleague, town.place("Rialto Cinema"), moment(12, "20:25"), moment(12, "22:20"))

    for day in SCOUTING_DAYS:
        at = moment(day, "22:20")
        for person in (thief, partner):
            town.ride(person, "Lighthouse Road", at)
    for day in (2, 3, 5, 6, 9, 10, 12):
        for person in (thief, colleague):
            town.ride(person, "Tin Street", moment(day, "07:08"))
    for day in (3, 4, 5, 9, 10, 11, 13):
        for person in (thief, friend):
            town.ride(person, "Station", moment(day, "17:25"))
    for _ in range(6):
        at = moment(rng.randint(1, DAYS), f"{rng.randint(18, 21)}:{rng.randint(10, 59)}")
        town.call(friend.phone, thief.phone, at, rng.randint(60, 900))

    # A full house in the cinema, so that an alibi is nothing special.
    for _ in range(30):
        guest = town.pick()
        town.visit(guest, town.place("Rialto Cinema"), moment(12, "20:20"), moment(12, "22:20"))

    keeper = town.pick(lambda p: p.job == "lighthouse keeper")
    town.report(
        moment(13, "08:20"),
        town.place("Lighthouse"),
        "theft",
        f"The lighthouse went dark at {WENT_DARK} on 12 November. The lamp is gone. Otto Brand was found on the "
        "stairs with a screwdriver and says he works alone. Nobody works alone with a lamp of 90 kg "
        "and a ladder of six metres. He refuses to name the other one.",
        [
            (
                keeper,
                "I saw two people come by late, night after night. They got on the same tram afterwards, and they "
                "never said a word to each other. I thought they were married.",
            ),
            (
                thief,
                "I have a friend, yes. We talk on the phone. That is not a crime. The other one? "
                "What other one? I never called anybody about any lamp.",
            ),
        ],
    )


SOLUTION = f"""WITH together AS (
  {TOGETHER.replace(chr(10), chr(10) + "  ")}
), silent AS (
  {NEVER_CALLED.replace(chr(10), chr(10) + "  ")}
), no_alibi AS (
  {NO_ALIBI.replace(chr(10), chr(10) + "  ")}
)
SELECT people.id, people.name, together.days
FROM people
JOIN together ON together.person_id = people.id
WHERE people.id IN (SELECT id FROM silent)
  AND people.id IN (SELECT id FROM no_alibi);"""


CASE = Case(
    slug="ladder",
    title="Who held the ladder?",
    skill="Self join, NOT EXISTS",
    story=(
        "Friday, 13 November. Someone has stolen the light out of the lighthouse. One thief is in custody "
        "and says nothing useful.",
        "He had a partner. They were careful: never a phone call between them, not in two weeks. "
        "But they took the same tram on far too many days.",
        "Find who travelled with Otto Brand, never called him, and was nowhere to be seen at 21:10 "
        "on 12 November.",
    ),
    starter="SELECT * FROM people WHERE name = 'Otto Brand';",
    steps=(
        Step(
            "The report is about the lighthouse. Read the statements too, Otto says more than he means to.",
            "SELECT reports.text AS report, statements.text AS statement\nFROM reports\n"
            "JOIN statements ON statements.report_id = reports.id\nWHERE reports.text LIKE '%lighthouse%';",
        ),
        Step(
            "Join rides with itself: his rides on one side, everyone else's on the other, same stop and same minute. "
            "Then count the days. Five or more is no accident.",
            f"{TOGETHER};",
            True,
        ),
        Step(
            "The partner never phoned him, in either direction. NOT EXISTS finds people by what is missing.",
            f"{NEVER_CALLED};",
            True,
        ),
        Step(
            "Whoever was in the cinema at 21:10 did not hold a ladder. An alibi is a visit that began before "
            "and ended after.",
            f"{NO_ALIBI};",
            True,
        ),
    ),
    solution=SOLUTION,
    epilogue=(
        "Wilma Thorne, painter. The lamp stood in her studio, pointed at a canvas. "
        '"You have no idea how dark November is," she said.',
        "The lighthouse is lit again. The painting is called Self-portrait at 90 Kilograms "
        "and hangs in the Museum of Knots, because there was a free wall.",
    ),
    plant=plant,
)
