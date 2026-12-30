import { expect, test } from "vitest";
import { explain } from "./explain";
import { openArchive, tables } from "./town.fixture";

const archive = await openArchive();

/** What the player reads after a query that fails. */
function complaint(sql: string): string {
  try {
    archive.run(sql);
  } catch (error) {
    return explain((error as Error).message, tables);
  }
  throw new Error("The query was fine.");
}

test("returns columns and rows", () => {
  const result = archive.run("SELECT name, height_cm FROM people WHERE name = 'Bertil Crook'");
  expect(result).toEqual({ columns: ["name", "height_cm"], rows: [["Bertil Crook", 194]], isCut: false });
});

test("keeps the last result of several statements", () => {
  expect(archive.run("SELECT 1; -- one\nSELECT 2 AS two; /* the end */ ;")?.columns).toEqual(["two"]);
});

test("has nothing to say to an empty query", () => {
  for (const sql of ["", "  \n", "-- later", ";", "/* open"]) expect(archive.run(sql)).toBeNull();
});

test("tells columns even when there are no rows", () => {
  expect(archive.run("SELECT id FROM people WHERE 0")).toEqual({ columns: ["id"], rows: [], isCut: false });
});

test("stops reading after 5,000 rows", () => {
  const result = archive.run("SELECT 1 FROM rides, places");
  expect(result?.rows).toHaveLength(5000);
  expect(result?.isCut).toBe(true);
});

test.each([
  "DROP TABLE people",
  "DELETE FROM reports",
  "UPDATE people SET hair = 'red'",
  "CREATE TABLE notes (text)",
])("refuses to change anything: %s", (sql) => {
  expect(complaint(sql)).toMatch(/read-only/);
  expect(archive.run("SELECT COUNT(*) FROM people")?.rows).toEqual([[354]]);
});

test("gives up on an endless query and stays usable", async () => {
  const hasty = await openArchive(50);
  const endless = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT MAX(x) FROM n";
  expect(() => hasty.run(endless)).toThrow(/interrupt/);
  expect(hasty.run("SELECT 1")?.rows).toEqual([[1]]);
});

test("explains mistakes", () => {
  expect(complaint('SELECT * FROM people WHERE hair = "red"')).toMatch(/single quotes: 'red'/);
  expect(complaint("SELECT * FROM people WHERE hair = red")).toMatch(/single quotes: 'red'/);
  expect(complaint("SELECT * FROM suspects")).toMatch(/no table called suspects. There are reports,/);
  expect(complaint("SELECT coat FROM rides")).toMatch(/coat belongs to people/);
  expect(complaint("SELECT person_id FROM rides JOIN visits")).toMatch(/like statements\.person_id/);
  expect(complaint("SELECT job FROM people WHERE COUNT(*) > 3 GROUP BY job")).toMatch(/HAVING/);
  expect(complaint("SELECT * FORM people")).toMatch(/before "FORM"/);
  expect(complaint("SELECT * FROM")).toMatch(/too early/);
  expect(complaint("SELECT nope(1)")).toBe("no such function: nope");
});
