import "@fontsource-variable/geist-mono";
import "@fontsource-variable/mona-sans/wdth.css";
import "./style.css";
import { ArchiveClient } from "./archive";
import { renderCase, renderNotebook, renderTables } from "./case-panel";
import { Crowd } from "./crowd";
import { button, byId, el, plural } from "./dom";
import { Editor } from "./editor";
import { explain } from "./explain";
import type { Case, CaseBook, Person, Result } from "./model";
import { judge, People } from "./people";
import { Progress } from "./progress";
import { showResult } from "./result-view";
import { setUpTabs } from "./tabs";

const archive = new ArchiveClient();
const editor = new Editor(byId("editor"));
const progress = new Progress();
const openTab = setUpTabs(document.querySelector<HTMLElement>("[role=tablist]")!);
const suspect = byId<HTMLInputElement>("suspect");
const runButton = byId<HTMLButtonElement>("run");
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.userAgent);

async function loadCaseBook(): Promise<CaseBook> {
  const response = await fetch("/data/cases.json");
  if (!response.ok) throw new Error(`The case files did not load (${response.status}).`);
  return (await response.json()) as CaseBook;
}

function play({ tables, cases }: CaseBook, people: People): void {
  const crowd = new Crowd(byId<HTMLCanvasElement>("crowd"), byId("who"), people.all);
  let current = cases[0]!;
  let lastRun = 0;

  const peopleIn = async (sql: string) => people.in((await archive.ask(sql)).result);

  function showPeople(ids: Set<string>, result: Result | null): void {
    crowd.show(ids);
    const all = plural(people.all.length, "person lives", "people live");
    byId("count").textContent =
      ids.size > 0
        ? `${ids.size} of ${people.all.length} people ${ids.size === 1 ? "is" : "are"} in this result`
        : result
          ? "Nobody from town is in this result"
          : `${all} in Saltmere`;
  }

  async function run(): Promise<void> {
    const turn = ++lastRun;
    const { slug } = current;
    const sql = editor.text.trim();
    byId("outcome").textContent = "";
    const patience = setTimeout(() => (byId("outcome").textContent = "Still looking..."), 400);
    try {
      const { result, ms } = await archive.ask(sql);
      if (turn !== lastRun) return;
      byId("outcome").className = "";
      if (!result) {
        byId("outcome").textContent = "There is no query here yet. Try SELECT * FROM reports;";
        return;
      }
      showPeople(people.in(result), result);
      showResult(byId("result"), result, people, choose);
      const rows = result.isCut ? "The first 5,000 rows" : plural(result.rows.length, "row", "rows");
      byId("outcome").textContent = `${rows}, ${Math.max(1, Math.round(ms))} ms`;
      progress.write(slug, { sql, rows: result.rows.length });
      renderNotes();
    } catch (error) {
      if (turn !== lastRun) return;
      byId("outcome").className = "error";
      byId("outcome").textContent = explain(error instanceof Error ? error.message : String(error), tables);
    } finally {
      clearTimeout(patience);
    }
  }

  function tryQuery(sql: string): void {
    editor.text = sql;
    void run();
  }

  function choose(person: Person): void {
    suspect.value = person.name;
    crowd.mark(person.id);
    byId("verdict").textContent = "";
  }

  async function accuse(): Promise<void> {
    const person = people.find(suspect.value);
    if (!person) {
      byId("verdict").textContent = suspect.value.trim()
        ? "Nobody in Saltmere has this name or id."
        : "Type a name or an id, or click someone in the crowd.";
      suspect.focus();
      return;
    }
    const file = current;
    const { isGuilty, fits, clues } = await judge(person, file, peopleIn);
    if (file !== current) return;
    if (!isGuilty) {
      const matched = clues === 1 ? "The clues point at someone else" : `${fits} of ${clues} clues fit`;
      byId("verdict").textContent = `${person.name} did not do it. ${matched}.`;
      return;
    }
    progress.update(file.slug, { isSolved: true });
    render();
    openTab(byId("tab-case"));
    byId("panel-case").scrollTo(0, 0);
    byId("panel-case").querySelector("button")?.focus();
    showPeople(new Set([person.id]), null);
    byId("count").textContent = "Case closed";
  }

  function openCase(file: Case): void {
    const hadFocus = document.activeElement !== document.body;
    current = file;
    lastRun++;
    history.replaceState(null, "", `#${file.slug}`);
    suspect.value = "";
    crowd.mark(null);
    byId("verdict").textContent = "";
    editor.text = progress.of(file.slug).draft ?? file.starter;
    openTab(byId("tab-case"));
    byId("panel-case").scrollTo(0, 0);
    render();
    void preview();
    if (hadFocus) byId("cases").querySelector<HTMLElement>("[aria-current]")!.focus({ preventScroll: true });
  }

  /** Shows what the query in the editor finds, without counting it as one of the player's. */
  async function preview(): Promise<void> {
    const turn = lastRun;
    byId("outcome").className = "";
    byId("outcome").textContent = "";
    const reply = await archive.ask(editor.text).catch(() => null);
    if (turn !== lastRun) return;
    const result = reply?.result ?? null;
    showPeople(people.in(result), result);
    if (result) showResult(byId("result"), result, people, choose);
    else byId("result").replaceChildren();
  }

  function renderNotes(): void {
    renderNotebook(byId("panel-notebook"), progress.of(current.slug).notebook, tryQuery);
  }

  function render(): void {
    const state = progress.of(current.slug);
    const next = cases[cases.indexOf(current) + 1];
    renderCase(byId("panel-case"), current, state, {
      takeHint: () => {
        progress.update(current.slug, { hints: state.hints + 1 });
        render();
        byId("panel-case").scrollTo(0, byId("panel-case").scrollHeight);
        byId("panel-case").querySelector<HTMLElement>(".hints li:last-child button")!.focus();
      },
      tryQuery,
      next: next ? () => openCase(next) : null,
    });
    renderNotes();
    byId("accuse").hidden = state.isSolved;
    byId("cases").replaceChildren(
      ...cases.map((file, index) => {
        const { isSolved } = progress.of(file.slug);
        const link = button("", () => openCase(file));
        link.append(el("span", {}, isSolved ? "✓" : String(index + 1)), el("span", {}, file.title));
        link.ariaLabel = `Case ${index + 1}: ${file.title}${isSolved ? ", closed" : ""}`;
        link.ariaCurrent = file === current ? "true" : null;
        return link;
      }),
    );
  }

  editor.learn(tables);
  editor.onRun = () => void run();
  editor.onChange = (draft) => progress.update(current.slug, { draft });
  crowd.onPick = choose;
  runButton.addEventListener("click", () => void run());
  runButton.disabled = false;
  suspect.addEventListener("input", () => crowd.mark(people.find(suspect.value)?.id ?? null));
  byId("accuse").addEventListener("submit", (event) => {
    event.preventDefault();
    void accuse();
  });
  byId("everyone").append(...people.all.map(({ name, id }) => el("option", { value: name }, id)));
  renderTables(byId("panel-tables"), tables, tryQuery);

  const linked = () => cases.find(({ slug }) => `#${slug}` === location.hash);
  addEventListener("hashchange", () => {
    const file = linked();
    if (file && file !== current) openCase(file);
  });
  openCase(linked() ?? cases.find(({ slug }) => !progress.of(slug).isSolved) ?? current);
}

runButton.querySelector("kbd")!.textContent = IS_MAC ? "⌘ Enter" : "Ctrl Enter";
Promise.all([loadCaseBook(), archive.askFor<Person>("SELECT * FROM people"), document.fonts.ready])
  .then(([book, everyone]) => play(book, new People(everyone)))
  .catch((error: unknown) => {
    const reason = error instanceof Error ? error.message : String(error);
    byId("count").textContent = `${reason} Reload the page to try again.`;
  });
