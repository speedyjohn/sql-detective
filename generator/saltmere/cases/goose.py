from ..case import Case, Step
from ..town import Town, moment


def plant(town: Town) -> None:
    def teaches(person):
        return "teacher" in person.job and person.works_at is not None

    town.pick(teaches, name="Bertil Crook", job="swimming teacher", height_cm=194, hair="red", glasses=1)

    # Everyone here misses exactly one of the clues.
    town.pick(teaches, height_cm=196, hair="red", glasses=0)
    town.pick(teaches, height_cm=192, hair="brown", glasses=1)
    town.pick(teaches, height_cm=171, hair="red", glasses=1)
    town.pick(lambda p: "teacher" not in p.job, height_cm=191, hair="red", glasses=1)
    town.pick(lambda p: "teacher" not in p.job, height_cm=197, hair="red", glasses=1)

    baker = town.pick(lambda p: p.job == "baker", height_cm=180)
    driver = town.pick(lambda p: p.job == "tram driver")
    pupil = next(person for person in town.people if person.job == "pupil" and person.born < 1986)
    town.report(
        moment(3, "05:40"),
        town.stop("Market Square"),
        "theft",
        "The bronze goose is gone from the fountain. It weighs 31 kg and has stood there since 1902. "
        "Someone carried it off between 4 and 5 in the morning. Three people saw something, "
        "their statements are on file.",
        [
            (
                baker,
                "I was putting the first loaves in. Someone walked past the window with a goose under one arm. "
                "I am 180 myself and I had to look up. At least 190, I would say.",
            ),
            (
                driver,
                "Red hair, you could see it from the depot. And glasses, all fogged up. "
                "I offered a lift. The goose did not have a ticket.",
            ),
            (
                pupil,
                "I was up early for no reason. They told me to go home and do my homework. "
                "Only teachers talk like that. Not one of mine though.",
            ),
        ],
    )


CASE = Case(
    slug="goose",
    title="The goose is gone",
    skill="SELECT, WHERE, LIKE",
    story=(
        "Tuesday, 3 November 1998. The bronze goose of Saltmere has vanished from the fountain on Market Square, "
        "and the town is not itself.",
        "Someone who bakes bread for a living phoned it in. The query that is already typed in finds everyone with that job. "
        "Run it, and they step out of the crowd.",
        "One of them saw the thief. Read the reports, then what the witnesses said, and find the one person "
        "who fits all of it.",
    ),
    starter="SELECT id, name, job, street\nFROM people\nWHERE job = 'baker';",
    steps=(
        Step(
            "Start with the report. It was filed on 3 November and it mentions a goose.",
            "SELECT * FROM reports WHERE text LIKE '%goose%';",
        ),
        Step(
            "Three people gave a statement about this report. Look them up by its id.",
            "SELECT person_id, text\nFROM statements\n"
            "WHERE report_id = (SELECT id FROM reports WHERE text LIKE '%bronze goose%');",
        ),
        Step(
            "The baker says at least 190 cm.",
            "SELECT id, name, height_cm FROM people WHERE height_cm >= 190;",
            True,
        ),
        Step(
            "The tram driver saw red hair and glasses. Conditions are joined with AND.",
            "SELECT id, name, hair, glasses\nFROM people\nWHERE hair = 'red' AND glasses = 1;",
            True,
        ),
        Step(
            "There are maths teachers, music teachers and more. LIKE finds them all at once.",
            "SELECT id, name, job FROM people WHERE job LIKE '%teacher%';",
            True,
        ),
    ),
    solution=(
        "SELECT id, name\nFROM people\nWHERE height_cm >= 190\n  AND hair = 'red'\n  AND glasses = 1\n"
        "  AND job LIKE '%teacher%';"
    ),
    epilogue=(
        "Bertil Crook, swimming teacher. The goose was at the bottom of the Tidal Baths, "
        "where the second years were supposed to dive for it.",
        '"They were bored of the rubber rings," he said. The goose is back. It has never been so clean.',
    ),
    plant=plant,
)
