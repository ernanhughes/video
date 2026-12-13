# VP-02 — Environment

## 1. The kitchen

A persistent 2560×1440 vector kitchen at pre-dawn, built from reusable
primitives and the existing SVG renderer.

Files:

- `productions/vp-02/assets/kitchen.svg`
- `productions/vp-02/assets/kitchen.png`
- `productions/vp-02/assets/kitchen-foreground.svg`
- `productions/vp-02/assets/kitchen-foreground.png`

## 2. Spatial contract

- Stage: 2560×1440; output 1280×720 at 24 fps.
- Ground line: y = 1124.
- Window: left/back wall, rain streaks, cold blue pre-dawn light.
- Counter: back-right, sink, kettle, mug, paper bag, leads.
- Fridge: right side, two doors, handles, sheep magnet, note area.
- Table: centre-left, two chairs, foreground occlusion layer.
- Radiator and dog bed: left.
- Coat: chair.
- Pendant lamp: warm pool over the table.

## 3. Reusable components

The kitchen demonstrates reusable construction patterns rather than a new
asset system:

- wall/window panels;
- counter and cabinet block;
- fridge block;
- table/chair foreground mask;
- pendant light;
- prop placement anchors.

These are scene artwork, not a new asset-management application. Components
were constructed for this production; a shared library is still future work.

## 4. Art direction

The room is cold blue-grey with a single warm pendant note. The window is the
dominant light source; the fridge is the brightest practical surface. The
foreground table/chair layer deliberately occludes Patrick's lower body so he
reads as seated/standing at the table without a seated rig.

## 5. What is not claimed

- No true 3D depth, parallax or camera orbit.
- No physical collision or full occlusion resolution.
- Rain is authored vector lines, not a particle simulation.
- Lighting is painted, not simulated.
- The dog bed/leads are set dressing; the dogs are not animated actors.
