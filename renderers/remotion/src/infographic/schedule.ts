// Shared schedule logic for the soldier infographic (pure, testable).
export type Config = {
  title: string;
  subtitle: string;
  caption: string;
  dead: number;
  injured: number;
  representation_scale: number;
  duration_s: number;
  width: number;
  height: number;
  fps: number;
  hold_s: number;
  colors: Record<string, string>;
  seed: number;
  /** 'legacy' (default): rank^(1/3) curve. 'exp11': exponential 10x-per-stage. */
  pacing?: string;
  /** 'final': raster sprites from assets/svg/final. unset: vector sticks. */
  sprite_set?: string;
};

export type Soldier = {
  index: number;
  state: 0 | 1 | 2; // alive, dead, injured
  time: number; // casualty time (s); -1 never
  enter: number; // first visible (marching) time (s)
  col: number;
  row: number;
  dx: number;
  dy: number;
};

export const FINAL_CHECK = (c: Config) => {
  if (!Number.isInteger(c.dead) || !Number.isInteger(c.injured)) {
    throw new Error("dead/injured must be integers");
  }
  if (c.dead < 0 || c.injured < 0) throw new Error("counts must be >= 0");
  if (c.representation_scale < 1) throw new Error("scale must be >= 1");
  if (c.duration_s <= 0 || c.fps <= 0) throw new Error("bad timing");
  return c.dead + c.injured;
};

// Deterministic PRNG (mulberry32).
const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

// Slow start, accelerating accumulation; last hold_s seconds are final.
const progressAt = (t: number, duration: number, hold: number) => {
  const anim = Math.max(0.1, duration - hold);
  const u = Math.min(1, Math.max(0, t / anim));
  return u * u * (3 - 2 * u) * u; // ease-in, accelerating
};

export const buildSoldiers = (c: Config): Soldier[] => {
  const total = FINAL_CHECK(c) / c.representation_scale;
  const rand = rng(c.seed);
  // Interleave deaths and injuries deterministically.
  const deadCount = Math.round(c.dead / c.representation_scale);
  const injuredCount = total - deadCount;
  const isDead: boolean[] = [];
  let d = 0;
  let j = 0;
  for (let i = 0; i < total; i++) {
    const wantDead = (d + 0.5) / Math.max(deadCount, 1) <=
      (j + 0.5) / Math.max(injuredCount, 1);
    if (wantDead && d < deadCount) {
      isDead.push(true);
      d++;
    } else if (j < injuredCount) {
      isDead.push(false);
      j++;
    } else {
      isDead.push(true);
      d++;
    }
  }
  const anim = Math.max(0.1, c.duration_s - c.hold_s);
  const exp11 = c.pacing === 'exp11';
  const start = exp11 ? 2.5 : 0.8;
  const soldiers: Soldier[] = [];
  const K = 11;
  const denom = Math.exp(K) - 1;
  for (let i = 0; i < total; i++) {
    const rank = (i + rand() * 0.6) / total;
    let time: number;
    if (exp11) {
      // Exponential accumulation: ~7x more casualties per stage fifth.
      // Invert N(t)/total = (e^{K u}-1)/(e^K-1): u = ln(1+rank*(e^K-1))/K.
      const u = Math.log(1 + Math.min(1, rank) * denom) / K;
      time = start + u * (anim - start) + (rand() - 0.5) * 0.2;
    } else {
      // Cumulative share grows ~t^3: few early losses, accelerating later.
      // Invert: casualty time = start + span * rank^(1/3).
      time = start + Math.pow(rank, 1 / 3) * (anim - start) * 0.98 +
        (rand() - 0.5) * 0.2;
    }
    soldiers.push({
      index: i,
      state: 0,
      time: Math.max(0.2, Math.min(anim, time)),
      enter: Math.max(0, Math.min(anim, time) - 0.45),
      col: 0,
      row: 0,
      dx: (rand() - 0.5) * 6,
      dy: (rand() - 0.5) * 5,
    });
    void isDead;
  }
  // Sort visual order by casualty time so the field fills in reading order.
  soldiers.sort((a, b) => a.time - b.time);
  // Opening beat: the first casualty marches in from 0.3 s and falls at
  // ~2.5 s, so the film starts on one living individual, not emptiness.
  if (exp11 && soldiers.length > 0) soldiers[0].enter = 0.3;
  const aspect = c.width / Math.max(1, c.height - 256);
  const cols = Math.max(1, Math.ceil(Math.sqrt(total * aspect)));
  soldiers.forEach((s, i) => {
    s.col = i % cols;
    s.row = Math.floor(i / cols);
  });
  // Assign state by exact dead/injured proportion in casualty order.
  let deadAssigned = 0;
  soldiers.forEach((s, i) => {
    const target = Math.round(((i + 1) * deadCount) / total);
    const prev = Math.round((i * deadCount) / total);
    if (target > prev) {
      s.state = 1;
      deadAssigned++;
    } else {
      s.state = 2;
    }
  });
  void deadAssigned;
  return soldiers;
};

export const countersAt = (soldiers: Soldier[], t: number) => {
  let dead = 0;
  let injured = 0;
  for (const s of soldiers) {
    if (t >= s.time) {
      if (s.state === 1) dead++;
      else if (s.state === 2) injured++;
    }
  }
  return { dead, injured };
};
