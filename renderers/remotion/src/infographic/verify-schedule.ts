import fs from 'node:fs';
import path from 'node:path';
import {buildSoldiers, countersAt, FINAL_CHECK} from './schedule';
import type {Config} from './schedule';

const configPath = process.argv[2];
if (!configPath) {
  console.error('usage: verify-schedule.ts <config.json>');
  process.exit(2);
}
const config = JSON.parse(fs.readFileSync(path.resolve(configPath), 'utf8')) as Config;
FINAL_CHECK(config);
const soldiers = buildSoldiers(config);
const ids = new Set(soldiers.map((s) => s.index));
const out: Record<string, unknown> = {
  total_symbols: soldiers.length,
  unique_ids: ids.size,
  dead_symbols: soldiers.filter((s) => s.state === 1).length,
  injured_symbols: soldiers.filter((s) => s.state === 2).length,
  samples: [] as {t: number; dead: number; injured: number}[],
};
let lastDead = -1;
let lastInjured = -1;
let monotonic = true;
for (let t = 0; t <= config.duration_s; t += 0.5) {
  const c = countersAt(soldiers, t);
  if (c.dead < lastDead || c.injured < lastInjured) monotonic = false;
  lastDead = c.dead;
  lastInjured = c.injured;
  (out.samples as {t: number; dead: number; injured: number}[]).push({
    t, dead: c.dead * config.representation_scale,
    injured: c.injured * config.representation_scale,
  });
}
out.monotonic = monotonic;
const finalS = countersAt(soldiers, config.duration_s);
out.final_dead = finalS.dead * config.representation_scale;
out.final_injured = finalS.injured * config.representation_scale;
out.exact =
  out.final_dead === config.dead && out.final_injured === config.injured;
out.first_time = soldiers.length ? soldiers[0].time : null;
out.first_enter = soldiers.length ? soldiers[0].enter : null;
out.enter_le_time = soldiers.every((s) => s.enter <= s.time);
console.log(JSON.stringify(out, null, 2));
