export interface Entry {
  sql: string;
  rows: number;
}

export interface CaseProgress {
  draft: string | null;
  notebook: Entry[];
  hints: number;
  queries: number;
  isSolved: boolean;
}

const KEY = "sql-detective";
const NOTEBOOK_SIZE = 50;

type Shelf = Pick<Storage, "getItem" | "setItem">;

/** What was tried and solved, kept in this browser. Without storage it lasts until the page is closed. */
export class Progress {
  private readonly cases: Record<string, CaseProgress>;

  constructor(private readonly shelf: Shelf | null = browserStorage()) {
    this.cases = this.load();
  }

  of(slug: string): CaseProgress {
    return (this.cases[slug] ??= { draft: null, notebook: [], hints: 0, queries: 0, isSolved: false });
  }

  update(slug: string, change: Partial<CaseProgress>): void {
    Object.assign(this.of(slug), change);
    try {
      this.shelf?.setItem(KEY, JSON.stringify(this.cases));
    } catch {
      // The storage is full or blocked, the game goes on without it.
    }
  }

  /** The newest query is on top, and one that is run again moves up instead of repeating. */
  write(slug: string, entry: Entry): void {
    const { notebook, queries, isSolved } = this.of(slug);
    const others = notebook.filter(({ sql }) => sql !== entry.sql);
    this.update(slug, {
      notebook: [entry, ...others].slice(0, NOTEBOOK_SIZE),
      queries: isSolved ? queries : queries + 1,
    });
  }

  private load(): Record<string, CaseProgress> {
    try {
      return (JSON.parse(this.shelf?.getItem(KEY) ?? "{}") ?? {}) as Record<string, CaseProgress>;
    } catch {
      return {};
    }
  }
}

function browserStorage(): Storage | null {
  try {
    return localStorage;
  } catch {
    return null;
  }
}
