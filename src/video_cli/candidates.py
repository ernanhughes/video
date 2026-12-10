"""VH-03 WP-H/I/K: candidate workflows — propose, observe, compare, accept.

Fixed pipeline, no auto-accept: generation (Jeveration) -> blind
observation (vision model) -> deterministic alignment -> advisory ranking ->
explicit human acceptance. Resume-safe: existing sets are reused, only
missing steps execute.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path
from typing import Annotated

import typer

from video_harness.arena import (
    ArenaError,
    ArenaStore,
    AssessmentRecord,
    CandidateRecord,
    HumanDecision,
    accept as arena_accept,
    rank_advisory,
)
from video_harness.discovery import DEFAULT_HF_HUB_ROOT
from video_models.assess import assess_file, verdict
from video_models.receipts import sha256_file

candidates_app = typer.Typer(no_args_is_help=True, help="Candidate sets: propose, observe, compare, accept.")


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _arena_root(explicit: str | None) -> Path:
    return Path(explicit) if explicit else _repo_root() / "arena"


def _runs_root(explicit: str | None) -> Path:
    return Path(explicit) if explicit else _repo_root() / "runs"


def _case_spec(case: str | None, prompt: str | None, required: list[str] | None,
               prohibited: list[str] | None, expected_count: int | None) -> dict:
    if case is None:
        if not prompt:
            raise typer.Exit(code=1)
        return {"prompt": prompt, "required": list(required or []),
                "prohibited": list(prohibited or []),
                "expected_count": expected_count, "corpus": None, "case": None}
    corpus_path = (_repo_root() / "benchmarks" / "visual" / "v0.1" / "cases.json")
    try:
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        typer.echo(f"error: cannot load benchmark corpus: {exc}")
        raise typer.Exit(code=1)
    matches = [item for item in corpus.get("cases", []) if item["id"] == case]
    if not matches:
        typer.echo(f"error: unknown benchmark case {case!r}")
        raise typer.Exit(code=1)
    item = matches[0]
    return {"prompt": prompt or item["prompt"],
            "required": list(required or []) or list(item.get("required", [])),
            "prohibited": list(prohibited or []) or list(item.get("prohibited", [])),
            "expected_count": item.get("expected_count", expected_count),
            "corpus": corpus.get("version"), "case": case}


def _candidate_reusable(
    existing: CandidateRecord | None,
    model: str,
    request,
    spec: dict,
    execution_identity: str,
) -> bool:
    """True when a previously generated candidate can be safely reused.

    Reuse is bound to the complete execution identity — generator (model)
    identity, request fingerprint (prompt, seed, conditioning), adapter
    version and checkpoint identity — plus the artifact still existing with
    its recorded digest. A matching output digest alone is insufficient.
    """
    if existing is None:
        return False
    if existing.generator != model:
        return False
    if existing.request_fingerprint != request.fingerprint:
        return False
    if not execution_identity or existing.execution_identity != execution_identity:
        return False
    if not existing.artifact_path or not existing.artifact_digest:
        return False
    artifact = Path(existing.artifact_path)
    if not artifact.is_file():
        return False
    try:
        return sha256_file(artifact) == existing.artifact_digest
    except OSError:
        return False


def _execution_identity(model: str, entry, request) -> str:
    """Digest of everything that determines the requested execution."""
    payload = {
        "model_id": model,
        "adapter": entry.adapter,
        "adapter_version": entry.adapter_version,
        "checkpoint_repo": entry.checkpoint.repo,
        "checkpoint_revision": entry.checkpoint.revision,
        "checkpoint_digests": dict(entry.checkpoint.digests),
        "conditioning": request.conditioning,
        "request_fingerprint": request.fingerprint,
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()

def _build_jeveration(model: str, registry: str | None, hub_root: str,
                      runs_root: str | None):
    from video_cli.generate import _build_adapter
    return _build_adapter(model, registry, hub_root, runs_root)


def _build_vision(model: str, registry: str | None, runs_root: str | None):
    from video_harness.registry import RegistryError, default_registry_path, load_registry
    from video_models.qwen_vl import QwenVLAdapter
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
    import sys

    return QwenVLAdapter(
        model_dir=installation, python=Path(sys.executable),
        script=_repo_root() / "tools" / "vh03" / "vl_observe.py",
        receipts=ReceiptStore(_runs_root(runs_root)), model_id=entry.id,
        checkpoint_repo=entry.checkpoint.repo,
        checkpoint_revision=entry.checkpoint.revision,
        checkpoint_digests=dict(entry.checkpoint.digests))


@candidates_app.command("propose")
def candidates_propose(
    target: Annotated[str, typer.Option("--target")] = "",
    case: Annotated[str | None, typer.Option("--case")] = None,
    prompt: Annotated[str | None, typer.Option("--prompt")] = None,
    model: Annotated[str, typer.Option("--model")] = "jeveration-local",
    count: Annotated[int, typer.Option("--count")] = 4,
    seed_base: Annotated[int, typer.Option("--seed-base")] = 7,
    authorize: Annotated[bool, typer.Option("--authorize")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """Generate N candidates for a frozen spec (no observation yet)."""
    from video_cli.generate import _require_authorization

    _require_authorization(authorize)
    if not target:
        typer.echo("error: --target is required (e.g. arena-bench001-v1)")
        raise typer.Exit(code=1)
    spec = _case_spec(case, prompt, None, None, None)
    if not spec["prompt"]:
        typer.echo("error: --prompt or --case is required")
        raise typer.Exit(code=1)
    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
        typer.echo(f"resuming candidate set {target} "
                   f"({len(candidate_set.candidates)} candidates recorded)")
    except ArenaError:
        candidate_set = store.create(target, spec)
    adapter, _entry = _build_jeveration(model, registry, hub_root, runs_root)
    from video_runtime.providers import GenerationRequest, GenerationStatus, GuardedProvider, ResourceBudget

    for index in range(count):
        seed = seed_base + index
        cand_id = f"c{index:02d}"
        existing = next((c for c in candidate_set.candidates if c.id == cand_id), None)
        # Resume: reuse a previously generated artifact only when it was
        # produced for the same execution configuration — same generator
        # (model), same request fingerprint (prompt, seed, conditioning) —
        # and the artifact still exists with its recorded digest. Binding to
        # fingerprint/model/conditioning (not merely the output digest)
        # prevents silently reusing an artifact from a different spec.
        request = GenerationRequest(
            id=f"cand-{uuid.uuid4().hex[:8]}", kind="image", prompt=spec["prompt"],
            seed=seed, conditioning={"jeveration_task": "text_to_image",
                                      "candidate_set": target},
            budget=ResourceBudget(max_wall_s=max_wall_s))
        identity = _execution_identity(model, _entry, request)
        if _candidate_reusable(existing, model, request, candidate_set.spec,
                               identity):
            typer.echo(f"{cand_id}: already present (seed {seed}), skipping")
            continue
        result = GuardedProvider(adapter).submit(request, allow_inference=True)
        if result.status != GenerationStatus.SUCCEEDED or not result.outputs:
            typer.echo(f"{cand_id}: generation {result.status.value} ({result.error}); "
                       "will be retried on next resume")
            candidate_set.candidates.append(CandidateRecord(
                id=cand_id, generator=model,
                request_fingerprint=request.fingerprint,
                seed=seed, prompt=spec["prompt"], artifact_path="",
                artifact_digest="", technical_valid=None,
                execution_identity=identity,
                technical_notes=f"{result.status.value}: {result.error or ''}",
                created_run=str(result.provenance.params.get("run_id", ""))))
            store.save(candidate_set)
            continue
        artifact = Path(result.outputs[0])
        findings = assess_file(artifact, requested_dimensions=[512, 512],
                               expected_digest=None)
        ok = verdict([findings]) == "PASS"
        candidate_set.candidates.append(CandidateRecord(
            id=cand_id, generator=model,
            request_fingerprint=request.fingerprint, seed=seed,
            prompt=spec["prompt"], artifact_path=str(artifact),
            artifact_digest=sha256_file(artifact),
            technical_valid=ok,
            execution_identity=identity,
            technical_notes="; ".join(f"{k}={v}" for k, v in findings["checks"].items()),
            created_run=str(result.provenance.params.get("run_id", ""))))
        store.save(candidate_set)
        typer.echo(f"{cand_id}: ok (seed {seed})")
    typer.echo(f"set {target}: {len(candidate_set.candidates)} candidates proposed")


@candidates_app.command("observe")
def candidates_observe(
    target: Annotated[str, typer.Option("--set")] = "",
    model: Annotated[str, typer.Option("--model")] = "qwen-vl-local",
    authorize: Annotated[bool, typer.Option("--authorize")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    with_identity: Annotated[bool, typer.Option("--with-identity", help="Attach CLIP + face-geometry specialist evidence.")] = False,
    character: Annotated[str | None, typer.Option("--character")] = None,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """Blind-observe candidates lacking assessments, then align (advisory)."""
    from video_cli.generate import _require_authorization
    from video_models.qwen_vl import QwenVLAdapter

    _require_authorization(authorize)
    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    adapter = _build_vision(model, registry, runs_root)
    pending: list[CandidateRecord] = []
    for candidate in candidate_set.candidates:
        assessment = candidate_set.assessments.get(candidate.id)
        if assessment is None:
            pending.append(candidate)
            continue
        # Invalidate a stale assessment: if the artifact's current digest no
        # longer matches the recorded digest, the assessment belongs to
        # different contents and must not be reused.
        current_digest: str | None = None
        if candidate.artifact_path and Path(candidate.artifact_path).is_file():
            try:
                current_digest = sha256_file(Path(candidate.artifact_path))
            except OSError:
                current_digest = None
        if current_digest is not None and current_digest == candidate.artifact_digest:
            continue  # assessment still valid for the current artifact
        typer.echo(f"{candidate.id}: artifact digest changed, invalidating "
                   f"stale assessment")
        del candidate_set.assessments[candidate.id]
        pending.append(candidate)
    if not pending:
        typer.echo(f"set {target}: all {len(candidate_set.candidates)} candidates already assessed")
        if with_identity:
            _attach_identity_evidence(candidate_set, store, character, runs_root)
        return
    for candidate in pending:
        result = adapter.observe(candidate.artifact_path, allow_inference=True,
                                 timeout_s=max_wall_s)
        if result.status.value != "succeeded" or result.observation is None:
            typer.echo(f"{candidate.id}: observation {result.status.value} ({result.error})")
            raise typer.Exit(code=2)
        alignment = QwenVLAdapter.align(
            result.observation,
            required=list(candidate_set.spec.get("required", [])),
            prohibited=list(candidate_set.spec.get("prohibited", [])),
            expected_count=candidate_set.spec.get("expected_count"),
            observation_id=result.request_id)
        candidate_set.assessments[candidate.id] = AssessmentRecord(
            candidate_id=candidate.id, evaluator=model,
            observation=result.observation.model_dump(),
            verdicts=[v.model_dump() for v in alignment.verdicts],
            pass_rate=alignment.pass_rate, evaluation_run=result.request_id)
        store.save(candidate_set)
        typer.echo(f"{candidate.id}: observed, pass_rate={alignment.pass_rate}")
    typer.echo(f"set {target}: {len(pending)} candidates assessed")
    if with_identity:
        _attach_identity_evidence(candidate_set, store, character, runs_root)


def _attach_identity_evidence(candidate_set, store, character: str | None,
                               runs_root: str | None) -> None:
    """Run CLIP batch + Haar counts over assessed candidates vs a character
    reference and store per-candidate identity dicts. Advisory measurements,
    never verdicts by themselves (see video_harness.identity rules)."""
    import json
    import subprocess
    import sys

    from video_harness.characters import CharacterStore

    if not character:
        typer.echo("error: --with-identity needs --character CHAR-ID")
        raise typer.Exit(code=1)
    try:
        record = CharacterStore(_repo_root() / "characters").load(character)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    refs = record.appearances[0].references if record.appearances else []
    if not refs:
        typer.echo(f"error: {character} has no reference assets")
        raise typer.Exit(code=1)
    reference = refs[0].path
    artifacts = [c.artifact_path for c in candidate_set.candidates
                 if c.id in candidate_set.assessments]
    if not artifacts:
        typer.echo("no assessed candidates to measure")
        return
    out_dir = _repo_root() / "build" / "vh04" / "ident-cli"
    out_dir.mkdir(parents=True, exist_ok=True)
    clip_out = out_dir / f"{candidate_set.id}-clip.json"
    snap = ("C:/huggingface_models/hub/models--timm--vit_large_patch14_clip_336.openai"
            "/snapshots/81e38efc4637de5023b10e75a7f9bd1c6fa6b010/open_clip_model.safetensors")
    completed = subprocess.run(
        [r"C:\tools\Jeveration\.venv\Scripts\python.exe",
         str(_repo_root() / "tools" / "vh03" / "clip_similarity.py"),
         "--model", snap, "--reference", reference,
         "--candidates", *artifacts, "--out", str(clip_out)],
        capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        typer.echo(f"error: CLIP batch failed: {(completed.stderr or '')[-500:]}")
        raise typer.Exit(code=2)
    cosines = {entry["candidate"]: entry["cosine"]
               for entry in json.loads(clip_out.read_text(encoding="utf-8"))["similarities"]}
    haar_out = out_dir / f"{candidate_set.id}-haar.json"
    completed = subprocess.run(
        [sys.executable, str(_repo_root() / "tools" / "vh03" / "mp_signals.py"),
         "--images", *artifacts, "--out", str(haar_out)],
        capture_output=True, text=True, check=False)
    counts = {}
    if completed.returncode == 0:
        try:
            counts = {entry["image"]: entry.get("face_count")
                      for entry in json.loads(haar_out.read_text(encoding="utf-8"))["images"]}
        except (OSError, ValueError, KeyError):
            counts = {}
    for candidate in candidate_set.candidates:
        assessment = candidate_set.assessments.get(candidate.id)
        if assessment is None:
            continue
        assessment.identity = {
            "reference": reference,
            "clip_cosine": cosines.get(candidate.artifact_path),
            "haar_face_count": counts.get(candidate.artifact_path),
            "method": "open_clip ViT-L/14-336 cosine + opencv-haar+nms count",
        }
    store.save(candidate_set)
    typer.echo(f"identity evidence attached for {len(cosines)} candidates")


@candidates_app.command("compare")
def candidates_compare(
    target: Annotated[str, typer.Option("--set")] = "",
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Advisory ranking of assessed candidates. Never auto-accepts."""
    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    ranking = rank_advisory(candidate_set)
    store.save(candidate_set)
    if as_json:
        typer.echo(json.dumps({"set": target,
                               "ranking": [entry.model_dump() for entry in ranking]},
                              indent=2))
        return
    typer.echo(f"advisory ranking for {target}:")
    for position, entry in enumerate(ranking, start=1):
        assessment = candidate_set.assessments.get(entry.candidate_id)
        ident = ""
        if assessment is not None and assessment.identity:
            ident = (f" clip={assessment.identity.get('clip_cosine')} "
                     f"faces={assessment.identity.get('haar_face_count')}")
        typer.echo(f"  {position}. {entry.candidate_id} "
                   f"(score={entry.score}: {entry.basis}){ident}")


