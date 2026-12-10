"""VH-03 WP-F: Qwen2.5-VL observation adapter (isolated subprocess).

Blind observation first, deterministic alignment second. The model never
sees the scene specification: `observe()` describes with a fixed neutral
prompt; `align()` is ordinary software comparing the observation against
required/prohibited lists. Uncertainty is explicit — unknown fields stay
null and propagate as UNCERTAIN, never as guesses.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from video_runtime.providers import GenerationStatus

from .execution import ExecutionError, publish_outputs, run_isolated
from .receipts import ExecutionReceipt, ReceiptStore, sha256_file

ADAPTER_VERSION = "0.1"
GATE_ENV_VAR = "VIDEO_ALLOW_GENERATIVE"


class AdapterError(RuntimeError):
    pass


class Observation(BaseModel):
    image: str = ""
    subjects: list[str] = Field(default_factory=list)
    character_count: int | None = None
    objects: list[str] = Field(default_factory=list)
    positions: dict[str, str] = Field(default_factory=dict)
    setting: str | None = None
    properties: dict[str, str] = Field(default_factory=dict)
    uncertainties: list[str] = Field(default_factory=list)
    raw: str = ""


class ObservationResult(BaseModel):
    request_id: str
    status: GenerationStatus
    observation: Observation | None = None
    error: str | None = None


class RequirementVerdict(BaseModel):
    requirement: str
    kind: str  # "required" | "prohibited" | "count"
    verdict: str  # PASS | FAIL | UNCERTAIN
    detail: str = ""
    predicate: str = ""          # typed predicate name, e.g. "subject_present"
    operator: str = ""           # contains | equals | absent | count_equals
    expected: str | int | float | None = None  # expected value
    observed: str | int | float | None = None  # observed value, when determinable
    evidence_source: str = "vision_observation"
    certainty: str = "confirmed"  # confirmed | uncertain | contradicted


class AlignmentResult(BaseModel):
    observation_id: str = ""
    verdicts: list[RequirementVerdict] = Field(default_factory=list)
    pass_rate: float | None = None      # decided PASS / decided (UNCERTAIN excluded)
    coverage: float = 0.0               # decided / total requirements
    satisfaction: float = 0.0           # PASS / total requirements
    contradictions: int = 0             # FAIL count
    unknowns: int = 0                   # UNCERTAIN count
    recommendable: bool = False         # full coverage, no contradictions


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


class QwenVLAdapter:
    """One-shot observation adapter. Each observe() is a cold load."""

    name = "qwen_vl"

    def __init__(
        self,
        *,
        model_dir: Path,
        python: Path,
        script: Path,
        receipts: ReceiptStore,
        model_id: str = "qwen-vl-local",
        checkpoint_repo: str | None = None,
        checkpoint_revision: str | None = None,
        checkpoint_digests: dict[str, str] | None = None,
        evidence_kind: str = "real",
    ):
        self.model_dir = model_dir
        self.python = python
        self.script = script
        self.receipts = receipts
        self.model_id = model_id
        self.checkpoint_repo = checkpoint_repo
        self.checkpoint_revision = checkpoint_revision
        self.checkpoint_digests = dict(checkpoint_digests or {})
        self.evidence_kind = evidence_kind
        missing = [label for label, path in (
            ("model_dir", model_dir), ("python", python), ("script", script))
            if not path.exists()]
        if missing:
            raise AdapterError(f"qwen-vl adapter paths missing: {missing}")

    def capabilities(self) -> dict[str, Any]:
        return {"vision": ["semantic_evaluation (blind observation + deterministic alignment)"],
                "adapter_version": ADAPTER_VERSION}

    def observe(self, image: str, *, allow_inference: bool = False,
                request_id: str = "", timeout_s: float = 1800.0,
                region: tuple[float, float, float, float] | None = None) -> ObservationResult:
        run_id = ExecutionReceipt.new_id()
        run_dir = self.receipts.run_dir(run_id)
        request_id = request_id or f"obs-{run_id[-6:]}"
        base = {
            "run_id": run_id, "request_id": request_id, "model_id": self.model_id,
            "adapter": self.name, "adapter_version": ADAPTER_VERSION,
            "checkpoint_repo": self.checkpoint_repo,
            "checkpoint_revision": self.checkpoint_revision,
            "checkpoint_digests": dict(self.checkpoint_digests),
            "capability": ("vision.semantic_evaluation(region)" if region
                           else "vision.semantic_evaluation(observe)"),
            "prompt": "blind-v1 (fixed neutral prompt; no scene context)",
            "execution_environment": {"mode": "isolated_process",
                                      "python": str(self.python),
                                      "model_dir": str(self.model_dir)},
            "evidence_kind": self.evidence_kind,
        }
        started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if not allow_inference or os.environ.get(GATE_ENV_VAR) != "1":
            return self._finish(base, run_dir, started, GenerationStatus.REFUSED,
                                f"generative inference not authorized "
                                f"(need allow_inference=True and {GATE_ENV_VAR}=1)",
                                None, None)
        image_path = Path(image)
        if not image_path.is_file():
            return self._finish(base, run_dir, started, GenerationStatus.FAILED,
                                f"input image not found: {image}", None, None)
        if region is not None:
            try:
                image_path = self._crop_region(image_path, region, run_dir)
            except AdapterError as exc:
                return self._finish(base, run_dir, started, GenerationStatus.FAILED,
                                    str(exc), None, None)
            base["prompt"] = (f"blind-v1 on crop {region} (no scene context; "
                               f"cropped from {image})")
        staging = run_dir / "staging"
        staging.mkdir(parents=True, exist_ok=True)
        argv = [str(self.python), str(self.script),
                "--model", str(self.model_dir), "--image", str(image_path),
                "--out", str(staging / "observation.json")]
        try:
            outcome = run_isolated(argv=argv, run_dir=run_dir,
                                   timeout_s=timeout_s, cooldown_adapter=self.name)
        except ExecutionError as exc:
            return self._finish(base, run_dir, started, GenerationStatus.REFUSED,
                                str(exc), None, None)
        if outcome.timed_out or outcome.exit_code != 0:
            return self._finish(
                base, run_dir, started,
                GenerationStatus.TIMEOUT if outcome.timed_out else GenerationStatus.FAILED,
                f"observer {'timed out' if outcome.timed_out else f'exited {outcome.exit_code}'}",
                None, outcome)
        try:
            published = publish_outputs(staging, run_dir / "outputs", ["observation.json"])
        except ExecutionError as exc:
            return self._finish(base, run_dir, started,
                                GenerationStatus.FAILED,
                                f"output validation failed: {exc}", None, outcome)
        try:
            payload = json.loads(Path(published[0]).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return self._finish(base, run_dir, started,
                                GenerationStatus.FAILED,
                                f"unparseable observation: {exc}", None, outcome)
        observation = Observation(image=str(image_path), **{
            key: payload.get(key) for key in
            ("subjects", "character_count", "objects", "positions",
             "setting", "properties", "uncertainties", "raw")})
        digests = {Path(published[0]).name: sha256_file(Path(published[0]))}
        receipt = ExecutionReceipt(
            **base, started_at=started,
            ended_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            wall_s=outcome.wall_s,
            peak_gpu_mem_mb=outcome.peak_gpu_mem_mb,
            peak_total_gpu_mem_mb=outcome.peak_total_gpu_mb,
            baseline_total_gpu_mem_mb=outcome.baseline_total_gpu_mb,
            measurement_notes=outcome.gpu_note,
            authorized_by=f"{GATE_ENV_VAR}=1 + allow_inference=True",
            exit_status="succeeded", exit_code=outcome.exit_code,
            output_paths=[str(published[0])], output_digests=digests,
            input_digests={**{Path(image).name: sha256_file(Path(image))},
                           **({image_path.name: sha256_file(image_path)}
                              if str(image_path) != image else {})},
            cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
        self.receipts.save(receipt)
        return ObservationResult(request_id=request_id,
                                 status=GenerationStatus.SUCCEEDED,
                                 observation=observation)

    def _finish(self, base: dict, run_dir: Path, started: str,
                status: GenerationStatus, error: str,
                observation: Observation | None, outcome) -> ObservationResult:
        ended = datetime.now(timezone.utc).isoformat(timespec="seconds")
        receipt = ExecutionReceipt(
            **base, started_at=started, ended_at=ended,
            wall_s=outcome.wall_s if outcome else None,
            peak_gpu_mem_mb=outcome.peak_gpu_mem_mb if outcome else None,
            peak_total_gpu_mem_mb=outcome.peak_total_gpu_mb if outcome else None,
            baseline_total_gpu_mem_mb=outcome.baseline_total_gpu_mb if outcome else None,
            measurement_notes=outcome.gpu_note if outcome else "",
            authorized_by=f"{GATE_ENV_VAR}=1 + allow_inference=True",
            exit_status=("refused" if status == GenerationStatus.REFUSED
                         else "timeout" if status == GenerationStatus.TIMEOUT else "failed"),
            exit_code=outcome.exit_code if outcome else None, error=error,
            cleanup_verified=outcome.cleanup_verified if outcome else False,
            cleanup_note=outcome.cleanup_note if outcome else "")
        self.receipts.save(receipt)
        return ObservationResult(request_id=base["request_id"], status=status, error=error)

    @staticmethod
    def _crop_region(image_path: Path, region: tuple[float, float, float, float],
                     run_dir: Path) -> Path:
        from PIL import Image

        x0, y0, x1, y1 = region
        if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
            raise AdapterError(f"region must be fractional x0,y0,x1,y1 in [0,1]: {region}")
        try:
            image = Image.open(image_path).convert("RGB")
        except (OSError, ValueError) as exc:
            raise AdapterError(f"cannot decode {image_path}: {exc}") from exc
        width, height = image.size
        box = (int(x0 * width), int(y0 * height), int(x1 * width), int(y1 * height))
        if box[2] - box[0] < 8 or box[3] - box[1] < 8:
            raise AdapterError(f"region too small: {region}")
        cropped = run_dir / "region.png"
        image.crop(box).save(cropped)
        return cropped

    @staticmethod
    def _is_abstained(observation: Observation) -> bool:
        """The observation declined to describe the scene on a dimension."""
        if observation.uncertainties:
            return True
        return (not observation.subjects and not observation.objects
                and not observation.setting and not observation.properties
                and observation.character_count is None)

    @staticmethod
    def _match(haystacks: list[str], needle: str) -> bool:
        return any(needle in hay for hay in haystacks)

    _SCENE_TERMS = frozenset(
        {"outdoor", "indoor", "scene", "background", "setting",
         "laboratory", "interior", "exterior"})

    @staticmethod
    def _scene_absence_confirmed(item: str, observation: Observation) -> bool:
        """Confirmed absence for a prohibited item: it concerns the scene and
        the observation actually describes the setting, so we know the scene
        is something else."""
        terms = set(_norm(item).split())
        if not (terms & QwenVLAdapter._SCENE_TERMS):
            return False
        return bool(observation.setting)

    @staticmethod
    def _verdict(requirement: str, kind: str, verdict: str, detail: str,
                 *, predicate: str = "", operator: str = "",
                 expected=None, observed=None,
                 certainty: str = "confirmed") -> RequirementVerdict:
        return RequirementVerdict(
            requirement=requirement, kind=kind, verdict=verdict, detail=detail,
            predicate=predicate, operator=operator, expected=expected,
            observed=observed, evidence_source="vision_observation",
            certainty=certainty)

    @staticmethod
    def align(observation: Observation, *, required: list[str],
              prohibited: list[str], expected_count: int | None = None,
              observation_id: str = "") -> AlignmentResult:
        """Deterministic comparison of a blind observation against a spec.

        Each requirement/prohibited item is evaluated as a typed visual
        predicate against the observation vocabulary. The evaluator
        distinguishes confirmed presence (PASS), confirmed absence /
        contradiction (FAIL), and insufficient evidence (UNCERTAIN).

        Key rules:
        - A required item not found -> FAIL only when the observation
          actually looked and came up empty; if the observation abstained,
          the result is UNCERTAIN, never FAIL.
        - A prohibited item not found -> PASS only when the observation
          positively covers that dimension; if the observation abstained,
          the result is UNCERTAIN, never PASS by generosity.
        - UNCERTAIN requirements are excluded from the pass-rate denominator
          and reported separately as unknowns.

        A candidate is recommendable only when every requirement is decided
        (full coverage) and there are no contradictions — a high score on a
        small evaluated subset is not enough.
        """
        haystacks = [_norm(" ".join(observation.subjects)),
                     _norm(" ".join(observation.objects)),
                     _norm(observation.setting or ""),
                     _norm(" ".join(f"{k} {v}" for k, v in observation.properties.items())),
                     _norm(" ".join(f"{k} {v}" for k, v in observation.positions.items()))]
        abstained = QwenVLAdapter._is_abstained(observation)
        verdicts: list[RequirementVerdict] = []

        for item in required:
            needle = _norm(item)
            if QwenVLAdapter._match(haystacks, needle):
                verdicts.append(QwenVLAdapter._verdict(
                    item, "required", "PASS", "phrase present in observation",
                    predicate="subject_present", operator="contains",
                    expected=item, observed=item, certainty="confirmed"))
            elif abstained:
                verdicts.append(QwenVLAdapter._verdict(
                    item, "required", "UNCERTAIN",
                    "observation abstained on this dimension",
                    predicate="subject_present", operator="contains",
                    expected=item, observed=None, certainty="uncertain"))
            else:
                verdicts.append(QwenVLAdapter._verdict(
                    item, "required", "FAIL", "not observed",
                    predicate="subject_present", operator="contains",
                    expected=item, observed=None, certainty="contradicted"))

        for item in prohibited:
            needle = _norm(item)
            if QwenVLAdapter._match(haystacks, needle):
                verdicts.append(QwenVLAdapter._verdict(
                    item, "prohibited", "FAIL", "prohibited element observed",
                    predicate="element_absent", operator="absent",
                    expected=item, observed=item, certainty="contradicted"))
            elif abstained:
                verdicts.append(QwenVLAdapter._verdict(
                    item, "prohibited", "UNCERTAIN",
                    "insufficient evidence to confirm absence",
                    predicate="element_absent", operator="absent",
                    expected=item, observed=None, certainty="uncertain"))
            elif QwenVLAdapter._scene_absence_confirmed(item, observation):
                verdicts.append(QwenVLAdapter._verdict(
                    item, "prohibited", "PASS", "prohibited element not observed",
                    predicate="element_absent", operator="absent",
                    expected=item, observed="absent", certainty="confirmed"))
            else:
                verdicts.append(QwenVLAdapter._verdict(
                    item, "prohibited", "UNCERTAIN",
                    "absence not confirmed for this dimension",
                    predicate="element_absent", operator="absent",
                    expected=item, observed=None, certainty="uncertain"))

        if expected_count is not None:
            if observation.character_count is None:
                verdicts.append(QwenVLAdapter._verdict(
                    f"count=={expected_count}", "count", "UNCERTAIN",
                    "model abstained on count",
                    predicate="character_count", operator="count_equals",
                    expected=expected_count, observed=None, certainty="uncertain"))
            elif observation.character_count == expected_count:
                verdicts.append(QwenVLAdapter._verdict(
                    f"count=={expected_count}", "count", "PASS", "count matches",
                    predicate="character_count", operator="count_equals",
                    expected=expected_count,
                    observed=observation.character_count, certainty="confirmed"))
            else:
                verdicts.append(QwenVLAdapter._verdict(
                    f"count=={expected_count}", "count", "FAIL",
                    f"observed {observation.character_count}",
                    predicate="character_count", operator="count_equals",
                    expected=expected_count,
                    observed=observation.character_count, certainty="contradicted"))

        decided = [v for v in verdicts if v.verdict in ("PASS", "FAIL")]
        passes = [v for v in decided if v.verdict == "PASS"]
        total = len(verdicts)
        pass_rate = (len(passes) / len(decided) if decided else None)
        coverage = (len(decided) / total if total else 0.0)
        satisfaction = (len(passes) / total if total else 0.0)
        contradictions = sum(1 for v in verdicts if v.verdict == "FAIL")
        unknowns = sum(1 for v in verdicts if v.verdict == "UNCERTAIN")
        recommendable = (coverage == 1.0 and contradictions == 0 and total > 0)

        return AlignmentResult(observation_id=observation_id, verdicts=verdicts,
                               pass_rate=pass_rate, coverage=coverage,
                               satisfaction=satisfaction,
                               contradictions=contradictions, unknowns=unknowns,
                               recommendable=recommendable)
