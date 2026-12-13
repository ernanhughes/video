# VP-01 — Environment

## 1. The corridor

The selected scene is a university corridor outside a lecture hall, late
afternoon. The environment is a new persistent vector artwork at 2560×1440,
not a re-dress of the Awakening laboratory.

Files:

- `productions/vp-01/assets/corridor.svg` — SHA-256 `d9bb4410…e78e944f`;
- `productions/vp-01/assets/corridor.png` — 2560×1440 rasterisation;
- `productions/vp-01/assets/corridor-metrics.json` — SVG validation metrics.

## 2. Spatial contract

- Stage: 2560×1440.
- Ground line: y = 1124.
- Window: x 1420–2400, y 150–1050, with mullions and transom.
- Landscape: eucalyptus trunks and leaf masses, lawn, pale sky.
- Lecture-hall door: x 120–420; seminar door: x 650–950.
- Bench: x 100–530, y 850–1124.
- Foreground pillar: x 0–84.
- Corridor label: “HUMANITIES / EAST WING”.
- Window light: two translucent floor wedges and a wall/bench shadow.
- Camera: 2D crop/zoom of the static stage. No 3D camera orbit.

## 3. Art direction

The palette is cool blue-grey architecture with a pale green exterior and warm
window light. The corridor is deliberately quieter and more open than the
laboratory: vertical doors, a large window, a bench and a deep floor plane. The
window is the dominant light source; the foreground pillar gives a fixed depth
cue.

The environment is structural artwork, not a generated image. Geometry,
positions, materials and interaction anchors remain editable.

## 4. Actor relationship

Julia’s body centre is x = 1500; Volker’s is x = 1850. Volker stands closer to
the window; Julia is a half-step to his left. The two-shot at x = 1675 keeps
both in frame with the window behind them. The close-ups crop the same stage;
they do not move the set.

## 5. What is not claimed

- No true 3D depth, parallax or camera orbit.
- No physical collision or full occlusion resolution.
- No real glass refraction; reflections are authored vector strokes.
- No lighting simulation; window light is a painted wedge.
- The foreground pillar is a depth cue, not a full occlusion system.
- The corridor is not a reusable modular kit yet; it is a persistent scene
  asset with reusable construction patterns.
