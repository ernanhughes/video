# 03 — Asset Acquisition and Licensing Manifest

$0 spent. No third-party binaries, meshes, motions, or checkpoints were downloaded, vendored, or committed. All ANIME-02 pixels derive from assets created procedurally by our own script.

## Character: "Aria" procedural anime puppet — OWNED

- Created by: `tools/anime02/puppet.py` (`build_puppet`), executed headless inside Blender.
- Source/mesh data: primitive-based construction (spheres, cylinders, cubes, torus) with authored proportions/materials. No imported files.
- License: **owned outright, no third-party rights involved**. Equivalent to CC0 for downstream use; no attribution, redistribution, or commercial-use restrictions.
- Asset hash: n/a (generated, not downloaded). Reproducibility is via script + manifest, not file hash.
- Human preparation time: script authoring (~2 h incl. three debug iterations documented in `11-limitations.md`). Automation execution: ~9 s per shot. No manual Blender GUI work was performed at any point — including authoring.

## Motion: "walk-relaxed" procedural walk cycle — OWNED

- Created by: `tools/anime02/puppet.py` (`apply_walk`): 2 gait cycles over 48 frames @24 fps, traveling root ±1.1 m, sinusoidal thigh/shin/arm/head curves, linear keyframe interpolation.
- License: **owned outright**. No mocap data, no Mixamo content.
- Duration 2.0 s, 24 fps, traveling root motion, loop=false.

## Investigated but DEFERRED (honest record, not claimed as automated)

1. **VRoid Studio → VRM (e.g. Alicia Solid).** Licensing researched: Alicia Solid is free with no attribution and modifiable, but **corporate commercial use is excluded** (DWANGO terms; VRoid Hub copy further restricts individual commercial use to non-profit). VRM import needs the community `VRM_Addon_for_Blender` plus manual VRoid Studio GUI export — incompatible with headless qualification and with commercial-series ambitions. Deferred to a later stage with its own licensing gate. NOT used in any render.
2. **Mixamo walk clips.** Licensing: free with Adobe ID, royalty-free including commercial film, but **manual login download required, raw FBX redistribution prohibited, AI/ML training prohibited**. The auth step breaks headless reproducibility and the redistribution bar conflicts with a versioned asset library. Researched via current Adobe FAQ reporting; no account created, nothing downloaded. Deferred; procedural walk used instead.
3. **MoCapAnything / Rokoko / Live2D / Unreal.** Not installed, not evaluated beyond ANIME-01 paper review, per stage budget. No findings claimed.

## Provenance representation

Each manifest embeds `provenance {source, license, authors, created, notes}` for character and motion (see `tools/anime02/manifests/*.json`). Unlicensed/unknown-provenance assets have no path into the pipeline: `cinematic.py` makes provenance mandatory fields.
