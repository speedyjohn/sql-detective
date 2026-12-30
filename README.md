# SQL Detective

Five small-town crimes to solve with SQL. All 354 people of Saltmere stand in front of you, and every query makes some of them step out of the crowd.

![Each condition in the query leaves fewer people in the light](docs/demo.gif)

The people are drawn from the table: height, hair, glasses and coat are what the archive says. Any query works, as long as somebody's id or name is in the result. When you are sure, click a person and accuse them.

| Case | What it takes |
|---|---|
| The goose is gone | `SELECT`, `WHERE`, `LIKE` |
| A storm for one | `JOIN` |
| One lemon, please | `GROUP BY`, `HAVING`, `NULL` |
| In two places at once | window functions, `WITH` |
| Who held the ladder? | self join, `NOT EXISTS` |

- Hints come one at a time, each with a query that shows how
- A wrong accusation tells you how many clues fit that person
- **Tables** describes all 11 tables, **Notebook** keeps the queries you ran
- Errors are explained in terms of this archive, like which table the missing column belongs to
- `Ctrl+Enter` runs the query, and names are completed as you type

## Running it

You need Node 22+.

```bash
cd frontend
npm install
npm run dev
```

There is no server, `npm run build` makes a static site. Tests: `npm test`.

The archive is an ordinary SQLite file, [saltmere.db](frontend/public/data/saltmere.db), so you can also open it in any other tool.

## How it works

The town is made by a Python program in [generator](generator). It settles people, gives them jobs, and then lets two weeks of November 1998 pass: trams to work, bread, phone calls, library books. Nobody is ever in two places at once, except where a crime needs it.

Each case is one file in [cases](generator/saltmere/cases). It plants the culprit, the evidence and a few people who fit almost everything, before the ordinary days are filled in around them. The clues are SQL queries, and the culprit is whoever turns up in all of them. The build fails if that is not exactly one person, and the tests check that no clue can be skipped.

The browser uses the same clue queries to judge an accusation, so there is no separate list of answers.

To change the town or add a case, you need Python 3.12+:

```bash
cd generator
pip install -e .[dev]
saltmere
pytest
```

SQLite itself runs in the browser as WebAssembly, in a worker. The database is opened read-only, and a query is stopped after 5 seconds.

## Limits

- it is the SQLite dialect, so some functions differ from PostgreSQL or MySQL
- a result ends after 5,000 rows
- progress is kept in the browser and does not move to another one
- the clues are in `cases.json`, reading it is cheating
- `saltmere --seed 7` makes another town with the same crimes. Some seeds put an innocent person in the wrong place, then it says so and stops

Made with [SQLite](https://sqlite.org) (public domain) and [CodeMirror](https://codemirror.net) (MIT). The fonts are Mona Sans and Geist Mono (OFL). All people, places and geese are invented.
