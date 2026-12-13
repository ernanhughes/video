# VP-02 — Director

## 1. Call

One free Worker call to `opencode/mimo-v2.6-flash-free`:

- request: `productions/vp-02/director/request.json`
- raw result: `productions/vp-02/director/result.json`
- work request: `wrq_1836551639a69ef0efa85bc36296659c`
- elapsed: 114.94 s
- raw structured output valid: **yes**
- shots: **12**
- proposed total: **74.0 s**
- unsupported actions: **none**

## 2. Proposal

The model proposed a 12-shot plan: establishing rear silhouette, Sheila's
entry, over-Sheila's-shoulder two-shot, profile two-shot, bag/lead handling,
Patrick's close-ups, the long plea, the retreat/restage, the pen/envelope
insert, and the fridge closing. It explicitly asked for a visible pen handoff
and a rear-view composition.

## 3. Execution substitutions

| Proposal | Execution |
|---|---|
| Sheila enters frame-right | She enters from stage-left, matching the kitchen door layout |
| Profile two-shot | Front two-shot; no profile actor view is qualified |
| s10 `restage_cut` | Cut-based repositioning to the counter |
| s11 insert | Visible stylized hand/pen/envelope insert |
| s12 over-shoulder at fridge | Patrick rear foreground, Sheila front at fridge |

These are authored execution substitutions, not hidden model decisions.

## 4. What the model did not provide

- exact start times for dialogue;
- exact blocking coordinates;
- a physical hand IK path;
- a qualified profile view;
- proof that the performance reads emotionally.

Perceived emotion is **NOT_EVALUATED**.

## 5. Evidence

- `director/result.json`
- `director/request.json`
- `director/resolved.json`
- `productions/vp-02/timeline.json`
