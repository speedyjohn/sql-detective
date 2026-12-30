import type { Database, Sqlite3Static } from "@sqlite.org/sqlite-wasm";
import type { Result, Value } from "./model";

const MAX_ROWS = 5000;
const STEPS_BETWEEN_CHECKS = 20_000;

/** A read-only SQLite database that gives up on queries which take too long. */
export class Archive {
  private readonly db: Database;
  private deadline = 0;

  constructor(
    private readonly sqlite: Sqlite3Static,
    file: Uint8Array,
    private readonly patienceMs = 5000,
  ) {
    const { capi, wasm } = sqlite;
    this.db = new sqlite.oo1.DB();
    const size = file.byteLength;
    const flags = capi.SQLITE_DESERIALIZE_READONLY | capi.SQLITE_DESERIALIZE_FREEONCLOSE;
    this.db.checkRc(
      capi.sqlite3_deserialize(this.db, "main", wasm.allocFromTypedArray(file), size, size, flags),
    );
    const isLate = () => (Date.now() > this.deadline ? 1 : 0);
    capi.sqlite3_progress_handler(this.db, STEPS_BETWEEN_CHECKS, isLate, 0);
  }

  /** Runs every statement and returns the rows of the last one that has any columns. */
  run(sql: string): Result | null {
    this.deadline = Date.now() + this.patienceMs;
    let result: Result | null = null;
    let rest = sql;
    while (!isBlank(rest)) {
      const statement = this.db.prepare(rest);
      try {
        rest = rest.slice(this.sqlite.capi.sqlite3_sql(statement).length);
        if (statement.columnCount === 0) {
          statement.step();
          continue;
        }
        const rows: Value[][] = [];
        while (rows.length <= MAX_ROWS && statement.step()) rows.push(statement.get([]) as Value[]);
        const isCut = rows.length > MAX_ROWS;
        result = { columns: statement.getColumnNames([]), rows: rows.slice(0, MAX_ROWS), isCut };
      } finally {
        statement.finalize();
      }
    }
    return result;
  }
}

/** SQLite refuses to prepare a text that has only spaces and comments in it. */
function isBlank(sql: string): boolean {
  return /^(\s|;|--[^\n]*(\n|$)|\/\*[\s\S]*?(\*\/|$))*$/.test(sql);
}
