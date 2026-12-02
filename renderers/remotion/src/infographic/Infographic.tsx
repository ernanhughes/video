import React, {useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {buildSoldiers, countersAt, FINAL_CHECK} from './schedule';
import {SPRITES} from './sprites';
import type {Config, Soldier} from './schedule';

// Raster sprite set (VIDEO-INFOGRAPHIC-03, from assets/svg/final).
// Anchors are the artwork's ground point (128,234)/256 shared by all
// states (ink centroids measured at 125.7–129.1 — uniform anchor shifts
// conversions by <=3px at hero size).
const ANCHOR = {x: 128 / 256, y: 234 / 256};
// World cells are baked from the mid tier (96px master -> ~22px cells).
const WORLD_TIER = 'mid';
const WORLD_DRAW = 0.92; // cell fraction covered by the sprite square

const imgCache = new Map<string, HTMLImageElement>();
const loadSprites = (): Promise<void> => {
  const keys = Object.keys(SPRITES);
  const missing = keys.filter((k) => !imgCache.has(k));
  if (missing.length === 0) return Promise.resolve();
  return Promise.all(missing.map((k) => new Promise<void>((res, rej) => {
    const img = new Image();
    img.onload = () => { imgCache.set(k, img); res(); };
    img.onerror = (e) => rej(e);
    img.src = SPRITES[k];
  }))).then(() => undefined);
};

type Cache = {
  key: string;
  soldiers: Soldier[];
  world: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  builtFrame: number;
  drawn: Uint8Array;
  converted: Uint8Array;
  cell: number;
  cols: number;
  total: number;
};

const CELL = 24;
const PAD = 120;

let cache: Cache | null = null;

const sprite = (
  ctx: CanvasRenderingContext2D,
  s: Soldier,
  x: number,
  y: number,
  state: 0 | 1 | 2,
  color: string,
  bob: number,
) => {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 11;
  ctx.lineCap = 'round';
  const yy = y - bob;
  if (state === 0) {
    ctx.beginPath();
    ctx.arc(x, yy - 24, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(x, yy - 21);
    ctx.lineTo(x, yy - 12);
    ctx.moveTo(x, yy - 12);
    ctx.lineTo(x - 4, yy - 3);
    ctx.moveTo(x, yy - 12);
    ctx.lineTo(x + 4, yy - 3);
    ctx.moveTo(x, yy - 18);
    ctx.lineTo(x - 4, yy - 13);
    ctx.moveTo(x, yy - 18);
    ctx.lineTo(x + 4, yy - 13);
    ctx.stroke();
  } else if (state === 1) {
    ctx.beginPath();
    ctx.arc(x - 7, yy - 4, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(x - 3, yy - 4);
    ctx.lineTo(x + 8, yy - 4);
    ctx.moveTo(x + 7, yy - 4);
    ctx.lineTo(x + 7, yy - 1);
    ctx.stroke();
  } else {
    ctx.beginPath();
    ctx.arc(x - 7, yy - 4, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(x - 3, yy - 4);
    ctx.lineTo(x + 7, yy - 5);
    ctx.moveTo(x + 1, yy - 5);
    ctx.lineTo(x + 3, yy - 9);
    ctx.stroke();
  }
  ctx.restore();
};

const ensureCache = (config: Config, t: number, frame: number): Cache => {
  const key = JSON.stringify([config.dead, config.injured, config.seed,
    config.pacing ?? 'legacy', config.sprite_set ?? 'vector']);
  const sprites = config.sprite_set === 'final';
  if (!cache || cache.key !== key) {
    const soldiers = buildSoldiers(config);
    const total = soldiers.length;
    const aspect = config.width / Math.max(1, config.height - 256);
    const cols = Math.max(1, Math.ceil(Math.sqrt(total * aspect)));
    const rows = Math.ceil(total / cols);
    const world = document.createElement('canvas');
    world.width = Math.max(1, cols * CELL + PAD * 2);
    world.height = Math.max(1, rows * CELL + PAD * 2);
    const ctx = world.getContext('2d');
    if (!ctx) throw new Error('no 2d context');
    cache = {
      key, soldiers, world, ctx, builtFrame: -1,
      drawn: new Uint8Array(total), converted: new Uint8Array(total),
      cell: CELL, cols, total,
    };
  }
  const c = cache;
  if (frame < c.builtFrame) {
    c.ctx.clearRect(0, 0, c.world.width, c.world.height);
    c.drawn.fill(0);
    c.converted.fill(0);
    c.builtFrame = -1;
  }
  const colors = config.colors;
  // Raster bake: sprite square S anchored so artwork point (128,234)
  // lands on the cell's ground-center.
  const S = sprites ? CELL * WORLD_DRAW : 0;
  const bake = (idx: number, state: 0 | 1 | 2) => {
    const s = c.soldiers[idx];
    const x = PAD + s.col * CELL + CELL / 2 + s.dx;
    const y = PAD + s.row * CELL + CELL - 3 + s.dy;
    if (state === 0) {
      const img = imgCache.get(`${WORLD_TIER}_alive`);
      if (!img) return;
      c.ctx.drawImage(img, x - S * ANCHOR.x, y - S * ANCHOR.y, S, S);
    } else {
      const name = state === 1 ? 'dead' : 'injured';
      const img = imgCache.get(`${WORLD_TIER}_${name}`);
      if (!img) return;
      c.ctx.clearRect(x - S / 2 - 2, y - S - 2, S + 4, S + 4);
      c.ctx.drawImage(img, x - S * ANCHOR.x, y - S * ANCHOR.y, S, S);
    }
  };
  // Bake-on-conversion: figures appear in the world exactly when they
  // are counted (no 0.45 s early alive bake). The alive window is covered
  // by the hero overlay (world cell is empty beneath it, so no ghost).
  for (let i = 0; i < c.total; i++) {
    const s = c.soldiers[i];
    const x = PAD + s.col * CELL + CELL / 2 + s.dx;
    const y = PAD + s.row * CELL + CELL - 3 + s.dy;
    if (!c.converted[i] && t >= s.time) {
      if (sprites) bake(i, s.state as 1 | 2);
      else {
        c.ctx.clearRect(x - 11, y - 33, 22, 34);
        sprite(c.ctx, s, x, y, s.state as 1 | 2,
          s.state === 1 ? colors.dead : colors.injured, 0);
      }
      c.drawn[i] = 1;
      c.converted[i] = 1;
    }
  }
  c.builtFrame = frame;
  return c;
};

const fmt = (n: number) => n.toLocaleString('en-GB');

const draw = (canvas: HTMLCanvasElement, config: Config, frame: number) => {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const {width: W, height: H, fps, duration_s, hold_s} = config;
  const t = Math.min(frame / fps, duration_s);
  const c = ensureCache(config, t, frame);
  const colors = config.colors;
  ctx.fillStyle = colors.background;
  ctx.fillRect(0, 0, W, H);

  const anim = Math.max(0.1, duration_s - hold_s);
  const tt = Math.min(t, anim);
  const soldiers = c.soldiers;
  const total = c.total;
  let entered = 0;
  for (const s of soldiers) {
    if (tt >= s.enter) entered++;
    else break;
  }
  entered = Math.max(1, entered);
  const cols = c.cols;
  const colsUsed = Math.max(1, Math.min(cols, entered));
  const rowsUsed = Math.max(1, Math.ceil(entered / cols));
  const k = W / 1280;
  const vh = H - Math.round(256 * k);
  const margin = CELL * 3;
  const contentW = colsUsed * CELL + margin * 2;
  const contentH = rowsUsed * CELL + margin * 2;
  const scale = Math.min(W / contentW, vh / contentH);
  const viewW = W / scale;
  const viewH = vh / scale;
  const cx = PAD + (colsUsed * CELL) / 2;
  const cy = PAD + (rowsUsed * CELL) / 2;
  let sx = cx - viewW / 2;
  let sy = cy - viewH / 2;

  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = 'high';
  // Resolution-independent chrome: header/footer metrics scale by k.
  const top = Math.round(96 * k);
  const sprites = config.sprite_set === 'final';
  // Blit the world through the moving camera. Clamp/center the source
  // rect: when the fitted view is wider/taller than the world (rounding
  // and chrome-aspect effects), negative sx/sy would clip-shift the
  // image and leave a black bar, so center instead.
  let sw = Math.min(viewW, c.world.width);
  let sh = Math.min(viewH, c.world.height);
  const sxC = viewW > sw ? 0 : Math.min(Math.max(sx, 0), c.world.width - sw);
  const syC = viewH > sh ? 0 : Math.min(Math.max(sy, 0), c.world.height - sh);
  const dx = viewW > sw ? (viewW - sw) / 2 / viewW * W : 0;
  const dy = top + (viewH > sh ? (viewH - sh) / 2 / viewH * vh : 0);
  const dw = sw / viewW * W;
  const dh = sh / viewH * vh;
  ctx.drawImage(c.world, sxC, syC, sw, sh, dx, dy, dw, dh);
  // Screen mapping shared by the hero overlay: identical transform to the
  // world blit above (clamped source + dest offset), so overlay rasters
  // land exactly on their baked twins.
  const mapX = (wx: number) => dx + (wx - sxC) / sw * dw;
  const mapY = (wy: number) => dy + (wy - syC) / sh * dh;

  // Close-up detail while figures are large on screen: hero rasters for
  // soldiers in their alive window (gentle bob = restrained march),
  // injured breath for freshly converted injured (<=2.5 s ago), and
  // crisp hero overdraw for converted soldiers while the baked world
  // texture would upscale soft. (The old pxPerCell>9 gate was
  // unreachable by construction: scale is capped by vh/contentH.)
  const pxPerCell = W / viewW;
  const screenSprite = pxPerCell * CELL * WORLD_DRAW;
  if (screenSprite > 28) {
    const bobAmp = Math.min(0.35 * screenSprite, screenSprite * 0.18);
    let breathShown = 0;
    let drawn = 0;
    for (let i = 0; i < soldiers.length; i++) {
      const s = soldiers[i];
      const wx = PAD + s.col * CELL + CELL / 2 + s.dx;
      const wy = PAD + s.row * CELL + CELL - 3 + s.dy;
      const ox = mapX(wx);
      const oy = mapY(wy);
      if (ox < -screenSprite || ox > W + screenSprite ||
          oy < -screenSprite * 1.5 || oy > H + screenSprite) {
        if (i > 400) break;
        continue;
      }
      const aliveWindow = s.enter <= tt && s.time > tt;
      const converted = s.time <= tt;
      const freshInjured = !aliveWindow && s.state === 2 && converted &&
        tt - s.time < 2.5 && breathShown < 6;
      const overdraw = !aliveWindow && !freshInjured && converted &&
        drawn < 300;
      if (!aliveWindow && !freshInjured && !overdraw) {
        if (i > 400) break;
        continue;
      }
      if (sprites) {
        if (aliveWindow) {
          const bob = Math.max(0, Math.sin(t * 5 + i * 1.7)) * bobAmp;
          const HS = screenSprite;
          const img = imgCache.get('hero_alive');
          if (img) {
            ctx.drawImage(img, ox - HS * ANCHOR.x, oy - bob - HS * ANCHOR.y,
              HS, HS);
          }
        } else if (freshInjured) {
          const br = 1 + 0.018 * Math.sin(t * 3 + i);
          const HS = screenSprite * br;
          const img = imgCache.get('hero_injured');
          if (img) {
            ctx.drawImage(img, ox - HS * ANCHOR.x, oy - HS * ANCHOR.y,
              HS, HS);
            breathShown++;
          }
        } else {
          const HS = screenSprite;
          const img = imgCache.get(s.state === 1
            ? 'hero_dead' : 'hero_injured');
          if (img) {
            ctx.drawImage(img, ox - HS * ANCHOR.x, oy - HS * ANCHOR.y,
              HS, HS);
            drawn++;
          }
        }
      } else if (aliveWindow) {
        const bob = Math.max(0, Math.sin(t * 5 + i * 1.7)) * bobAmp;
        sprite(ctx, s, ox, oy, 0, colors.alive, bob);
      }
      if (i > 400) break;
    }
  }

  const counters = countersAt(soldiers, Math.min(tt, anim));
  const deadN = counters.dead * config.representation_scale;
  const injuredN = counters.injured * config.representation_scale;

  // Footer panel keeps counters legible over the field.
  ctx.fillStyle = colors.background;
  const footerH = Math.round(160 * k);
  ctx.fillRect(0, H - footerH, W, footerH);

  // Typography (scaled by k so 4K/1080p/720p share layout).
  const px = (n: number) => Math.max(8, Math.round(n * k));
  ctx.fillStyle = colors.text;
  ctx.font = `600 ${px(26)}px Georgia, "Times New Roman", serif`;
  ctx.fillText(config.title, px(48), px(58));
  ctx.fillStyle = colors.muted;
  ctx.font = `400 ${px(15)}px Arial, Helvetica, sans-serif`;
  ctx.fillText(config.subtitle, px(48), px(84));

  ctx.fillStyle = colors.text;
  ctx.font = `700 ${px(64)}px Georgia, "Times New Roman", serif`;
  ctx.fillText(fmt(deadN), px(48), H - px(76));
  ctx.fillStyle = colors.muted;
  ctx.font = `400 ${px(18)}px Arial, Helvetica, sans-serif`;
  ctx.fillText('dead', px(50), H - px(50));

  ctx.fillStyle = colors.injured;
  ctx.font = `700 ${px(44)}px Georgia, "Times New Roman", serif`;
  ctx.fillText(fmt(injuredN), px(48) + px(330), H - px(84));
  ctx.fillStyle = colors.muted;
  ctx.font = `400 ${px(18)}px Arial, Helvetica, sans-serif`;
  ctx.fillText('seriously injured or traumatised', px(50) + px(330), H - px(58));

  // Legend (single row, right side of the footer).
  const ly = H - Math.round(66 * k);
  const lx = W - Math.round(372 * k);
  const step = Math.round(96 * k);
  const thumb = Math.round(44 * k);
  const legends: Array<[string, string]> = [
    ['alive', 'alive'],
    ['dead', 'dead'],
    ['injured', 'injured'],
  ];
  legends.forEach(([state, label], li) => {
    const gx = lx + li * step;
    if (sprites) {
      const img = imgCache.get(`mid_${state}`);
      if (img) {
        ctx.drawImage(img, gx - thumb / 2,
          ly - thumb * ANCHOR.y, thumb, thumb);
      }
    } else {
      sprite(ctx, soldiers[0], gx, ly, li as 0 | 1 | 2,
        li === 0 ? colors.alive : li === 1 ? colors.dead : colors.injured, 0);
    }
    ctx.fillStyle = colors.muted;
    ctx.font = `400 ${px(13)}px Arial, Helvetica, sans-serif`;
    ctx.fillText(label, gx - px(8), ly + px(16));
  });

  ctx.fillStyle = colors.muted;
  ctx.font = `400 ${px(13)}px Arial, Helvetica, sans-serif`;
  ctx.textAlign = 'center';
  ctx.fillText(config.caption, W / 2, H - px(20));
  ctx.textAlign = 'left';
};

const placeholder: Config = {
  title: 'Title', subtitle: '', caption: '', dead: 10, injured: 2,
  representation_scale: 1, duration_s: 2, width: 640, height: 360, fps: 24,
  hold_s: 0.5,
  colors: {background: '#14161a', alive: '#5f9e6e', dead: '#8a8f96',
    injured: '#a4574f', text: '#e8e6e1', muted: '#9aa0a8'},
  seed: 1,
};

export const Infographic: React.FC<{config: Config}> = ({config}) => {
  FINAL_CHECK(config);
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender('draw infographic'));
  const [ready, setReady] = useState(
    config.sprite_set === 'final' ? imgCache.size >= 9 : true);
  useLayoutEffect(() => {
    if (config.sprite_set !== 'final') {
      if (ref.current) draw(ref.current, config, frame);
      continueRender(handle);
      return;
    }
    let live = true;
    loadSprites().then(() => {
      if (!live) return;
      setReady(true);
      if (ref.current) draw(ref.current, config, frame);
      continueRender(handle);
    }).catch(() => continueRender(handle));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [config, handle, width, height]);
  useLayoutEffect(() => {
    if (ready && ref.current && config.sprite_set === 'final') {
      draw(ref.current, config, frame);
    }
  }, [frame, config, ready, width, height]);
  return (
    <canvas ref={ref} width={width} height={height}
      style={{width: '100%', height: '100%'}} />
  );
};

export {placeholder as infographicPlaceholder};
