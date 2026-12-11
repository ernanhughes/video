# VS-01 — Safe SVG profile

Profile: `vs-01/0.1`. Implementation: `src/video_harness/vector.py`.
Tests: `tests/test_vector.py` (25 passing). SVG is treated as untrusted input.

## 1. Allowed static elements

`svg`, `g`, `path`, `rect`, `circle`, `ellipse`, `line`, `polyline`,
`polygon`, `defs`, `linearGradient`, `radialGradient`, `stop`, `clipPath`,
`mask`, `use`, `title`, `desc`, `text`, `tspan`.

Explicitly rejected: `script`, `foreignObject`, `image`, `iframe`, `object`,
`embed`, `style`, `font`, `font-face`, `filter`, `feImage`, `audio`, `video`,
`animate*`, `set`, and any element outside the list.

## 2. Allowed attributes

Geometry and presentation: `id`, `transform`, `d`, `x`, `y`, `width`,
`height`, `rx`, `ry`, `cx`, `cy`, `r`, `points`, `x1`, `y1`, `x2`, `y2`,
`fill`, `stroke`, `stroke-width`, `stroke-linecap`, `stroke-linejoin`,
`stroke-miterlimit`, `opacity`, `fill-opacity`, `stroke-opacity`,
`fill-rule`, `clip-rule`, `offset`, `stop-color`, `stop-opacity`,
`gradientUnits`, `gradientTransform`, `clip-path`, `mask`, `clipPathUnits`,
`maskUnits`, `maskContentUnits`, `viewBox`, `preserveAspectRatio`, `version`,
`href`, `role`, `aria-label`, `display`, `font-size`, `font-family`,
`text-anchor`.

Any `on*` event handler, `style`, foreign namespace, external scheme
(`http`, `https`, `file`, `ftp`, `data`, `javascript`) or non-local `href`
is rejected. `url(...)` references must be local `#id` fragments.

Transforms: `translate`, `scale`, `rotate` only; numeric argument validation;
`skewX`/`skewY`/`matrix` rejected.

## 3. Structural and resource limits

- document ≤ 2 MiB;
- ≤ 20,000 elements;
- ≤ 5,000 paths;
- ≤ 200,000 path commands;
- nesting ≤ 64;
- ≤ 10,000 local references;
- unique, pattern-checked ids;
- missing references rejected;
- recursive local reference cycles rejected;
- DTD/DOCTYPE/ENTITY and `xml-stylesheet` rejected before XML parsing.

Limits are configurable through `VectorLimits`; production callers should
tighten rather than loosen them.

## 4. Rendering isolation

`render_svg()` validates before spawning `rsvg-convert`, passes argv only
(no shell), writes to an explicit PNG path, enforces a wall-clock timeout,
and rejects empty/failed output. Validation does not rely on browser
security. The demo renders at native viewBox or explicit size and feeds the
PNG to the existing FFmpeg `VideoProject` renderer.

## 5. Validation evidence

- 33/33 existing `tools/svg01` SVGs pass the profile.
  Metrics: `docs/research/vector-synthesis/evidence/existing-svg-metrics.json`.
- Demo assets:
  - character: 30 elements, 10 paths, 46 path commands, 10 groups, depth 4;
  - environment: 19 elements, 3 paths, 5 groups;
  - prop: 9 elements, 3 groups.
- Rejected cases covered by tests: script, event handler, external image,
  `foreignObject`, CSS, external `href`, DTD/entity, unsupported transform,
  duplicate ids, missing references, recursion, and resource limits.

## 6. Non-goals

- No CSS animation or SMIL execution in the production profile.
- No embedded raster textures yet (hybrid fill is a VS-07 question).
- No native FFmpeg SVG layer; raster preview is the qualified path today.
- No claim that profile validity implies artistic quality or editability.
