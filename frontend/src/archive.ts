import type { Answer, Question } from "./archive.worker";
import type { Result } from "./model";

type Reply = { result: Result | null; ms: number };

/** The database lives in a worker, so a slow query never freezes the page. */
export class ArchiveClient {
  private readonly worker = new Worker(new URL("./archive.worker.ts", import.meta.url), { type: "module" });
  private readonly waiting = new Map<
    number,
    { resolve: (reply: Reply) => void; reject: (e: Error) => void }
  >();
  private lastId = 0;

  constructor() {
    this.worker.addEventListener("message", ({ data }: MessageEvent<Answer>) => {
      const asked = this.waiting.get(data.id);
      this.waiting.delete(data.id);
      if ("error" in data) asked?.reject(new Error(data.error));
      else asked?.resolve(data);
    });
    this.worker.addEventListener("error", () => {
      for (const { reject } of this.waiting.values()) reject(new Error("The database could not start."));
      this.waiting.clear();
    });
  }

  ask(sql: string): Promise<Reply> {
    const question: Question = { id: ++this.lastId, sql };
    return new Promise((resolve, reject) => {
      this.waiting.set(question.id, { resolve, reject });
      this.worker.postMessage(question);
    });
  }

  async askFor<Row>(sql: string): Promise<Row[]> {
    const { result } = await this.ask(sql);
    if (!result) return [];
    return result.rows.map(
      (row) => Object.fromEntries(result.columns.map((column, i) => [column, row[i]])) as Row,
    );
  }
}
