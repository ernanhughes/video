import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import type {Config} from './infographic/schedule';

const [, , configPathArg, outPathArg, mode = 'video', frameArg] =
  process.argv;
if (!configPathArg || !outPathArg) {
  console.error('usage: npm run render-infographic -- <config.json> <out> [still|preview] [frame]');
  process.exit(2);
}
const configPath = path.resolve(configPathArg);
const outPath = path.resolve(outPathArg);
const config = JSON.parse(fs.readFileSync(configPath, 'utf8')) as Config;
const here = path.dirname(fileURLToPath(import.meta.url));
const serveUrl = await bundle({
  entryPoint: path.resolve(here, 'index.tsx'),
  publicDir: path.dirname(configPath),
  webpackOverride: (c) => c,
});
const inputProps = {config};
const composition = await selectComposition({
  serveUrl,
  id: 'Infographic',
  inputProps,
});
fs.mkdirSync(path.dirname(outPath), {recursive: true});

if (mode === 'still') {
  const frame = Number(frameArg ?? Math.max(0, composition.durationInFrames - 1));
  await renderStill({
    composition, serveUrl, inputProps, output: outPath, frame,
  });
} else {
  const frames = mode === 'preview'
    ? Math.min(composition.durationInFrames, Math.round(composition.fps * 5))
    : composition.durationInFrames;
  await renderMedia({
    composition: {...composition, durationInFrames: frames},
    serveUrl,
    inputProps,
    codec: 'h264',
    outputLocation: outPath,
    concurrency: 1,
    chromiumOptions: {gl: 'angle'},
  });
}
console.log(outPath);
