"""VH-03 WP-G/H: blind visual evaluation CLI.

`video evaluate image` runs a registered vision model against one image:
blind observation first, deterministic alignment against the supplied
expectations second. Advisory only — never automatic approval.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Annotated

import typer

from video_harness.discovery import DEFAULT_HF_HUB_ROOT
from video_models.qwen_vl import QwenVLAdapter

evaluate_app = typer.Typer(no_args_is_help=True, help="Evaluate images with vision models.")


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


@evaluate_app.command("image")
def evaluate_image(
    model: Annotated[str, typer.Option("--model")] = "qwen-vl-local",
    image: Annotated[str, typer.Option("--image")] = "",
    region: Annotated[str | None, typer.Option(
        "--region", help="Fractional x0,y0,x1,y1 crop to observe.")] = None,
    require: Annotated[list[str] | None, typer.Option("--require", help="Required element (repeatable).")] = None,
    prohibit: Annotated[list[str] | None, typer.Option("--prohibit", help="Prohibited element (repeatable).")] = None,
    expected_count: Annotated[int | None, typer.Option("--expected-count")] = None,
    authorize: Annotated[bool, typer.Option("--authorize")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Blind-observe one image and align against expectations (advisory)."""
    from video_cli.generate import _require_authorization

    _require_authorization(authorize)
    if not image:
        typer.echo("error: --image is required")
        raise typer.Exit(code=1)
    image_path = Path(image)
    if not image_path.is_absolute():
        image_path = Path.cwd() / image_path
    if not image_path.is_file():
        typer.echo(f"error: image not found: {image}")
        raise typer.Exit(code=1)

    box = None
    if region:
        try:
            x0, y0, x1, y1 = (float(v) for v in region.split(","))
            box = (x0, y0, x1, y1)
        except ValueError:
            typer.echo("error: --region must be x0,y0,x1,y1 fractions")
            raise typer.Exit(code=1)

    from video_harness.registry import RegistryError, default_registry_path, load_registry
    from video_models.receipts import ReceiptStore

    reg_path = Path(registry) if registry else default_registry_path(_repo_root())
    try:
        entry = load_registry(reg_path).get(model)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if entry.adapter != QwenVLAdapter.name:
        typer.echo(f"error: {model} has no vision adapter (adapter={entry.adapter or 'none'})")
        raise typer.Exit(code=1)
    installation = Path(entry.installation) if entry.installation else None
    if installation is None or not installation.is_dir():
        typer.echo(f"error: installation not found: {entry.installation or 'unknown'}")
        raise typer.Exit(code=1)
    script = _disc_repo_root_script()
    receipts = ReceiptStore(
        Path(runs_root) if runs_root else _repo_root() / "runs")
    adapter = QwenVLAdapter(
        model_dir=installation, python=_video_python(),
        script=script, receipts=receipts, model_id=entry.id,
        checkpoint_repo=entry.checkpoint.repo,
        checkpoint_revision=entry.checkpoint.revision,
        checkpoint_digests=dict(entry.checkpoint.digests))
    result = adapter.observe(str(image_path), allow_inference=True,
                             request_id=f"eval-{uuid.uuid4().hex[:8]}",
                             timeout_s=max_wall_s, region=box)
    if result.status.value != "succeeded" or result.observation is None:
        typer.echo(f"status: {result.status.value}")
        if result.error:
            typer.echo(f"error: {result.error}")
        raise typer.Exit(code=2)
    alignment = QwenVLAdapter.align(
        result.observation, required=list(require or []),
        prohibited=list(prohibit or []), expected_count=expected_count)
    if as_json:
        typer.echo(json.dumps({
            "status": result.status.value,
            "observation": result.observation.model_dump(),
            "alignment": alignment.model_dump()}, indent=2))
    else:
        typer.echo(f"subjects: {result.observation.subjects}")
        typer.echo(f"count: {result.observation.character_count}")
        typer.echo(f"objects: {result.observation.objects}")
        typer.echo(f"setting: {result.observation.setting}")
        if result.observation.uncertainties:
            typer.echo(f"uncertain: {result.observation.uncertainties}")
        typer.echo("alignment (advisory):")
        for verdict in alignment.verdicts:
            typer.echo(f"  [{verdict.verdict}] {verdict.kind}: "
                        f"{verdict.requirement} ({verdict.detail})")
        if alignment.pass_rate is not None:
            typer.echo(f"  pass rate: {alignment.pass_rate:.2f}")
    return None


def _disc_repo_root_script() -> Path:
    return _repo_root() / "tools" / "vh03" / "vl_observe.py"


def _video_python() -> Path:
    import sys

    return Path(sys.executable)
