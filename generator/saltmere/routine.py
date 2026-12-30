"""Two ordinary weeks. Everything here is noise that the cases hide in."""

import random
from datetime import datetime, timedelta

from . import vocabulary as words
from .town import DAYS, FIRST_DAY, Person, Place, Town, next_tram

NOTES = (5, 10, 20, 50, 100)
OPEN_TO_VISIT = {
    "Museum of Knots": (10, 16),
    "Saltmere Library": (9, 18),
    "Rialto Cinema": (17, 20),
    "Tidal Baths": (7, 19),
    "Town Hall": (9, 15),
}


def live(town: Town) -> None:
    habits = {person.id: town.rng.randint(6 * 60 + 20, 8 * 60 + 40) for person in town.people}
    for day in range(DAYS):
        date = FIRST_DAY + timedelta(days=day)
        for person in town.people:
            if person.works_at and date.weekday() < 5:
                _commute(town, person, date, habits[person.id])
            _errands(town, person, date)
    _gossip(town)
    _borrow_books(town)
    _go_fishing(town)


def _at(date: datetime, minutes: int) -> datetime:
    return date + timedelta(minutes=minutes)


def _commute(town: Town, person: Person, date: datetime, habit: int) -> None:
    work = next(place for place in town.places if place.id == person.works_at)
    if work.street == person.street or town.rng.random() < 0.15:
        return
    leaves = _at(date, habit + town.rng.randint(-15, 15))
    for street, at in ((person.street, leaves), (work.street, leaves + timedelta(hours=9))):
        _ride_if_free(town, person, street, at)


def _ride_if_free(town: Town, person: Person, street: str, at: datetime) -> None:
    tram = next_tram(street, at)
    if town.is_free(person, tram, tram):
        town.ride(person, street, tram)


def _errands(town: Town, person: Person, date: datetime) -> None:
    rng = town.rng
    if rng.random() < 0.8 and date.weekday() < 6:
        shop = rng.choice([place for place in town.places if place.kind == "shop"])
        at = _at(date, rng.randint(8 * 60, 19 * 60))
        if town.is_free(person, at, at):
            amount = _price(rng, shop)
            town.pay(person, shop, at, amount, _note(rng, amount))
    if rng.random() < 0.2:
        place = town.place(rng.choice(list(OPEN_TO_VISIT)), None)
        opens, last_entry = OPEN_TO_VISIT[place.name]
        start = _at(date, rng.randint(opens * 60, last_entry * 60 + 30))
        end = start + timedelta(
            minutes=rng.randint(100, 135) if place.kind == "cinema" else rng.randint(20, 110)
        )
        if town.is_free(person, start, end):
            town.visit(person, place, start, end)
            if place.street != person.street:
                _ride_if_free(town, person, place.street, end + timedelta(minutes=13))


def _price(rng: random.Random, shop: Place) -> float:
    low, high = words.SHOP_PRICES[shop.name]
    return round(rng.triangular(low, high, low + (high - low) * 0.2) * 2) / 2


def _note(rng: random.Random, amount: float) -> int:
    enough = [note for note in NOTES if note >= amount]
    return enough[min(int(rng.expovariate(1.4)), len(enough) - 1)]


def _gossip(town: Town) -> None:
    """Friends of people with a part in a case never have a part themselves, so no case gets a false link."""
    rng = town.rng
    bystanders = [person for person in town.people if person.id not in town.cast]
    for person in town.people:
        friends = rng.sample(bystanders, 4)
        for _ in range(rng.randint(2, 12)):
            friend = rng.choice(friends)
            at = FIRST_DAY + timedelta(minutes=rng.randrange(DAYS * 24 * 60))
            if friend is not person and 7 <= at.hour < 22:
                pair = [person.phone, friend.phone]
                rng.shuffle(pair)
                town.call(*pair, at, int(rng.expovariate(1 / 240)) + 8)
        if rng.random() < 0.5:
            office = rng.choice(
                [place for place in town.places if place.kind not in ("tram stop", "phone box")]
            )
            at = FIRST_DAY + timedelta(days=rng.randrange(DAYS), minutes=rng.randint(8 * 60, 18 * 60))
            town.call(person.phone, office.phone, at, int(rng.expovariate(1 / 90)) + 8)


def _borrow_books(town: Town) -> None:
    rng = town.rng
    for person in town.people:
        if person.id in town.cast:
            continue
        for title in rng.sample(words.TITLES, rng.choice((0, 0, 1, 1, 2, 3))):
            taken = FIRST_DAY - timedelta(days=rng.randint(-10, 60))
            back = taken + timedelta(days=rng.randint(4, 30))
            is_back = back < FIRST_DAY + timedelta(days=DAYS)
            town.add("loans", person.id, title, _date(taken), _date(back) if is_back else None)


def _date(at: datetime) -> str:
    return at.strftime("%Y-%m-%d")


def _go_fishing(town: Town) -> None:
    rng = town.rng
    for boat_id, _, kind, owner_id in town.rows["boats"]:
        owner = next(person for person in town.people if person.id == owner_id)
        for day in range(DAYS):
            date = FIRST_DAY + timedelta(days=day)
            # The storm warning belongs to the case "Storm in a teacup".
            if date.day == 6 or rng.random() > (0.6 if kind == "trawler" else 0.2):
                continue
            left = _at(date, rng.randint(4 * 60 + 30, 9 * 60))
            back = left + timedelta(minutes=rng.randint(150, 540))
            if town.is_free(owner, left, back):
                town.keep_free(owner, left, back)
                town.add("sailings", boat_id, left, back)
