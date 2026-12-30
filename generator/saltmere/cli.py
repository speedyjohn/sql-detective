import argparse
from pathlib import Path

from .archive import SEED, BrokenCase, build, write

DATA = Path(__file__).parents[2] / "frontend" / "public" / "data"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the archive of Saltmere and the cases.")
    parser.add_argument("--seed", type=int, default=SEED, help="another seed is another town, same crimes")
    parser.add_argument("--out", type=Path, default=DATA)
    args = parser.parse_args()

    try:
        db = build(args.seed)
    except BrokenCase as error:
        parser.error(f"{error}, try another seed")
    write(db, args.out)
    for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
        print(f"{db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:6} {table}")
    print(f"Saved to {args.out}")
