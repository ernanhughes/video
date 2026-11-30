"""Provider-independent generation interface (ANIME-06, budget-gated).

Real inference is DISABLED by default (see 00-amendment.md): only replay of
recorded results and explicitly labeled simulation may run without separate
authorization. ANIME-05 CLI scripts (gen_wan/gen_anim/gen_vace) remain the
documented reference implementations; no runtime adapter shells out to them.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel, Field


ALLOW_GENERATIVE_INFERENCE = os.environ.get("VIDEO_ALLOW_GENERATIVE") == "1"


class GenerationKind(StrEnum):
    IMAGE = "image"
    VIDEO = "video"


class GenerationStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"
    REFUSED = "refused"


class ProviderError(RuntimeError):
    pass


class ProviderRefused(ProviderError):
    """Raised when real inference is requested but not authorized."""


class ProviderTimeout(ProviderError):
    pass


class ResourceBudget(BaseModel):
    max_wall_s: float = Field(default=600.0, gt=0)
    max_cost_usd: float = Field(default=0.0, ge=0)


class GenerationRequest(BaseModel):
    id: str = Field(min_length=1)
    kind: GenerationKind
    prompt: str = Field(min_length=1)
    reference_images: list[str] = Field(default_factory=list)
    source_media: str | None = None
    conditioning: dict[str, Any] = Field(default_factory=dict)
    duration_s: float | None = Field(default=None, gt=0)
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    frames: int | None = Field(default=None, gt=0)
    seed: int | None = None
    budget: ResourceBudget = Field(default_factory=ResourceBudget)
    provider: str | None = None  # None = router decides

    @property
    def fingerprint(self) -> str:
        body = self.model_dump_json(exclude={"id", "budget", "provider"})
        return hashlib.sha256(body.encode()).hexdigest()[:16]


class Cost(BaseModel):
    wall_s: float = 0.0
    dollars: float = 0.0


class Provenance(BaseModel):
    provider: str
    model: str | None = None
    seed: int | None = None
    params: dict[str, Any] = Field(default_factory=dict)
    recorded: bool = False  # True: replayed fixture, not fresh inference
    simulated: bool = False  # True: synthetic stand-in, NEVER real media


class GenerationResult(BaseModel):
    request_id: str
    status: GenerationStatus
    outputs: list[str] = Field(default_factory=list)
    provenance: Provenance
    cost: Cost = Field(default_factory=Cost)
    error: str | None = None


class Provider(Protocol):
    name: str

    def capabilities(self) -> dict[str, Any]:
        ...

    def submit(self, request: GenerationRequest,
               *, allow_inference: bool = False) -> GenerationResult:
        """Execute or refuse. Real inference requires allow_inference=True."""
        ...


def _refuse(request: GenerationRequest, provider: str, reason: str) -> GenerationResult:
    return GenerationResult(
        request_id=request.id, status=GenerationStatus.REFUSED, outputs=[],
        provenance=Provenance(provider=provider),
        error=reason)


class ReplayProvider:
    """Serves recorded results from a fixture directory. Deterministic.

    Fixture layout: <root>/<request_id>.json (a GenerationResult) plus
    referenced media files. Provenance is marked recorded=True on load.
    """

    name = "replay"

    def __init__(self, root: Path):
        self.root = root

    def capabilities(self) -> dict[str, Any]:
        return {"kinds": ["image", "video"], "replay": True,
                "needs_gpu": False, "max_cost_usd": 0.0}

    def submit(self, request: GenerationRequest,
               *, allow_inference: bool = False) -> GenerationResult:
        path = self.root / f"{request.id}.json"
        if not path.exists():
            return GenerationResult(
                request_id=request.id, status=GenerationStatus.FAILED,
                outputs=[], provenance=Provenance(provider=self.name),
                error=f"no recorded fixture for {request.id!r}")
        try:
            result = GenerationResult.model_validate_json(
                path.read_text(encoding="utf-8"))
        except Exception as exc:
            return GenerationResult(
                request_id=request.id, status=GenerationStatus.FAILED,
                outputs=[], provenance=Provenance(provider=self.name),
                error=f"invalid fixture: {exc}")
        result.provenance.recorded = True
        result.provenance.simulated = False
        return result


class SimulatedProvider:
    """Labeled synthetic stand-in. Outputs are fixtures, never inference."""

    name = "simulated"

    def __init__(self, fixture_media: list[str] | None = None):
        self.fixture_media = list(fixture_media or [])

    def capabilities(self) -> dict[str, Any]:
        return {"kinds": ["image", "video"], "simulated": True,
                "needs_gpu": False, "max_cost_usd": 0.0}

    def submit(self, request: GenerationRequest,
               *, allow_inference: bool = False) -> GenerationResult:
        return GenerationResult(
            request_id=request.id, status=GenerationStatus.SUCCEEDED,
            outputs=list(self.fixture_media),
            provenance=Provenance(provider=self.name, seed=request.seed,
                                  params={"prompt": request.prompt[:120]},
                                  simulated=True))


class GuardedProvider:
    """Wraps a real provider: refuses unless inference is authorized and
    enforces a wall-clock timeout. Real providers live outside this module;
    this is the gate they must pass through."""

    def __init__(self, inner: Provider):
        self.inner = inner
        self.name = inner.name

    def capabilities(self) -> dict[str, Any]:
        caps = dict(self.inner.capabilities())
        caps["gated"] = True
        return caps

    def submit(self, request: GenerationRequest,
               *, allow_inference: bool = False) -> GenerationResult:
        allowed = allow_inference and ALLOW_GENERATIVE_INFERENCE
        if not allowed:
            return _refuse(
                request, self.name,
                "generative inference disabled by default; set "
                "VIDEO_ALLOW_GENERATIVE=1 with separate authorization")
        start = time.time()
        timeout = request.budget.max_wall_s
        try:
            result = self.inner.submit(request, allow_inference=True)
        except ProviderTimeout as exc:
            return GenerationResult(
                request_id=request.id, status=GenerationStatus.TIMEOUT,
                outputs=[], provenance=Provenance(provider=self.name),
                cost=Cost(wall_s=time.time() - start), error=str(exc))
        elapsed = time.time() - start
        if elapsed > timeout:
            result.status = GenerationStatus.TIMEOUT
            result.error = (result.error or "") + f" exceeded {timeout}s"
        result.cost.wall_s = elapsed
        return result
