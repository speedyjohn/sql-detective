import {
  autocompletion,
  closeBrackets,
  closeBracketsKeymap,
  completionKeymap,
} from "@codemirror/autocomplete";
import { defaultKeymap, history, historyKeymap } from "@codemirror/commands";
import { sql, SQLite } from "@codemirror/lang-sql";
import { bracketMatching, HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { Compartment, EditorState, Prec } from "@codemirror/state";
import { drawSelection, EditorView, keymap } from "@codemirror/view";
import { tags } from "@lezer/highlight";
import type { Table } from "./model";

const colors = HighlightStyle.define([
  { tag: tags.keyword, color: "var(--accent)" },
  { tag: [tags.string, tags.number, tags.bool, tags.null], color: "var(--text-value)" },
  { tag: tags.comment, color: "var(--muted)" },
]);

export class Editor {
  onRun: () => void = () => undefined;
  onChange: (text: string) => void = () => undefined;

  private readonly view: EditorView;
  private readonly language = new Compartment();

  constructor(parent: HTMLElement) {
    const run = () => {
      this.onRun();
      return true;
    };
    this.view = new EditorView({
      parent,
      state: EditorState.create({
        extensions: [
          Prec.highest(keymap.of([{ key: "Mod-Enter", run }])),
          keymap.of([...closeBracketsKeymap, ...completionKeymap, ...historyKeymap, ...defaultKeymap]),
          history(),
          drawSelection(),
          closeBrackets(),
          bracketMatching(),
          autocompletion({ icons: false }),
          this.language.of(sql({ dialect: SQLite })),
          syntaxHighlighting(colors),
          EditorView.lineWrapping,
          EditorView.contentAttributes.of({ "aria-label": "SQL query", autocapitalize: "off" }),
          EditorView.updateListener.of((update) => {
            if (update.docChanged) this.onChange(this.text);
          }),
        ],
      }),
    });
  }

  get text(): string {
    return this.view.state.doc.toString();
  }

  /** Replaces the whole query. Undo brings the old one back. */
  set text(text: string) {
    this.view.dispatch({ changes: { from: 0, to: this.view.state.doc.length, insert: text } });
  }

  /** From here on the editor completes names of these tables and columns. */
  learn(tables: Table[]): void {
    const schema = Object.fromEntries(tables.map(({ name, columns }) => [name, columns.map((c) => c.name)]));
    const language = sql({ dialect: SQLite, schema, upperCaseKeywords: true });
    this.view.dispatch({ effects: this.language.reconfigure(language) });
  }
}
