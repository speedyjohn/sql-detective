"""The town: who lives there, and an archive that knows where everyone was."""

import random
from collections.abc import Callable
from dataclasses import astuple, dataclass, field
from datetime import datetime, timedelta

from . import vocabulary as words

FIRST_DAY = datetime(1998, 11, 1)
DAYS = 14
TRAM_EVERY_MIN = 10
MIN_BETWEEN_STOPS = 3
PAUSE = timedelta(minutes=12)


@dataclass
class Person:
    id: str
    name: str
    born: int
    height_cm: int
    hair: str
    glasses: int
    coat: str
    job: str
    works_at: str | None
    street: str
    phone: str


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    kind: str
    street: str
    phone: str | None


@dataclass
class Town:
    rng: random.Random
    people: list[Person] = field(default_factory=list)
    places: list[Place] = field(default_factory=list)
    rows: dict[str, list[tuple]] = field(default_factory=dict)
    cast: set[str] = field(default_factory=set)
    _diary: dict[str, list[tuple[datetime, datetime]]] = field(default_factory=dict)

    # Finding things

    def place(self, name: str, kind: str | None = None) -> Place:
        return next(p for p in self.places if p.name == name and kind in (None, p.kind))

    def stop(self, street: str) -> Place:
        return self.place(street, "tram stop")

    def staff(self, place: Place) -> list[Person]:
        return [person for person in self.people if person.works_at == place.id]

    def pick(self, fits: Callable[[Person], bool] | None = None, **changes: object) -> Person:
        """Give a part in a case to someone who has none yet, and change what the part needs."""
        fits = fits or self._is_ordinary
        free = [p for p in self.people if p.id not in self.cast and p.job != "pupil" and fits(p)]
        person = self.rng.choice(free)
        for name, value in changes.items():
            setattr(person, name, value)
        self.cast.add(person.id)
        return person

    def _is_ordinary(self, person: Person) -> bool:
        """The only harbour master in town should not be wasted on a small part."""
        return sum(other.job == person.job for other in self.people) > 4

    # Keeping people out of two places at once

    def is_free(self, person: Person, start: datetime, end: datetime) -> bool:
        return all(end + PAUSE <= a or b + PAUSE <= start for a, b in self._diary.get(person.id, []))

    def keep_free(self, person: Person, start: datetime, end: datetime) -> None:
        self._diary.setdefault(person.id, []).append((start, end))

    # Writing to the archive

    def add(self, table: str, *row: object) -> None:
        self.rows.setdefault(table, []).append(tuple(stamp(v) if isinstance(v, datetime) else v for v in row))

    def ride(self, person: Person, street: str, at: datetime) -> None:
        line = next(number for number, stops in words.STOPS.items() if street in stops)
        self.keep_free(person, at, at)
        self.add("rides", person.id, line, self.stop(street).id, at)

    def pay(
        self, person: Person, shop: Place, at: datetime, amount: float, note: int, clerk: Person | None = None
    ) -> None:
        clerk = clerk or self.rng.choice([p for p in self.staff(shop) if p.id != person.id])
        self.keep_free(person, at, at)
        self.add("payments", person.id, shop.id, at, amount, note, clerk.id)

    def visit(self, person: Person, place: Place, start: datetime, end: datetime) -> None:
        self.keep_free(person, start, end)
        self.add("visits", person.id, place.id, start, end)

    def call(self, from_phone: str, to_phone: str, at: datetime, seconds: int) -> None:
        self.add("calls", from_phone, to_phone, at, seconds)

    def report(
        self, at: datetime, place: Place, kind: str, text: str, statements: list[tuple[Person, str]] = ()
    ) -> None:
        """Ids are given at the end, so that reports of all cases are numbered by date."""
        said = [(person.id, words) for person, words in statements]
        self.rows.setdefault("reports", []).append((stamp(at), place.id, kind, text, said))

    def tables(self) -> dict[str, list[tuple]]:
        """All rows, in the order a clerk would have filed them."""
        reports, statements = [], []
        for number, (filed_at, place_id, kind, text, said) in enumerate(sorted(self.rows["reports"]), 1):
            report_id = f"C-{number:02}"
            reports.append((report_id, filed_at, place_id, kind, text))
            statements += [(report_id, person_id, words) for person_id, words in said]
        time_columns = {"rides": 3, "calls": 2, "payments": 2, "visits": 2, "loans": 2, "sailings": 1}
        logs = {
            table: sorted(self.rows[table], key=lambda row, column=column: (row[column], row[0]))
            for table, column in time_columns.items()
        }
        return {
            "reports": reports,
            "statements": statements,
            "people": [astuple(person) for person in self.people],
            "places": [astuple(place) for place in self.places],
            "boats": self.rows["boats"],
            **logs,
        }


