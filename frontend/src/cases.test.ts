import { describe, expect, test } from "vitest";
import { judge } from "./people";
import { cases, everyone, openArchive } from "./town.fixture";

const archive = await openArchive();
const people = everyone(archive);
const known = new Map<string, Set<string>>();

async function peopleIn(sql: string): Promise<Set<string>> {
  const found = known.get(sql) ?? people.in(archive.run(sql));
  known.set(sql, found);
  return found;
}

describe.each(cases)("$title", (file) => {
  test("has exactly one culprit, the one its solution finds", async () => {
    const guilty = [];
    for (const person of people.all) {
      if ((await judge(person, file, peopleIn)).isGuilty) guilty.push(person.id);
    }
    expect(guilty).toEqual([...(await peopleIn(file.solution))]);
    expect(guilty).toHaveLength(1);
  });
});

test("an innocent person hears how many clues fit", async () => {
  const [tallTeacher] = await peopleIn(
    "SELECT id FROM people WHERE height_cm >= 190 AND job LIKE '%teacher%' AND hair <> 'red'",
  );
  const verdict = await judge(people.find(tallTeacher)!, cases[0]!, peopleIn);
  expect(verdict).toEqual({ isGuilty: false, fits: 2, clues: 3 });
});

test("people are found by id or name, in any column", () => {
  expect(people.find(" bertil crook ")?.name).toBe("Bertil Crook");
  expect(people.find("r-101")?.id).toBe("R-101");
  expect(people.find(101)).toBeUndefined();
  expect(people.in(archive.run("SELECT 1, name, id FROM people LIMIT 3")).size).toBe(3);
});
