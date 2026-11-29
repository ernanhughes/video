# 02 — Asset Acquisition and Licensing Report

## External assets (all CC0, all hashed, none redistributed)

Original source: **Kenney Furniture Kit** (kenney.nl/assets/furniture-kit, page declares Creative Commons CC0, verified 2026-11-27). Kenney's direct download requires session cookies (scripted fetch returns `{"error":"forbidden"}` — documented, not bypassed). Fetched instead from the MIT/CC0 GitHub mirror `Arcane-WD/MajorProject` (raw.githubusercontent), byte sizes cross-checked against the GitHub listing. No redistribution: files live in gitignored `.tools/anime04/assets-thirdparty/kenney/`.

| File | Bytes | SHA-256 (prefix) | Used as |
| ---- | ----- | ---------------- | ------- |
| table.glb | 8196 | FF1A9449… | — (measured; too low, unused) |
| desk.glb | 15048 | 0164FE82… | desk-1 (scaled 1.8× → top 0.69 m) |
| chairModernCushion.glb | 7376 | 24513269… | chair-1 |
| wall.glb | 3340 | 69273D5D… | side walls (scaled 1.6×) |
| wallWindow.glb | 10744 | 166A10FD… | window wall (scaled 1.6×) |
| wallDoorway.glb | 6444 | A55BE1DA… | door wall + hinge anchor |
| floorFull.glb | 2260 | 99FC5DF6… | — (measured; procedural floor used instead) |
| books.glb | 6864 | B8DC56E5… | book-1 |
| rugSquare.glb | 3180 | 18A63634… | rug-1 |
| sideTable/chairDesk/table | — | measured only | dimension survey, unused |

Commercial use, modification, redistribution: allowed under CC0-1.0. Attribution: not required.

## Owned fixtures (labeled, procedural)

- `fixture:floor` — 8×6 m plane (a ground plane is not a hero asset; building it keeps the room assembly focused on furniture).
- `fixture:cup` — cylinder + torus handle (no CC0 cup located in the kit; explicitly a stand-in, not a professional asset).

## Investigated but not acquired

- Poly Haven API: unreachable from here (Cloudflare 522 on `api.polyhaven.org`, both docs and file endpoints). Blocker documented; no key, no scrape attempted.
- ambientCG API: reachable (CC0), but catalogue is materials/textures — wrong asset class for furniture.
- MoCapAnything/Rokoko/Live2D: out of scope per budget (see ANIME-01/03).

## Import requirements (recorded)

glTF 2.0 via Blender's bundled `io_scene_gltf2` (no addon install). Kenney units are meters, Y-up → importer converts to Blender Z-up. Origins at geometry min-corner (measured per asset with `measure.py`); wall height 1.29 m (scaled 1.6× → 2.06 m, recorded per-instance scale) — dollhouse proportions accepted, not hidden.