def stamp(at: datetime) -> str:
    return at.strftime("%Y-%m-%d %H:%M")


def moment(day: int, time: str) -> datetime:
    """A time in November 1998."""
    hour, minute = map(int, time.split(":"))
    return datetime(1998, 11, day, hour, minute)


def next_tram(street: str, after: datetime) -> datetime:
    stops = next(stops for stops in words.STOPS.values() if street in stops)
    wait = (stops.index(street) * MIN_BETWEEN_STOPS - after.minute) % TRAM_EVERY_MIN
    return after + timedelta(minutes=wait)


def found_town(seed: int) -> Town:
    """A town with people and buildings, where nothing has happened yet."""
    town = Town(random.Random(seed))
    _build_places(town)
    _settle_people(town)
    _launch_boats(town)
    return town


def _build_places(town: Town) -> None:
    plans = [(name, kind, street) for name, kind, street, _ in words.PLACES]
    plans += [(f"Phone box, {street}", "phone box", street) for street in words.PHONE_BOXES]
    plans += [(street, "tram stop", street) for street in words.STREETS]
    phones = town.rng.sample(range(100, 1000), len(plans))
    for number, ((name, kind, street), phone) in enumerate(zip(plans, phones, strict=True), 1):
        has_phone = kind != "tram stop"
        town.places.append(Place(f"P-{number:02}", name, kind, street, f"20-{phone}" if has_phone else None))


def _settle_people(town: Town) -> None:
    rng = town.rng
    jobs: list[tuple[str, str | None]] = []
    for name, _, _, staff in words.PLACES:
        jobs += [(job, town.place(name).id) for job, count in staff.items() for _ in range(count)]
    jobs += [(job, None) for job, count in words.FREELANCE.items() for _ in range(count)]
    jobs += [("pupil", town.place("Saltmere School").id)] * words.PUPILS
    rng.shuffle(jobs)

    names = [f"{first} {last}" for first in words.FIRST_NAMES for last in words.LAST_NAMES]
    names = rng.sample(names, len(jobs))
    phones = rng.sample(range(1000, 10000), len(jobs))
    for number, ((job, works_at), name, phone) in enumerate(zip(jobs, names, phones, strict=True), 101):
        born = _birth_year(rng, job)
        town.people.append(
            Person(
                id=f"R-{number}",
                name=name,
                born=born,
                height_cm=_height(rng, born),
                hair=_hair(rng, born),
                glasses=int(rng.random() < (0.5 if born < 1945 else 0.22)),
                coat=_weighted(rng, words.COATS),
                job=job,
                works_at=works_at,
                street=rng.choice(words.STREETS),
                phone=f"{phone // 100}-{phone % 100:02}",
            )
        )


def _launch_boats(town: Town) -> None:
    rng = town.rng
    fishers = [person for person in town.people if person.job == "fisher"]
    others = [person for person in town.people if person.job not in ("fisher", "pupil")]
    trawlers = 15
    owners = rng.sample(fishers, trawlers) + rng.sample(others, len(words.BOAT_NAMES) - trawlers)
    for number, (name, owner) in enumerate(zip(words.BOAT_NAMES, owners, strict=True), 1):
        kind = "trawler" if number <= trawlers else rng.choice(("sailboat", "dinghy"))
        town.add("boats", f"B-{number:02}", name, kind, owner.id)


def _birth_year(rng: random.Random, job: str) -> int:
    if job == "pupil":
        return rng.randint(1981, 1991)
    if job == "retired":
        return rng.randint(1908, 1936)
    return rng.randint(1938, 1977)


def _height(rng: random.Random, born: int) -> int:
    age = FIRST_DAY.year - born
    if age < 18:
        return round(rng.gauss(112 + 4.2 * (age - 5), 5))
    return max(148, min(203, round(rng.gauss(173, 9))))


def _hair(rng: random.Random, born: int) -> str:
    age = FIRST_DAY.year - born
    if age > 52 and rng.random() < 0.75:
        return "grey"
    weights = words.HAIR if age > 28 else {**words.HAIR, "bald": 0}
    return _weighted(rng, weights)


def _weighted(rng: random.Random, weights: dict[str, int]) -> str:
    return rng.choices(list(weights), list(weights.values()))[0]
