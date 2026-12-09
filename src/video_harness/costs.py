"""VH-03 WP-K: cost estimation from measured receipts.

No models, no projections from thin air: every number comes from retained
execution receipts. Uncertainty is reported from sample counts.
"""

from __future__ import annotations

from pathlib import Path

from video_models.receipts import ReceiptStore


def _walls(store: ReceiptStore, model_id: str, capability_prefix: str) -> list[float]:
    walls = []
    for run_id in store.list_ids():
        try:
            receipt = store.get(run_id)
        except Exception:
            continue
        if receipt.model_id != model_id:
            continue
        if not receipt.capability.startswith(capability_prefix):
            continue
        if receipt.exit_status != "succeeded" or receipt.wall_s is None:
            continue
        walls.append(receipt.wall_s)
    return walls


def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "mean": None, "min": None, "max": None}
    return {"n": len(values), "mean": sum(values) / len(values),
            "min": min(values), "max": max(values)}


def estimate_batch(store: ReceiptStore, model_id: str, capability_prefix: str,
                   count: int, warm_saving_s: float = 0.0) -> dict:
    """Project a batch of `count` sequential executions.

    warm_saving_s: measured per-request saving of persistent residency
    (0 = one-shot cold loads). Range from min/max when n is small.
    """
    stats = summarize(_walls(store, model_id, capability_prefix))
    if stats["n"] == 0:
        return {"model": model_id, "capability": capability_prefix,
                "count": count, "error": "no successful receipts; cannot estimate"}
    mean = stats["mean"] or 0.0
    per_unit = max(0.0, mean - warm_saving_s)
    return {"model": model_id, "capability": capability_prefix, "count": count,
            "per_unit_s": {"mean": round(mean, 1), "min": stats["min"],
                           "max": stats["max"], "n": stats["n"]},
            "warm_saving_s": warm_saving_s,
            "projected_total_s": {"mean": round(per_unit * count, 1),
                                  "range": [round(max(0.0, (stats["min"] or 0.0)
                                                     - warm_saving_s) * count, 1),
                                            round(max(0.0, (stats["max"] or 0.0)
                                                     - warm_saving_s) * count, 1)]}}
