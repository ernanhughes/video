# 14 — Known Limitations

1. **Rigid hold, not grasp.** Fingers, wrap, and contact forces don't exist. The cup tracks the wrist exactly — acceptable for blocking, not for close-up believability.
2. **Staged reach.** Arm/spine motion is authored trigonometry with a STAGED label, explicitly not extracted motion. A reach extracted from video (ANIME-03 pipeline applied to arms) is future work.
3. **No sitting.** Sit anchor defined; no sit motion. Chair is dressing.
4. **Door unarticulated.** Hinge anchor recorded; no opening animation or walk-through-door retiming.
5. **Release snap.** Props teleport to the recorded release transform (position exact, rotation neutral) — a visible pop on close inspection; no settle physics.
6. **Validator blind spots.** Release poses intersecting other props, reach targets beyond arm span (silent over-extension — mitigated by authored geometry, not checked), and knee-pole flips on novel motions are not caught deterministically.
7. **Dollhouse scale.** 1.29 m walls scaled 1.6×; furniture at 1.0× except desk 1.8×. Mixed scales are recorded per instance but stylistically inconsistent under scrutiny.
8. **Single character.** Double-hold/shared-hold and character–character interaction untested (contracts reserve the shape).
9. **IK narrow.** One walk, one pole setting; stance detector is quartile-based; bake multi-run variance unmeasured.
10. **No voice/face.** Unchanged from ANIME-03; dialogue remains future scope.
