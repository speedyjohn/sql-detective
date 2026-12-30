from ..case import Case, Step
from ..town import Town, moment

CALLED_AT = "05:12"


def plant(town: Town) -> None:
    rng = town.rng
    office = town.place("Harbour Office")
    box = town.place("Phone box, Mill Lane")
    boats = {owner_id: boat_id for boat_id, _, _, owner_id in town.rows["boats"]}

    culprit = town.pick(lambda p: p.id in boats and p.job == "fisher", name="Signe Marlow")
    town.keep_free(culprit, moment(6, "04:30"), moment(6, "13:00"))
    town.add("sailings", boats[culprit.id], moment(6, "06:20"), moment(6, "12:45"))
    town.ride(culprit, "Mill Lane", moment(6, "05:15"))

    # Others who did not believe in the storm, and others who waited for a tram.
    for left, back in (("05:50", "11:10"), ("06:05", "14:30"), ("07:15", "12:00"), ("08:40", "10:20")):
        sailor = town.pick(lambda p: p.id in boats)
        town.keep_free(sailor, moment(6, left), moment(6, back))
        town.add("sailings", boats[sailor.id], moment(6, left), moment(6, back))
    for minute in (15, 15, 15, 25, 25, 35, 35, 35):
        early_bird = town.pick(lambda p: p.id not in boats)
        town.ride(early_bird, "Mill Lane", moment(6, f"05:{minute}"))
    beached = town.pick(lambda p: p.id in boats)
    town.ride(beached, "Mill Lane", moment(6, "05:25"))

    town.call(box.phone, office.phone, moment(6, CALLED_AT), 41)
    # The harbour office gets other calls that morning, from ordinary phones.
    for time in ("04:40", "05:31", "06:02"):
        caller = town.pick(lambda p: p.job == "fisher" and p.id not in boats)
        town.call(caller.phone, office.phone, moment(6, time), rng.randint(20, 200))
    for time, street in (("05:05", "Station"), ("05:14", "Market Square")):
        town.call(
            town.place(f"Phone box, {street}").phone, rng.choice(town.people).phone, moment(6, time), 95
        )

    keeper = town.pick(lambda p: p.job == "harbour master")
    town.report(
        moment(6, "09:30"),
        office,
        "fraud",
        "Someone phoned the harbour office shortly after 5 in the morning and announced a terrible storm. "
        "All boats were told to stay in. The day was sunny. Five boats went out anyway, "
        "and one of them came back with all the herring in the bay.",
        [
            (
                keeper,
                "It was twelve past five, I wrote it down. A calm voice, coins dropping in the background, "
                "so it was a phone box. Then I heard a tram bell and they hung up. "
                "They must have caught the first tram that came.",
            ),
        ],
    )


CASE = Case(
    slug="storm",
    title="A storm for one",
    skill="JOIN",
    story=(
        "Friday, 6 November. A voice on the phone warned the harbour of a terrible storm. "
        "The fishing boats stayed in, and the sky stayed blue.",
        "Somebody wanted the whole bay for themselves. They made the call, took a tram and went out to sea "
        "that same morning.",
        "The archive knows phone numbers, tram cards and boats, but each of them in a table of its own. "
        "Bring them together.",
    ),
    starter=(
        "SELECT boats.name AS boat, people.id, people.name AS owner\n"
        "FROM boats\nJOIN people ON people.id = boats.owner_id;"
    ),
    steps=(
        Step(
            "Read the report from the harbour office and what the harbour master has to say.",
            "SELECT reports.text AS report, statements.text AS statement\nFROM reports\n"
            "JOIN statements ON statements.report_id = reports.id\nWHERE reports.text LIKE '%storm%';",
        ),
        Step(
            "Calls only have numbers. The numbers of the harbour office and of the phone boxes are in places.",
            "SELECT box.name, box.street, calls.started_at\nFROM calls\n"
            "JOIN places AS office ON office.phone = calls.to_phone\n"
            "JOIN places AS box ON box.phone = calls.from_phone\n"
            "WHERE office.name = 'Harbour Office'\n  AND calls.started_at LIKE '1998-11-06 05:%';",
        ),
        Step(
            "Who got on a tram at Mill Lane in the minutes after 05:12? One tram had the bell, "
            "but take everyone up to half past five.",
            "SELECT people.id, people.name, rides.at\nFROM rides\n"
            "JOIN people ON people.id = rides.person_id\nJOIN places ON places.id = rides.stop_id\n"
            "WHERE places.name = 'Mill Lane'\n"
            "  AND rides.at BETWEEN '1998-11-06 05:12' AND '1998-11-06 05:30';",
            True,
        ),
        Step(
            "And who owns a boat that left the harbour on 6 November?",
            "SELECT people.id, people.name, boats.name AS boat, sailings.left_at\nFROM sailings\n"
            "JOIN boats ON boats.id = sailings.boat_id\nJOIN people ON people.id = boats.owner_id\n"
            "WHERE sailings.left_at LIKE '1998-11-06%';",
            True,
        ),
    ),
    solution=(
        "SELECT DISTINCT people.id, people.name, boats.name AS boat\nFROM people\n"
        "JOIN boats ON boats.owner_id = people.id\nJOIN sailings ON sailings.boat_id = boats.id\n"
        "JOIN rides ON rides.person_id = people.id\nJOIN places ON places.id = rides.stop_id\n"
        "WHERE sailings.left_at LIKE '1998-11-06%'\n  AND places.name = 'Mill Lane'\n"
        "  AND rides.at BETWEEN '1998-11-06 05:12' AND '1998-11-06 05:30';"
    ),
    epilogue=(
        "Signe Marlow sold four hundred kilos of herring that day and could not explain why she was the only one "
        "who had any.",
        "The judge sentenced her to reading the weather forecast on local radio, every morning at five, "
        "for a year. She is rather good at it.",
    ),
    plant=plant,
)
