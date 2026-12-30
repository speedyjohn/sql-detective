import { expect, test } from "vitest";
import { Progress } from "./progress";

function shelf(content: string | null = null) {
  return { getItem: () => content, setItem: (_: string, value: string) => void (content = value) };
}

test("survives a reload", () => {
  const storage = shelf();
  new Progress(storage).write("goose", { sql: "SELECT 1", rows: 1 });
  const { notebook, queries } = new Progress(storage).of("goose");
  expect(notebook).toEqual([{ sql: "SELECT 1", rows: 1 }]);
  expect(queries).toBe(1);
});

test("the notebook lists a repeated query once, on top", () => {
  const progress = new Progress(shelf());
  for (const sql of ["a", "b", "a"]) progress.write("goose", { sql, rows: 0 });
  expect(progress.of("goose").notebook.map(({ sql }) => sql)).toEqual(["a", "b"]);
  expect(progress.of("goose").queries).toBe(3);
});

test("a closed case keeps its score", () => {
  const progress = new Progress(shelf());
  progress.write("goose", { sql: "a", rows: 0 });
  progress.update("goose", { isSolved: true });
  progress.write("goose", { sql: "b", rows: 0 });
  expect(progress.of("goose").queries).toBe(1);
});

test("works without storage and with damaged storage", () => {
  const blocked = {
    getItem: () => null,
    setItem: () => {
      throw new Error("full");
    },
  };
  for (const storage of [null, blocked, shelf("{oops"), shelf("null")]) {
    const progress = new Progress(storage);
    progress.write("goose", { sql: "a", rows: 0 });
    expect(progress.of("goose").queries).toBe(1);
  }
});
