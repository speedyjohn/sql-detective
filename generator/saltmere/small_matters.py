"""Other things that happened. None of them matter, which is the point."""

from .town import Town, moment

REPORTS = (
    (1, "10:20", "Linden Park", "complaint", "A swan has taken over bench number 4. It was asked to leave."),
    (
        1,
        "19:45",
        "Rialto Cinema",
        "complaint",
        "Man in row 7 laughed at the wrong moments. No law against it.",
    ),
    (2, "08:10", "Tram Depot", "lost and found", "Left on line 2: one accordion, one left boot, one speech."),
    (
        2,
        "16:30",
        "Marginalia Books",
        "theft",
        "A cookbook was stolen. It came back an hour later with a note: too salty.",
    ),
    (
        4,
        "07:55",
        "Cannery Row",
        "noise",
        "Someone practises the trumpet at dawn. Neighbours say it is getting better.",
    ),
    (
        4,
        "13:15",
        "Swan Pharmacy",
        "complaint",
        "Two customers argued about who was first. Both had forgotten what they needed.",
    ),
    (
        5,
        "11:00",
        "School Hill",
        "accident",
        "A snowman was built without snow. The caretaker wants his buckets back.",
    ),
    (
        5,
        "18:40",
        "Harbour Square",
        "lost and found",
        "A parrot was handed in. It knows one phone number and will not stop.",
    ),
    (
        7,
        "09:05",
        "Town Hall",
        "complaint",
        "The clock on the tower is four minutes fast. The mayor says everyone else is slow.",
    ),
    (
        7,
        "21:30",
        "Tidal Baths",
        "accident",
        "The pool turned green overnight. It was algae. The poet who wrote about it was warned.",
    ),
    (
        9,
        "12:50",
        "Thistle Flowers",
        "theft",
        "Forty tulips are missing. A man with forty tulips was seen, but he was getting married.",
    ),
    (10, "08:35", "Cafe Tramway", "fraud", "The soup of the day has been the same soup since Thursday."),
    (
        10,
        "17:20",
        "North Gate",
        "lost and found",
        "Found: a map of Saltmere with one cross on it. It marks the place where the map was found.",
    ),
    (
        11,
        "06:50",
        "Fish Quay",
        "noise",
        "A foghorn went off for an hour. There was no fog and, it turned out, no foghorn.",
    ),
    (12, "14:05", "Museum of Knots", "accident", "Exhibit 12 came undone. The curator is taking it badly."),
    (
        13,
        "15:10",
        "Bolt Hardware",
        "complaint",
        "A customer returned a ladder because it was too long. It is the same length as before.",
    ),
)


def report_all(town: Town) -> None:
    for day, time, where, kind, text in REPORTS:
        place = next(place for place in town.places if place.name == where)
        town.report(moment(day, time), place, kind, text)
