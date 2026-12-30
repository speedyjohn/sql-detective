import { drawFigure, lookOf, type Look } from "./figure";
import { arrange, type Lineup, type Spot } from "./lineup";
import type { Person } from "./model";

const MOVE_MS = 550;
const HIT_WIDTH_CM = 26;

interface Actor extends Spot {
  person: Person;
  look: Look;
  from: Spot & { light: number };
  light: number;
}

/** Everyone in town on one canvas. The people in a result are lit, the others are shadows. */
export class Crowd {
  onPick: (person: Person) => void = () => undefined;

  private readonly actors: Actor[];
  private readonly ctx: CanvasRenderingContext2D;
  private readonly calm = matchMedia("(prefers-reduced-motion: reduce)");
  private lineup: Lineup = { spots: [], front: [], hasNames: false };
  private lit = new Set<number>();
  private suspect: string | null = null;
  private startedAt = 0;
  private frame = 0;

  constructor(
    private readonly canvas: HTMLCanvasElement,
    private readonly label: HTMLElement,
    people: Person[],
  ) {
    this.ctx = canvas.getContext("2d")!;
    this.actors = people.map((person) => {
      const spot = { x: 0, y: 0, scale: 1, nearness: 1 };
      return { person, look: lookOf(person), ...spot, light: 1, from: { ...spot, light: 1 } };
    });
    this.settle();
    new ResizeObserver(() => this.settle()).observe(canvas);
    canvas.addEventListener("pointermove", (event) => this.point(event));
    canvas.addEventListener("pointerleave", () => (label.hidden = true));
    canvas.addEventListener("click", (event) => {
      this.point(event);
      const person = this.personAt(event);
      if (person) this.onPick(person);
    });
  }

  /** Nobody in the result means that everybody is lit. */
  show(ids: Set<string>): void {
    this.lit = new Set(this.actors.flatMap((actor, index) => (ids.has(actor.person.id) ? [index] : [])));
    this.place();
    if (this.calm.matches) this.settle();
    else this.move();
  }

  mark(id: string | null): void {
    this.suspect = id;
    this.requestDraw();
  }

  private lightOf(index: number): number {
    return this.lit.size === 0 || this.lit.has(index) ? 1 : 0;
  }

  private place(): void {
    const { clientWidth, clientHeight } = this.canvas;
    const heights = this.actors.map(({ look }) => look.height);
    this.lineup = arrange(heights, this.lit, clientWidth, clientHeight);
  }

  private settle(): void {
    const { clientWidth, clientHeight } = this.canvas;
    const ratio = Math.min(devicePixelRatio, 2);
    this.canvas.width = clientWidth * ratio;
    this.canvas.height = clientHeight * ratio;
    this.ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    this.place();
    this.startedAt = -Infinity;
    this.step(0);
  }

  private move(): void {
    for (const actor of this.actors) {
      const { x, y, scale, nearness, light } = actor;
      actor.from = { x, y, scale, nearness, light };
    }
    this.startedAt = performance.now();
    this.requestDraw();
  }

  private requestDraw(): void {
    cancelAnimationFrame(this.frame);
    this.frame = requestAnimationFrame((now) => this.step(now));
  }

  private step(now: number): void {
    const part = Math.max(0, Math.min(1, (now - this.startedAt) / MOVE_MS));
    const eased = 1 - (1 - part) ** 3;
    this.actors.forEach((actor, index) => {
      const to = this.lineup.spots[index]!;
      const mix = (a: number, b: number) => a + (b - a) * eased;
      actor.x = mix(actor.from.x, to.x);
      actor.y = mix(actor.from.y, to.y);
      actor.scale = mix(actor.from.scale, to.scale);
      actor.nearness = mix(actor.from.nearness, to.nearness);
      actor.light = mix(actor.from.light, this.lightOf(index));
    });
    this.draw(part === 1);
    if (part < 1) this.requestDraw();
  }

  private draw(isStill: boolean): void {
    const { ctx, canvas } = this;
    ctx.clearRect(0, 0, canvas.clientWidth, canvas.clientHeight);
    for (const actor of this.fromBack()) {
      ctx.save();
      ctx.translate(actor.x, actor.y);
      ctx.scale(actor.scale, actor.scale);
      if (actor.light < 1) drawFigure(ctx, actor.look, shadowAt(actor.nearness));
      if (actor.light > 0) {
        ctx.globalAlpha = actor.light;
        drawFigure(ctx, actor.look);
      }
      ctx.restore();
    }
    if (isStill && this.lineup.hasNames) this.drawNames();
    this.drawMark();
  }

  /** The nearest are drawn last. Among people in one row the lit ones come forward. */
  private fromBack(): Actor[] {
    return [...this.actors].sort((a, b) => a.y - b.y || a.scale - b.scale || a.light - b.light);
  }

  private drawNames(): void {
    const { ctx } = this;
    const style = getComputedStyle(this.canvas);
    ctx.font = `500 13px ${style.fontFamily}`;
    ctx.fillStyle = style.color;
    ctx.textAlign = "center";
    for (const index of this.lineup.front) {
      const { person, x, y } = this.actors[index]!;
      ctx.fillText(person.name, x, y + 21, 100);
    }
  }

  private drawMark(): void {
    const actor = this.actors.find(({ person }) => person.id === this.suspect);
    if (!actor) return;
    const { ctx } = this;
    const top = actor.y - (actor.look.height + 10) * actor.scale;
    ctx.fillStyle = getComputedStyle(this.canvas).accentColor;
    ctx.beginPath();
    ctx.moveTo(actor.x, top);
    ctx.lineTo(actor.x - 7, top - 11);
    ctx.lineTo(actor.x + 7, top - 11);
    ctx.fill();
  }

  private personAt({ offsetX, offsetY }: PointerEvent | MouseEvent): Person | undefined {
    return this.fromBack().findLast(({ x, y, scale, look }) => {
      const isBeside = Math.abs(offsetX - x) < HIT_WIDTH_CM * scale;
      return isBeside && offsetY <= y && offsetY >= y - look.height * scale;
    })?.person;
  }

  private point(event: PointerEvent | MouseEvent): void {
    const person = this.personAt(event);
    this.label.hidden = !person;
    this.canvas.style.cursor = person ? "pointer" : "";
    if (!person) return;
    this.label.textContent = `${person.name}, ${person.job}, ${person.id}`;
    const half = this.label.offsetWidth / 2 + 8;
    const x = Math.max(half, Math.min(this.canvas.clientWidth - half, event.offsetX));
    this.label.style.translate = `calc(${x}px - 50%) ${Math.max(0, event.offsetY - 44)}px`;
  }
}

/** The far rows sink into the night, so the heads of each row stand out against the one behind. */
function shadowAt(nearness: number): string {
  return `oklch(${18 + 13 * nearness}% 0.065 264)`;
}
