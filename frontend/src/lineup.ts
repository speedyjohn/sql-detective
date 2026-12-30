export interface Spot {
  x: number;
  y: number;
  scale: number;
  /** From 0 in the last row to 1 in the first. */
  nearness: number;
}

export interface Lineup {
  spots: Spot[];
  /** Indexes of the people who stand in front, from left to right. */
  front: number[];
  hasNames: boolean;
}

const LABEL_WIDTH = 104;
const NAMES_BELOW = 34;
const TEXT_ABOVE = 28;
const MIN_FRONT_WIDTH = 34;

/**
 * Places everyone for a group photo: rows of overlapping people, the tall ones at the back.
 * A handful of chosen people leave their rows and stand in front.
 */
export function arrange(heights: number[], chosen: Set<number>, width: number, height: number): Lineup {
  const tall = Math.min(92, height * 0.3);
  const scale = tall / 180;
  const inFront = tall * 1.62;
  const step = tall * 0.3;
  const margin = tall * 0.25;
  const rows = Math.ceil((heights.length * step) / (width - margin * 2));
  const perRow = Math.ceil(heights.length / rows);
  const floor = height - NAMES_BELOW;
  const depth = rows > 1 ? Math.min(tall * 0.36, (floor - TEXT_ABOVE - tall * 1.12) / (rows - 1)) : 0;

  const spots: Spot[] = new Array(heights.length);
  const order = heights
    .map((cm, index) => ({ index, rank: cm + ((index * 37) % 23) }))
    .sort((a, b) => b.rank - a.rank);
  order.forEach(({ index }, place) => {
    const row = Math.floor(place / perRow);
    const inRow = row === rows - 1 ? heights.length - row * perRow : perRow;
    const gap = (width - margin * 2) / inRow;
    // Neighbours in the photo are not neighbours in height, or every row would be a slope.
    const column = ((place % perRow) * coprime(inRow)) % inRow;
    spots[index] = {
      x: margin + gap * (column + 0.5 + (row % 2 ? 0.2 : -0.2)),
      y: floor - depth * (rows - 1 - row),
      scale,
      nearness: rows > 1 ? row / (rows - 1) : 1,
    };
  });

  const count = chosen.size;
  const hasNames = count > 0 && count * LABEL_WIDTH <= width;
  const fits = count > 0 && count * MIN_FRONT_WIDTH <= width && count <= 16;
  const front = fits ? [...chosen].sort((a, b) => spots[a]!.x - spots[b]!.x) : [];
  const gap = Math.min(150, width / Math.max(1, count));
  front.forEach((index, place) => {
    spots[index] = {
      x: width / 2 + gap * (place - (count - 1) / 2),
      y: floor,
      scale: inFront / 180,
      nearness: 1,
    };
  });
  return { spots, front, hasNames: hasNames && front.length > 0 };
}

function coprime(count: number): number {
  const divides = (a: number, b: number): number => (b === 0 ? a : divides(b, a % b));
  let step = Math.max(1, Math.round(count * 0.38));
  while (divides(count, step) !== 1) step++;
  return step;
}
