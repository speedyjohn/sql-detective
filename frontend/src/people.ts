import type { Case, Person, Result } from "./model";

/** Knows everyone in town by id and by name. */
export class People {
  private readonly byKey = new Map<string, Person>();

  constructor(readonly all: Person[]) {
    for (const person of all) {
      this.byKey.set(person.id.toLowerCase(), person);
      this.byKey.set(person.name.toLowerCase(), person);
    }
  }

  find(idOrName: unknown): Person | undefined {
    return typeof idOrName === "string" ? this.byKey.get(idOrName.trim().toLowerCase()) : undefined;
  }

  /** Everyone mentioned in a result, no matter in which column. */
  in(result: Result | null): Set<string> {
    const found = new Set<string>();
    for (const row of result?.rows ?? []) {
      for (const value of row) {
        const person = this.find(value);
        if (person) found.add(person.id);
      }
    }
    return found;
  }
}

export interface Verdict {
  isGuilty: boolean;
  fits: number;
  clues: number;
}

/** There is no list of answers: guilty is whoever turns up in every clue. */
export async function judge(
  person: Person,
  { steps }: Case,
  peopleIn: (sql: string) => Promise<Set<string>>,
): Promise<Verdict> {
  const clues = await Promise.all(steps.filter((step) => step.isClue).map((step) => peopleIn(step.sql)));
  const fits = clues.filter((clue) => clue.has(person.id)).length;
  return { isGuilty: fits === clues.length, fits, clues: clues.length };
}
