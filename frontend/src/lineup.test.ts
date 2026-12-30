import { expect, test } from "vitest";
import { arrange } from "./lineup";

const heights = Array.from({ length: 354 }, (_, i) => 110 + ((i * 53) % 90));

test.each([
  [1440, 324],
  [860, 260],
  [390, 210],
  [320, 210],
])("everyone fits on %i x %i", (width, height) => {
  const { spots } = arrange(heights, new Set(), width, height);
  spots.forEach(({ x, y, scale }, i) => {
    expect(x).toBeGreaterThan(0);
    expect(x).toBeLessThan(width);
    expect(y).toBeLessThan(height);
    expect(y - heights[i]! * scale).toBeGreaterThan(0);
  });
  expect(new Set(spots.map(({ x, y }) => `${x},${y}`)).size).toBe(heights.length);
});

test("a few people step to the front, a crowd stays where it is", () => {
  const few = arrange(heights, new Set([5, 9, 300]), 1440, 324);
  expect([...few.front].sort((a, b) => a - b)).toEqual([5, 9, 300]);
  expect(few.hasNames).toBe(true);
  expect(few.spots[5]!.scale).toBeGreaterThan(few.spots[6]!.scale);

  const many = arrange(heights, new Set(heights.slice(0, 40).keys()), 1440, 324);
  expect(many.front).toEqual([]);
});

test("names are left out when there is no room for them", () => {
  const narrow = arrange(heights, new Set([1, 2, 3, 4, 5, 6]), 390, 210);
  expect(narrow.front).toHaveLength(6);
  expect(narrow.hasNames).toBe(false);
});
