export interface Person {
  id: string;
  name: string;
  born: number;
  height_cm: number;
  hair: string;
  glasses: number;
  coat: string;
  job: string;
}

export type Value = string | number | bigint | null | Uint8Array;

export interface Result {
  columns: string[];
  rows: Value[][];
  /** There were more rows than anyone wants to read, the rest was not fetched. */
  isCut: boolean;
}

export interface Table {
  name: string;
  note: string;
  columns: { name: string; note: string }[];
}

export interface Step {
  hint: string;
  sql: string;
  isClue: boolean;
}

export interface Case {
  slug: string;
  title: string;
  skill: string;
  story: string[];
  starter: string;
  steps: Step[];
  solution: string;
  epilogue: string[];
}

export interface CaseBook {
  tables: Table[];
  cases: Case[];
}
