# VM-01 — View correspondence

## 1. Checks

`productions/vm-01/view-correspondence.json` records the front/rear
correspondence for Volker and Julia:

| Check | Volker | Julia |
|---|---|---|
| Same actor ID | PASS | PASS |
| Same joint count (14) | PASS | PASS |
| Same joint pivots | PASS | PASS |
| Same ground anchor | PASS | PASS |
| Costume palette | PASS | PASS |
| Hair identity | PASS | PASS |
| Accessory identity | PASS | PASS |

## 2. Identity evidence

Identity is carried by:

- silhouette and body proportions;
- hair colour and shape;
- suit palette and shoulder construction;
- accessory identity (Volker's tie/lapel pin; Julia's notebook and scarf);
- the shared joint hierarchy and ground anchor.

## 3. Expected occlusion

The following are naturally hidden in rear views and are not identity loss:

- face and facial expression;
- tie and front badge;
- front pockets and lapels;
- front scarf knot.

Rear views add back-specific components: rear hair mass, centre part, back
yoke, centre seam, rear collar and vent.

## 4. Limits

- Correspondence is 2D artwork correspondence, not a 3D reconstruction.
- The three-quarter views are approximations; they are not continuous rotation.
- Rear views have no expression channels.
- The view set is not a general multi-view actor system; it is a qualified
  two-actor set with documented preparation.
