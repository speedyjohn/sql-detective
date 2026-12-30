import type { Person } from "./model";

const COATS: Record<string, string> = {
  navy: "#33539b",
  grey: "#8a93a3",
  brown: "#8b5e3f",
  green: "#3d7d5b",
  yellow: "#e3b23c",
  red: "#c0423f",
  white: "#e6e4dc",
};
const HAIR: Record<string, string> = {
  black: "#3b394e",
  brown: "#5d3b28",
  blond: "#e0bd6a",
  red: "#d9541e",
  grey: "#c3c6cc",
};
const SKIN = ["#f1cdb0", "#e5b48f", "#c98f68", "#9a6544", "#6f4630"];
const TROUSERS = "#2a3560";

export interface Look {
  height: number;
  coat: string;
  hair: string | undefined;
  hasLongHair: boolean;
  hasGlasses: boolean;
  skin: string;
}

/** Height, hair, glasses and coat are in the archive. The rest is made up from the id. */
export function lookOf(person: Person): Look {
  const dice = [...person.id].reduce((sum, letter) => (sum * 31 + letter.charCodeAt(0)) % 9973, 7);
  return {
    height: person.height_cm,
    coat: COATS[person.coat]!,
    hair: HAIR[person.hair],
    hasLongHair: dice % 5 < 2,
    hasGlasses: person.glasses === 1,
    skin: SKIN[dice % SKIN.length]!,
  };
}

/** Draws someone standing at (0, 0), one unit is a centimetre. A shadow is one flat colour. */
export function drawFigure(ctx: CanvasRenderingContext2D, look: Look, shadow?: string): void {
  const { height } = look;
  const head = 9 + height * 0.035;
  const chin = -height + head * 2;
  const width = 17 + height * 0.05;
  const hem = -height * 0.27;
  const paint = (color: string) => (ctx.fillStyle = shadow ?? color);

  paint(TROUSERS);
  ctx.fillRect(-width * 0.62, hem - 4, width * 0.52, -hem + 4);
  ctx.fillRect(width * 0.1, hem - 4, width * 0.52, -hem + 4);

  if (look.hair && look.hasLongHair) {
    paint(look.hair);
    ctx.beginPath();
    ctx.roundRect(-head * 1.16, chin - head * 1.5, head * 2.32, head * 2.5, head * 0.7);
    ctx.fill();
  }

  paint(look.coat);
  ctx.beginPath();
  ctx.moveTo(-width * 1.05, hem);
  ctx.lineTo(-width * 0.98, chin + 16);
  ctx.quadraticCurveTo(-width * 0.9, chin + 1, -width * 0.3, chin - 1);
  ctx.lineTo(width * 0.3, chin - 1);
  ctx.quadraticCurveTo(width * 0.9, chin + 1, width * 0.98, chin + 16);
  ctx.lineTo(width * 1.05, hem);
  ctx.fill();

  paint(look.skin);
  ctx.beginPath();
  ctx.arc(0, chin - head, head, 0, Math.PI * 2);
  ctx.fill();

  if (look.hair) {
    paint(look.hair);
    ctx.beginPath();
    ctx.arc(0, chin - head, head * 1.12, Math.PI * 1.02, Math.PI * 1.98);
    ctx.quadraticCurveTo(head * 0.3, chin - head * 1.7, -head * 1.12, chin - head * 1.02);
    ctx.fill();
  }

  if (shadow) return;
  ctx.fillStyle = "rgb(12 18 44 / 0.28)";
  ctx.fillRect(-0.9, chin + 6, 1.8, hem - chin - 6);
  if (look.hasGlasses) {
    ctx.strokeStyle = "#10131f";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.arc(-head * 0.42, chin - head * 0.9, head * 0.33, 0, Math.PI * 2);
    ctx.moveTo(head * 0.75, chin - head * 0.9);
    ctx.arc(head * 0.42, chin - head * 0.9, head * 0.33, 0, Math.PI * 2);
    ctx.stroke();
  }
}