@candidates_app.command("estimate")
def candidates_estimate(
    count: Annotated[int, typer.Option("--count")] = 60,
    model: Annotated[str, typer.Option("--model")] = "jeveration-local",
    capability: Annotated[str, typer.Option("--capability")] = "text_to_image",
    warm_saving: Annotated[float, typer.Option("--warm-saving")] = 0.0,
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Project batch cost from measured receipts (no inference)."""
    import json as _json

    from video_harness.costs import estimate_batch
    from video_models.receipts import ReceiptStore

    estimate = estimate_batch(ReceiptStore(_runs_root(runs_root)),
                              model, capability, count, warm_saving_s=warm_saving)
    if as_json:
        typer.echo(_json.dumps(estimate, indent=2))
        return
    if "error" in estimate:
        typer.echo(f"error: {estimate['error']}")
        raise typer.Exit(code=1)
    per = estimate["per_unit_s"]
    typer.echo(f"{model} {capability}: n={per['n']} "
               f"mean={per['mean']}s range=[{per['min']},{per['max']}]s")
    typer.echo(f"{count} units, warm saving {warm_saving}s/unit -> "
               f"{estimate['projected_total_s']['mean']}s "
               f"(range {estimate['projected_total_s']['range']}s)")


@candidates_app.command("accept")
def candidates_accept(
    target: Annotated[str, typer.Option("--set")] = "",
    candidate: Annotated[str, typer.Option("--candidate")] = "",
    by: Annotated[str, typer.Option("--by")] = "",
    rationale: Annotated[str, typer.Option("--rationale")] = "",
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """Record an explicit human acceptance (never automatic)."""
    from video_harness.arena import ArenaError

    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
        decision: HumanDecision = arena_accept(candidate_set, candidate, by=by, rationale=rationale)
        store.save(candidate_set)
    except ArenaError as exc:
        typer.echo(f"error: {exc}")
        raise typer.Exit(code=1) from exc
    typer.echo(f"accepted {decision.accepted_id} by {decision.decided_by}: {decision.rationale}")


@candidates_app.command("list")
def candidates_list(
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """List candidate sets."""
    store = ArenaStore(_arena_root(arena_root))
    ids = store.list_ids()
    if not ids:
        typer.echo("No candidate sets.")
        return
    for set_id in ids:
        candidate_set = store.load(set_id)
        decided = (candidate_set.human_decision.accepted_id
                   if candidate_set.human_decision else "undecided")
        typer.echo(f"- {set_id}: {len(candidate_set.candidates)} candidates, "
                   f"{len(candidate_set.assessments)} assessed, {decided}")


@candidates_app.command("inspect")
def candidates_inspect(
    target: Annotated[str, typer.Option("--set")] = "",
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Show a candidate set."""
    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(candidate_set.model_dump_json(indent=2))
        return
    typer.echo(f"set: {candidate_set.id} (created {candidate_set.created_at})")
    typer.echo(f"spec: {candidate_set.spec.get('prompt', '?')[:100]}")
    for candidate in candidate_set.candidates:
        assessment = candidate_set.assessments.get(candidate.id)
        typer.echo(f"  {candidate.id}: seed={candidate.seed} "
                   f"tech={'ok' if candidate.technical_valid else 'ISSUES'} "
                   f"pass_rate={assessment.pass_rate if assessment else 'unassessed'}")
    for entry in candidate_set.ranking:
        typer.echo(f"  rank: {entry.candidate_id} ({entry.score}: {entry.basis})")
    if candidate_set.human_decision:
        typer.echo(f"  decision: {candidate_set.human_decision.accepted_id} "
                   f"by {candidate_set.human_decision.decided_by}")


@candidates_app.command("run-loop")
def candidates_run_loop(
    target: Annotated[str, typer.Option("--target")] = "",
    case: Annotated[str | None, typer.Option("--case")] = None,
    prompt: Annotated[str | None, typer.Option("--prompt")] = None,
    model: Annotated[str, typer.Option("--model")] = "jeveration-local",
    evaluator: Annotated[str, typer.Option("--evaluator")] = "qwen-vl-local",
    count: Annotated[int, typer.Option("--count")] = 4,
    seed_base: Annotated[int, typer.Option("--seed-base")] = 7,
    authorize: Annotated[bool, typer.Option("--authorize")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """Fixed workflow: propose (if needed) -> observe missing -> compare.

    Resume-safe; never auto-accepts. Human acceptance is a separate command.
    """
    from video_cli.generate import _require_authorization

    _require_authorization(authorize)
    store = ArenaStore(_arena_root(arena_root))
    try:
        candidate_set = store.load(target)
        typer.echo(f"resuming set {target} "
                   f"({len(candidate_set.candidates)} candidates, "
                   f"{len(candidate_set.assessments)} assessed)")
    except Exception:
        candidates_propose(target=target, case=case, prompt=prompt, model=model,
                           count=count, seed_base=seed_base, authorize=authorize,
                           max_wall_s=max_wall_s, registry=registry, hub_root=hub_root,
                           runs_root=runs_root, arena_root=arena_root)
        candidate_set = store.load(target)
    if len([c for c in candidate_set.candidates if c.id not in candidate_set.assessments]) > 0:
        candidates_observe(target=target, model=evaluator, authorize=authorize,
                           max_wall_s=max_wall_s, registry=registry,
                           runs_root=runs_root, arena_root=arena_root)
    candidates_compare(target=target, arena_root=arena_root)
    typer.echo("run-loop complete: advisory only — use `video candidates accept` to decide.")
