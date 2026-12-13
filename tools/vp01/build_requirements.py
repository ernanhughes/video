"""VP-01 requirements ledger and frozen capability inventory."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"

REQUIREMENTS = [
    ("R-01", "Source identity and provenance", "supported", "source/source.json", "book, chapter, commit and digest retained"),
    ("R-02", "Julia Chen present and identifiable", "supported", "characters/julia-rig.svg", "new persistent cutout actor"),
    ("R-03", "Victor Volker present and identifiable", "supported", "characters/volker-rig.svg", "new persistent cutout actor"),
    ("R-04", "Corridor outside lecture hall", "supported", "assets/corridor.svg", "new persistent vector environment"),
    ("R-05", "Window overlooking eucalyptus and lawn", "supported", "assets/corridor.svg", "visible window and landscape"),
    ("R-06", "Fifteen retained dialogue lines", "supported", "audio/dialogue.json", "verbatim selected source lines"),
    ("R-07", "Speaker attribution", "supported", "audio/dialogue.json", "each line has one speaker and one voice"),
    ("R-08", "Volker controls the exchange; Julia recognises complicity", "requires_adaptation", "narrative.json", "authored gaze, posture and timing; perceived emotion NOT_EVALUATED"),
    ("R-09", "Walk, stop at window, turn, final exit", "supported", "film", "contact-constrained walk and idle/turn overlays"),
    ("R-10", "Julia carries a notebook", "supported", "characters/julia-rig.svg", "rigid accessory attached to the left forearm"),
    ("R-11", "Eyeline and reaction timing", "requires_adaptation", "film", "gaze/head channels; no true eye rig"),
    ("R-12", "Narrative order of retained lines", "supported", "narrative.json", "source order preserved"),
    ("R-13", "Final consequence: Julia remains, Volker walks away", "supported", "film", "visible blocking"),
    ("R-14", "No physical contact or object transfer", "supported", "narrative.json", "not required by selected excerpt"),
    ("R-15", "60-90 second runtime", "supported", "film", "measured after encode"),
    ("R-16", "Reverse stepping", "unsupported", "n/a", "not required by selected excerpt; F-03 remains open"),
    ("R-17", "True lip-sync", "unsupported", "n/a", "amplitude mouth only; declared"),
    ("R-18", "Photoreal facial performance", "unsupported", "n/a", "cutout expression channels only"),
    ("R-19", "Physical collision / full 3D orientation", "unsupported", "n/a", "2D layer ordering only"),
    ("R-20", "Complete-frame generative synthesis", "unsupported", "n/a", "suspended after VS-08S; not used"),
]

CAPABILITIES = {
    "schema_version": "vp-01-capability-inventory/0.1",
    "frozen_at": "2026-12-13",
    "reused": [
        {"id": "C-01", "capability": "NarrativeExport v0.2 + FilmCompiler",
         "source": "src/video_harness/compiler.py",
         "evidence": "compiled/unseen-narrative"},
        {"id": "C-02", "capability": "14-joint 2D cutout ActorRig and VectorPose",
         "source": "src/video_harness/vector_actor.py",
         "evidence": "characters/*-rig.json"},
        {"id": "C-03", "capability": "contact-constrained walk and idle",
         "source": "src/video_harness/vector_motion.py",
         "evidence": "motion/traces.json"},
        {"id": "C-04", "capability": "performance recipes (gaze, posture, expression)",
         "source": "src/video_harness/performance_recipes.py",
         "evidence": "performance/plan.json"},
        {"id": "C-05", "capability": "native-resolution SVG rendering",
         "source": "src/video_harness/vector.py",
         "evidence": "assets/corridor.png"},
        {"id": "C-06", "capability": "hybrid vector/raster compositing and foot shadows",
         "source": "tools/vs07/build_hybrid.py",
         "evidence": "film.mp4"},
        {"id": "C-07", "capability": "offline SAPI dialogue and amplitude mouth",
         "source": "src/video_harness/vector_performance.py",
         "evidence": "audio/*.wav"},
        {"id": "C-08", "capability": "deterministic findings and bounded corrections",
         "source": "tools/vs08",
         "evidence": "diagnostics/"},
        {"id": "C-09", "capability": "Worker capability-grounded model direction",
         "source": "C:/Projects/worker",
         "evidence": "director/"},
        {"id": "C-10", "capability": "transactional project publication and media probe",
         "source": "src/video_runtime",
         "evidence": "project.json, media-probe.json"},
    ],
    "new_configuration": [
        {"id": "N-01", "capability": "new actor artwork on accepted rig",
         "note": "no new joint mechanism"},
        {"id": "N-02", "capability": "new corridor SVG environment",
         "note": "same SVG renderer, new artwork"},
        {"id": "N-03", "capability": "new 15-line narrative export",
         "note": "same compiler schema"},
        {"id": "N-04", "capability": "new shot coverage and timeline",
         "note": "same compositor, new edit decision list"},
    ],
    "scene_specific": [
        {"id": "S-01", "capability": "corridor blocking coordinates",
         "note": "production configuration, not a new renderer"},
        {"id": "S-02", "capability": "Julia notebook accessory placement",
         "note": "rigid SVG accessory, no new interaction system"},
    ],
    "unsupported": [
        "reverse contact stepping",
        "true lip-sync",
        "deformable facial rig",
        "physical collision",
        "full 3D orientation",
        "complete-frame generative synthesis",
    ],
}


def main() -> int:
    ledger = {
        "schema_version": "vp-01-requirements/0.1",
        "source": "source/source.json",
        "requirements": [
            {"id": rid, "requirement": text, "classification": klass,
             "evidence": evidence, "note": note}
            for rid, text, klass, evidence, note in REQUIREMENTS
        ],
        "counts": {
            "supported": sum(1 for item in REQUIREMENTS if item[2] == "supported"),
            "requires_adaptation": sum(1 for item in REQUIREMENTS
                                       if item[2] == "requires_adaptation"),
            "unsupported": sum(1 for item in REQUIREMENTS
                               if item[2] == "unsupported"),
        },
        "note": "a caption describing an action is not evidence that the action "
                "occurred; rendered evidence is recorded separately",
    }
    (PROD / "requirements.json").write_text(json.dumps(ledger, indent=2) +
                                             "\n", encoding="utf-8")
    (PROD / "capability-inventory.json").write_text(
        json.dumps(CAPABILITIES, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(ledger["counts"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
