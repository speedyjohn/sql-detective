import type { Table } from "./model";

/** Says what an SQLite error means in this archive. */
export function explain(message: string, tables: Table[]): string {
  const error = message.replace(/^SQLITE_\w+(: sqlite3 result code \d+)?: /, "");
  const name = error.match(/: "?([^\s"]+)/)?.[1] ?? "";

  if (/interrupted/i.test(error)) {
    return "This query ran for 5 seconds and was stopped. The usual reason is a JOIN without ON.";
  }
  if (/readonly|authorized/i.test(error)) {
    return "The archive is read-only. You can look at everything and change nothing.";
  }
  if (/no such table/.test(error)) {
    return `There is no table called ${name}. There are ${tables.map((table) => table.name).join(", ")}.`;
  }
  const column = name.split(".").pop();
  const homes = tables.filter((table) => table.columns.some((other) => other.name === column));
  if (/no such column/.test(error)) {
    return homes.length > 0
      ? `The column ${column} belongs to ${homes.map((table) => table.name).join(", ")}. Is that table in the query?`
      : `There is no column called ${name}. If it is a text, put it in single quotes: '${name}'.`;
  }
  if (/ambiguous column name/.test(error)) {
    return `More than one table here has a column ${name}. Say which one you mean, like ${homes[0]?.name ?? "table"}.${name}.`;
  }
  if (/misuse of aggregate/.test(error)) {
    return "WHERE looks at single rows and cannot count. Put conditions on a count into HAVING.";
  }
  if (/incomplete input/.test(error)) return "The query stops too early, something is missing at the end.";
  const near = error.match(/near "(.*)": syntax error/s)?.[1];
  if (near) return `Something is wrong at or just before "${near}".`;
  return error;
}
