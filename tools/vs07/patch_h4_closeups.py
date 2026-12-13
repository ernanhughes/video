from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import build_hybrid as bh

started = time.time()
maya, theo, terminals, large, dialogue, bg, mask = bh.load_all()
for shot_index in (3, 5):
    shot = f"s{shot_index + 1}"
    d = bh.BUILD / f"h4-patch-{shot}"
    d.mkdir(parents=True, exist_ok=True)
    for frame in range(int(bh.SIZES[shot_index] * bh.FPS)):
        bh.render_frame(frame / bh.FPS, shot, maya, theo, terminals, bg, mask,
                        dialogue).save(d / f"frame_{frame + 1:04d}.png")
    bh.encode_frames(d, bh.SHOTS / f"shot-{shot_index + 1}.mp4",
                     int(bh.SIZES[shot_index] * bh.FPS))
    shutil.rmtree(d)
project = bh.make_project(bh.SHOTS, bh.PROD / "assets" / "audio",
                          bh.PROD / "project.json")
film = bh.PROD / "film.mp4"
bh.render_project(project, film, renderer="ffmpeg", source_root=bh.PROD)
manifest = json.loads((bh.PROD / "manifest.json").read_text(encoding="utf-8"))
manifest["h4_complete"]["sha256"] = bh.sha(film)
manifest["h4_complete"]["bytes"] = film.stat().st_size
manifest["h4_complete"]["wall_s"] = round(time.time() - started, 2)
(bh.PROD / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                       encoding="utf-8")
print(json.dumps(manifest["h4_complete"], indent=2))
