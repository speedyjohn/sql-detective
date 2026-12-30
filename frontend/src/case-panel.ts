import { button, el, plural } from "./dom";
import type { Case, Table } from "./model";
import type { CaseProgress, Entry } from "./progress";

export interface CaseActions {
  takeHint: () => void;
  tryQuery: (sql: string) => void;
  next: (() => void) | null;
}

export function renderCase(
  panel: HTMLElement,
  file: Case,
  progress: CaseProgress,
  actions: CaseActions,
): void {
  const heading = [el("h2", {}, file.title), el("p", { className: "note" }, file.skill)];
  if (progress.isSolved) {
    const score = `Closed after ${plural(progress.queries, "query", "queries")} and ${plural(progress.hints, "hint", "hints")}.`;
    panel.replaceChildren(
      ...heading,
      ...file.epilogue.map((text) => el("p", {}, text)),
      el("p", { className: "note" }, score),
      el(
        "div",
        { className: "actions" },
        actions.next && button("Next case", actions.next, "primary"),
        button("One way to find them", () => actions.tryQuery(file.solution)),
      ),
      !actions.next ? el("p", {}, "That was the last case. The archive stays open, look around.") : "",
    );
    return;
  }

  const hints = file.steps.slice(0, progress.hints).map(({ hint, sql }) =>
    el(
      "li",
      {},
      hint,
      " ",
      button("Run this step", () => actions.tryQuery(sql), "link"),
    ),
  );
  const isLeft = progress.hints < file.steps.length;
  panel.replaceChildren(
    ...heading,
    ...file.story.map((text) => el("p", {}, text)),
    el("ol", { className: "hints" }, ...hints),
    isLeft
      ? button(`Take hint ${progress.hints + 1} of ${file.steps.length}`, actions.takeHint)
      : el("p", { className: "note" }, "Whoever is in all of these results did it."),
  );
}

export function renderTables(panel: HTMLElement, tables: Table[], tryQuery: (sql: string) => void): void {
  panel.replaceChildren(
    ...tables.map(({ name, note, columns }) =>
      el(
        "details",
        { name: "tables" },
        el("summary", {}, el("code", {}, name), el("span", { className: "note" }, note)),
        el(
          "dl",
          {},
          ...columns.map((column) =>
            el("div", {}, el("dt", {}, el("code", {}, column.name)), el("dd", {}, column.note)),
          ),
        ),
        button("Show 20 rows", () => tryQuery(`SELECT * FROM ${name} LIMIT 20;`)),
      ),
    ),
  );
}

export function renderNotebook(panel: HTMLElement, entries: Entry[], tryQuery: (sql: string) => void): void {
  if (entries.length === 0) {
    panel.replaceChildren(
      el("p", { className: "note" }, "Every query you run in this case is written down here."),
    );
    return;
  }
  const items = entries.map(({ sql, rows }) => {
    const entry = button("", () => tryQuery(sql), "entry");
    entry.append(el("code", {}, sql), el("span", { className: "note" }, plural(rows, "row", "rows")));
    return el("li", {}, entry);
  });
  panel.replaceChildren(el("ol", { className: "notebook" }, ...items));
}
