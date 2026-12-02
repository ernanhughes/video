"""Write VIDEO-INFOGRAPHIC-03 v3 configs (38 s, strict 1:1, exp11, 4K)."""
import json
from pathlib import Path

EX = Path(__file__).resolve().parents[2] / "examples/infographics/irish-war-losses"
BASE = {
    "title": "Ireland's First World War losses",
    "subtitle": "each symbol represents one person",
    "representation_scale": 1,
    "duration_s": 38,
    "width": 3840,
    "height": 2160,
    "fps": 24,
    "hold_s": 8,
    "colors": {
        "background": "#14161a",
        "alive": "#8DAA6A",
        "dead": "#9CA2A4",
        "injured": "#BE6860",
        "text": "#e8e6e1",
        "muted": "#9aa0a8",
    },
    "seed": 7,
    "pacing": "exp11",
    "sprite_set": "final",
}
A = dict(BASE, id="irish-war-losses-a-v3",
         caption="40,000 dead \u00b7 20,000 seriously injured or traumatised",
         dead=40000, injured=20000)
B = dict(BASE, id="irish-war-losses-b-v3",
         caption=("Illustrative scenario: 60,000 dead \u00b7 20,000 injured "
                  "\u2014 not the established Irish toll"),
         dead=60000, injured=20000)
(EX / "config-a-v3.json").write_text(json.dumps(A, indent=2) + "\n")
(EX / "config-b-v3.json").write_text(json.dumps(B, indent=2) + "\n")
print("wrote config-a-v3.json (60000 symbols) + config-b-v3.json (80000 symbols)")
