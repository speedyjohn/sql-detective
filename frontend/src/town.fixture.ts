import { readFileSync } from "node:fs";
import initSqlite from "@sqlite.org/sqlite-wasm";
import { Archive } from "./database";
import type { CaseBook, Person } from "./model";
import { People } from "./people";

const data = new URL("../public/data/", import.meta.url);

export const { tables, cases } = JSON.parse(readFileSync(new URL("cases.json", data), "utf8")) as CaseBook;

export async function openArchive(patienceMs?: number): Promise<Archive> {
  return new Archive(
    await initSqlite(),
    new Uint8Array(readFileSync(new URL("saltmere.db", data))),
    patienceMs,
  );
}

export function everyone(archive: Archive): People {
  const { columns, rows } = archive.run("SELECT * FROM people")!;
  const toPerson = (row: unknown[]) => Object.fromEntries(columns.map((name, i) => [name, row[i]]));
  return new People(rows.map((row) => toPerson(row) as unknown as Person));
}
