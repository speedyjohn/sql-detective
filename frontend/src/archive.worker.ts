import initSqlite from "@sqlite.org/sqlite-wasm";
import { Archive } from "./database";
import type { Result } from "./model";

export interface Question {
  id: number;
  sql: string;
}

export type Answer = { id: number } & ({ result: Result | null; ms: number } | { error: string });

const archive = Promise.all([initSqlite(), download("/data/saltmere.db")]).then(
  ([sqlite, file]) => new Archive(sqlite, file),
);

async function download(url: string): Promise<Uint8Array> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`The archive did not load (${response.status}).`);
  return new Uint8Array(await response.arrayBuffer());
}

async function answer({ id, sql }: Question): Promise<Answer> {
  try {
    const open = await archive;
    const start = performance.now();
    const result = open.run(sql);
    return { id, result, ms: performance.now() - start };
  } catch (error) {
    return { id, error: error instanceof Error ? error.message : String(error) };
  }
}

addEventListener("message", (event: MessageEvent<Question>) => {
  void answer(event.data).then((reply) => postMessage(reply));
});
