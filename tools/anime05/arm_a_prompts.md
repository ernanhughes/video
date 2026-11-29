# Arm A prompts (frozen 2026-11-28, before any generation)

Shared character block (verbatim in every prompt):
`Aria: a small stylized anime girl with brown bob hair and side locks, big blue eyes, sky-blue top, navy pants, brown shoes`

Style block (verbatim): `warm low-poly 3D animation, cozy cafe interior, soft daylight, smooth motion, 3D cartoon render, no text, no watermark`

- **A-S1 establish (49f)**: "[character]. [style]. She walks across the room from right to left in front of a wooden desk holding a white cup and a stack of books, window wall behind her, rug on the floor, steady front view."
- **A-S2 interaction (81f→trim 4s)**: "[character]. [style]. She stands at the wooden desk, reaches out her right hand, picks up the white cup, lifts and carries it across the desk, sets it down at a new spot beside the books, mid shot."
- **A-S3 closeup (49f)**: "[character]. [style]. Close-up of her hand placing the white cup on the wooden desk beside a stack of books, shallow depth of field."

Negative (all): "static, blurred details, subtitles, deformed, disfigured, ugly, low quality, extra fingers, broken hands, morphing face, changing clothes, disappearing objects"

Params: 832x480, steps 30, guidance 6.0, seed 7 (primary) + seed 21 (S2 variance). Retry budget 3/shot. No B-render inputs (protocol purity).
