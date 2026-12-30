import { button, el } from "./dom";
import type { Person, Result, Value } from "./model";
import type { People } from "./people";

const PAGE = 200;
const LONG_TEXT = 60;

/** A table where everybody who lives in town can be clicked. */
export function showResult(
  parent: HTMLElement,
  { columns, rows }: Result,
  people: People,
  onPick: (person: Person) => void,
): void {
  const body = el("tbody");
  const fill = (value: Value) => {
    const person = people.find(value);
    if (person)
      return el(
        "td",
        {},
        button(String(value), () => onPick(person), "person"),
      );
    if (value === null) return el("td", { className: "null" }, "NULL");
    const text = value instanceof Uint8Array ? `${value.length} bytes` : String(value);
    const isNumber = typeof value === "number" || typeof value === "bigint";
    return el("td", { className: isNumber ? "number" : text.length > LONG_TEXT ? "long" : "" }, text);
  };
  const cell = (value: Value, i: number) => {
    const filled = fill(value);
    filled.dataset.column = columns[i];
    return filled;
  };
  const more = button("", () => addPage(), "quiet");
  const addPage = () => {
    const done = body.childElementCount;
    body.append(...rows.slice(done, done + PAGE).map((row) => el("tr", {}, ...row.map(cell))));
    const left = rows.length - body.childElementCount;
    more.hidden = left === 0;
    more.textContent = `Show ${Math.min(PAGE, left)} more`;
  };
  addPage();

  const isNumeric = columns.map((_, i) => typeof rows.find((row) => row[i] !== null)?.[i] === "number");
  const heads = columns.map((name, i) =>
    el("th", { scope: "col", className: isNumeric[i] ? "number" : "" }, name),
  );
  // On a phone, a table with long texts turns into a list of records.
  const className = body.querySelector(".long") ? "records" : "";
  parent.replaceChildren(el("table", { className }, el("thead", {}, el("tr", {}, ...heads)), body), more);
  parent.scrollTo(0, 0);
}
