# VS-06 — Performance and dialogue

## 1. Performance structure

The film is a 30.0 s, seven-shot two-hander. Maya is the resident engineer;
Theo enters with a service tablet. The terminal updates autonomously; both
engineers react and step back; the film ends on a held pattern and a 2D push-in.

| Shot | Performance channel |
|---|---|
| s1 | Maya idle, hand/screen contact 0.97–1.27 s, discovery/concern after terminal update |
| s2 | Theo enters, contact-constrained walk, Maya turns/looks |
| s3 | Theo approaches, hesitates, Maya watches |
| s4 | speaker/listener exchange; speaker mouth follows own WAV envelope |
| s5 | terminal-only insert; no actor performance |
| s6 | both retreat; Theo speaks; Maya concern vs Theo concealed fear |
| s7 | held concern/fear, gaze to terminal, push-in |

## 2. Dialogue

Exact retained lines:

| Speaker | Text | Start | Duration |
|---|---|---|---|
| Maya | The terminal started updating itself. | 11.50 s | 2.2441 s |
| Theo | Nothing is scheduled. Show me. | 14.20 s | 2.6942 s |
| Maya | There is no log. | 17.15 s | 1.4343 s |
| Theo | Step back from the desk. | 22.70 s | 1.7709 s |

Voices: Microsoft Zira Desktop (Maya), Microsoft David Desktop (Theo), rate 2,
retained 16-bit PCM WAVs. No line was regenerated or reworded.

Captions in the canonical project show `MAYA:` or `THEO:` plus the exact line.
The final mix peak is below 0.9; dialogue is present in every expected window.
No overlap between lines; the shortest gap is 0.45 s.

## 3. Speaker activity

Only the attributed speaker opens the mouth. The listener uses a still mouth
plus a listening recipe.

- 246 speech frames traced across the four lines.
- Mouth openness is derived from the waveform RMS: `0.05` below the 0.12 gate,
  otherwise `0.2 + 0.8·level`.
- Audio-level/mouth-open correlation: **0.9906**.
- The tests assert that at high audio levels the speaker's mouth is open
  (>0.2) and the listener's is closed (≤0.05).
- This is **amplitude-driven mouth activity, not lip-sync**. No viseme or
  phoneme alignment exists.

## 4. Performance recipes

Version `vs06-recipes/0.1`; sidecar `catalogue/catalogue.json` (RECIPE entry)
and `director/performance-spec` data in the manifest.

| Recipe | Intended | Observable channels |
|---|---|---|
| attentive_listening | attention | head turn, gaze held, still mouth |
| guarded_listening | caution | head turn, tense mouth, slightly raised arms |
| discovery | surprise | head recoil, raised brows, open mouth |
| concern | concern | eyebrow angle, head tilt, still mouth |
| concealed_fear | controlled fear | lean back, raised guard, tense mouth |
| hesitation | uncertainty | partial arm lift, head check, gaze shift |
| reassurance | relief | smile, small head nod |

These are authored overlays on existing pose channels. They do not use a new
animation representation. Intended emotion is not treated as perceived emotion.

## 5. Event / interpretation / performance

The film separates three layers:

- **Event:** the terminal changes state autonomously; Maya touches the screen
  before the change; Theo enters and speaks.
- **Interpretation:** Maya is concerned/curious; Theo is more guarded/fearful.
  This is a directorial interpretation because the source does not specify the
  exact emotional labels.
- **Observable performance:** gaze, head/torso angles, arm guard, expression
  and mouth activity. These are the measured channels; audience perception is
  not measured.

## 6. Contact and causality

Maya's hand intersects the terminal screen at world `(1075.6, 382.0)`:

- IK reachable; residual **0.00 px**;
- accepted contact frames 29–38 in s1;
- terminal update starts at frame 66 (2.2 s), after the hand withdraws;
- `contact.causal = false`; both terminal changes are marked `autonomous`.

This is a deliberate correction from VS-05: VS-05 used a contact-gated press;
VS-06's source says the terminal updates itself. Causality is preserved rather
than reusing the press mechanism.

## 7. Emotional contrast

Maya: concern recipe, inward brows, head toward terminal, contact then
withdrawal.

Theo: guarded listening, hesitation on approach, concealed fear after the
pattern change, tablet held throughout.

The distinction is authored and visible in the expressions/pose. It is not an
observer-validated emotional result. The model proposal chose concern for Theo
in beats 6–7; the deterministic film chose concealed fear. The still comparison
shows the difference.

## 8. Limits

- No genuine lip-sync.
- No finger articulation or pressure.
- No body turn; 2D front-facing cutouts.
- No reaction close-ups; captions carry speaker attribution.
- No independent perception assessment.
- No claim that the model's performance direction is better than the
  deterministic direction.
