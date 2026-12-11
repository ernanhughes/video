# VS-03 — Graphical operation language

Implementation: `src/video_harness/vector_ops.py`. Tests:
`tests/test_vector_ops.py` (11 passing).

## 1. Closed operation schema

`GraphicalOperation { version, op, params }`, version `vs03-ops/0.1`.
Supported operations:

| Operation | Meaning |
|---|---|
| `create_group` | create `<g id>` under root or an existing group, with a semantic role |
| `add_rect` | rectangle primitive in a group |
| `add_circle` | circle primitive |
| `add_ellipse` | ellipse primitive |
| `add_path` | path primitive from an explicit `d` string |
| `add_text` | static text element |
| `set_fill` | change fill on an existing element/group |
| `set_stroke` | change stroke |
| `set_transform` | translate/rotate/scale only |
| `set_visibility` | `display` inline/none |
| `set_text` | change a `<text>` value |
| `set_anchor` | attach a named anchor to a component |

No eval, no Python/JavaScript, no filesystem/network commands, no unknown
fields. Duplicate ids, unknown groups/targets/parents, invalid colours,
invalid transforms and non-text `set_text` targets are rejected.

## 2. Compilation

`compile_operations(...)` builds the SVG tree, then:

1. validates it with the accepted VS-01 safe profile;
2. constructs an explicit component map from the real group ids and roles;
3. validates the component map (digest, groups, parents, anchors);
4. returns exact SVG text, source digest, component map JSON and metrics.

There is no silent correction. A malformed operation sequence returns
`ok=False` with diagnostics. A bounded repair layer is future work and must
be recorded separately if added.

## 3. Determinism

Compiling the same operation list twice produced identical SVG and digests
in tests. The compiler adds no timestamps or random ids.

## 4. Demonstrated asset construction

VS-03 demo (`examples/harness/vector-operations/`) compiles:

- character `CHAR-AVERY-OPS` (9 groups, 12 primitives);
- door `PROP-DOOR-OPS` (frame, door, handle, label);
- terminal `PROP-TERMINAL-OPS` (case, screen, text);
- lamp `PROP-LAMP-OPS` (base, lens, handle).

All pass the safe profile and component-map validation. See the production
review for rendered results.

## 5. Limitations

- No `attach_component`, booleans, gradients/masks in operations yet.
- Path data is supplied by the proposer; the compiler validates structure
  and safety, not artistic meaning.
- No model generated these sequences; model construction remains
  **NOT_EVALUATED**.
- Operation vocabulary is intentionally small; do not generalise it before
  the benchmark demonstrates value.
