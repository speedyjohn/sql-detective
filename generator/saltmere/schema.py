"""The tables of the archive, with the notes a player sees next to them."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Column:
    name: str
    type: str
    note: str = ""


@dataclass(frozen=True)
class Table:
    name: str
    note: str
    columns: tuple[Column, ...]

    @property
    def ddl(self) -> str:
        columns = ",\n".join(f"  {column.name} {column.type}" for column in self.columns)
        return f"CREATE TABLE {self.name} (\n{columns}\n)"


TABLES = (
    Table(
        "reports",
        "Everything the police wrote down",
        (
            Column("id", "TEXT PRIMARY KEY"),
            Column("filed_at", "TEXT"),
            Column("place_id", "TEXT REFERENCES places(id)"),
            Column("kind", "TEXT", "theft, fraud, complaint, ..."),
            Column("text", "TEXT"),
        ),
    ),
    Table(
        "statements",
        "What witnesses said",
        (
            Column("report_id", "TEXT REFERENCES reports(id)"),
            Column("person_id", "TEXT REFERENCES people(id)"),
            Column("text", "TEXT"),
        ),
    ),
    Table(
        "people",
        "Everyone in town, down to the coat",
        (
            Column("id", "TEXT PRIMARY KEY", "R-101 and up"),
            Column("name", "TEXT"),
            Column("born", "INTEGER", "year"),
            Column("height_cm", "INTEGER"),
            Column("hair", "TEXT", "black, brown, blond, red, grey, bald"),
            Column("glasses", "INTEGER", "1 or 0"),
            Column("coat", "TEXT", "it is cold, everyone has one"),
            Column("job", "TEXT"),
            Column("works_at", "TEXT REFERENCES places(id)"),
            Column("street", "TEXT"),
            Column("phone", "TEXT"),
        ),
    ),
    Table(
        "places",
        "Shops, tram stops, phone boxes and the rest",
        (
            Column("id", "TEXT PRIMARY KEY", "P-01 and up"),
            Column("name", "TEXT"),
            Column("kind", "TEXT", "shop, tram stop, phone box, ..."),
            Column("street", "TEXT"),
            Column("phone", "TEXT"),
        ),
    ),
    Table(
        "rides",
        "Tram cards, logged when someone gets on",
        (
            Column("person_id", "TEXT REFERENCES people(id)", "owner of the card"),
            Column("line", "INTEGER", "1 or 2"),
            Column("stop_id", "TEXT REFERENCES places(id)"),
            Column("at", "TEXT"),
        ),
    ),
    Table(
        "calls",
        "The telephone exchange",
        (
            Column("from_phone", "TEXT"),
            Column("to_phone", "TEXT"),
            Column("started_at", "TEXT"),
            Column("seconds", "INTEGER"),
        ),
    ),
    Table(
        "payments",
        "Tills of all the shops, in crowns",
        (
            Column("person_id", "TEXT REFERENCES people(id)", "who paid"),
            Column("place_id", "TEXT REFERENCES places(id)"),
            Column("at", "TEXT"),
            Column("amount", "REAL"),
            Column("paid_with", "INTEGER", "the note handed over: 5 to 100"),
            Column("served_by", "TEXT REFERENCES people(id)", "who was at the till"),
        ),
    ),
    Table(
        "visits",
        "Tickets and door books: museum, cinema, pool, ...",
        (
            Column("person_id", "TEXT REFERENCES people(id)"),
            Column("place_id", "TEXT REFERENCES places(id)"),
            Column("came_in", "TEXT"),
            Column("went_out", "TEXT"),
        ),
    ),
    Table(
        "loans",
        "Library books",
        (
            Column("person_id", "TEXT REFERENCES people(id)"),
            Column("title", "TEXT"),
            Column("taken_on", "TEXT"),
            Column("returned_on", "TEXT", "NULL while the book is out"),
        ),
    ),
    Table(
        "boats",
        "The harbour register",
        (
            Column("id", "TEXT PRIMARY KEY", "B-01 and up"),
            Column("name", "TEXT"),
            Column("kind", "TEXT", "trawler, sailboat, dinghy"),
            Column("owner_id", "TEXT REFERENCES people(id)"),
        ),
    ),
    Table(
        "sailings",
        "Boats leaving and coming back",
        (
            Column("boat_id", "TEXT REFERENCES boats(id)"),
            Column("left_at", "TEXT"),
            Column("returned_at", "TEXT"),
        ),
    ),
)
