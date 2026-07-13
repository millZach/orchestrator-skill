# Phase 0 Capability Proof Implementation Plan

> **Archived on 2026-07-12.** This plan and its implementation are preserved for possible future use but are not prerequisites for the first-pass skill. Active work follows `docs/superpowers/specs/2026-07-12-orchestrating-engineering-work-v1-design.md`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and run a standard-library capability probe that proves which Codex surfaces can support verified High governance, named agents, Ultra identity, nested delegation, skill activation, and complete usage telemetry without trusting model self-report.

**Architecture:** Separate evidence acquisition from deterministic evaluation. Static collectors and opt-in behavioral runners retain raw artifacts locally, a versioned normalizer extracts only runtime-authored fields, and a tri-state evaluator emits pass/fail/unknown feature flags plus route gates. Phase 0 creates disposable canary fixtures only; it does not create the production router or agent roster.

**Tech Stack:** Python 3.11+ standard library (`argparse`, `dataclasses`, `enum`, `hashlib`, `json`, `pathlib`, `subprocess`, `unittest`), Codex CLI 0.144.0 commands, JSON/JSONL evidence, Markdown reports.

**Plan Scope:** This is the first executable plan in the approved four-phase sequence. It intentionally stops after Phase 0 because Phase 1's validated/advisory profile, Phase 2's Ultra topology, and Phase 3's benchmark contracts must be derived from the capability flags actually observed here. After this plan publishes the matrix, write a separate Phase 1 plan using only `pass` capabilities; do not pre-authorize later phases from expected results.

## Global Constraints

- The approved design is `docs/superpowers/specs/2026-07-12-adaptive-engineering-orchestrator-design.md`.
- The documented custom-agent schema is the official Codex Subagents guide (`https://learn.chatgpt.com/docs/agent-configuration/subagents`): project agents live under `.codex/agents/`, require `name`, `description`, and `developer_instructions`, and may set model, effort, and sandbox. `skills.config.path` points to the canary's `SKILL.md` file.
- Capability evidence must come from non-model runtime output; assistant prose and self-reported identity are never admissible.
- Every capability is independently `pass`, `fail`, or `unknown`; missing, malformed, timed-out, or incomplete evidence is `unknown`.
- `not_run` is reserved for later routing-quality and efficiency validation dimensions; capability `ProbeResult` records may not use it.
- A global default is not proof of the active parent model or reasoning effort.
- Explicit skill invocation and automatic discovery are separate capabilities; automatic discovery is probabilistic.
- The Ultra path stays disabled unless named-agent identity, Ultra child identity, and depth-two delegation all pass.
- Raw runtime artifacts may contain prompts or tool output. Store them only under ignored `artifacts/`; commit only whitelisted projections, hashes, matrices, and reports.
- Artifact ids admitted to a multi-surface result are globally namespaced as `{surface}:{probe-id}` or `{surface}:{scenario}:{sequence}` so evidence from independent surfaces cannot collide in a combined matrix.
- Static probes and unit tests must not invoke a model. Behavioral probes must require `--confirm-usage`, run read-only, and preserve rollouts needed for runtime evidence.
- Do not use screenshots, model statements, or prose notes to produce a passing capability.
- Phase 0 must not install the production skill, enable nested Ultra globally, add parallel writers, or claim efficiency validation.
- The implementation must have no third-party Python dependencies.
- Test only decision-bearing behavior: evidence integrity, tri-state semantics, route gates, runtime normalization, privacy projection, CLI safety, and contract completeness. Do not add tests for enum spelling, trivial dataclass accessors, Python/JSON behavior, or exact formatting already covered by one deterministic renderer test.
- Behavioral probes are manual Phase 0 evidence runs, not part of the default unit-test suite. The deterministic suite must never spend model tokens.

---

## File Structure

```text
.gitignore
.gitattributes
pyproject.toml
.codex/
  agents/phase0-mission-canary.toml
  agents/phase0-leaf-canary.toml
capability_probe/
  __init__.py
  __main__.py
  cli.py
  model.py
  collect.py
  runtime.py
  evaluate.py
  render.py
capabilities/
  contracts/v1/probes.json
  fixtures/v1/discovery.json
  fixtures/v1/prompts/explicit-skill.txt
  fixtures/v1/prompts/discovery-positive.txt
  fixtures/v1/prompts/discovery-negative.txt
  fixtures/v1/prompts/nested-agent.txt
  fixtures/v1/canary-skill/SKILL.md
  published/v1/capability-matrix.json
  published/v1/capability-matrix.md
docs/capabilities/launch/
  codex-cli.md
  desktop.md
  ide-extension.md
tests/
  __init__.py
  test_model.py
  test_collect.py
  test_runtime.py
  test_evaluate.py
  test_render.py
  test_cli.py
  test_contracts.py
  fixtures/runtime-complete.jsonl
  fixtures/runtime-missing-usage.jsonl
  fixtures/runtime-malformed.jsonl
  fixtures/catalog.json
  fixtures/features.txt
```

Responsibilities:

- `model.py`: Strict enums, dataclasses, path/hash validation, and JSON conversion.
- `collect.py`: Safe `shell=False` command execution, timeout handling, hashing, artifact manifests, and new-rollout discovery.
- `runtime.py`: Versioned normalization of runtime-authored session, parentage, agent-role, model, effort, depth, activation, and token fields.
- `evaluate.py`: Contract assertions, tri-state semantics, discovery confusion counts, telemetry reconciliation, and route-gate derivation.
- `render.py`: Deterministic published JSON and Markdown with no raw prompt or tool content.
- `cli.py`: `collect-static`, `inspect-runtime`, `run-behavioral`, `ingest-runtime`, `evaluate`, and `render` subcommands.
- `capabilities/contracts/v1/probes.json`: Pre-registered assertions and admissible evidence families.
- `.codex/agents`: Documented project-scoped discovery location for two narrowly named Phase 0 canary agents; Phase 1 removes or replaces them after the matrix is published.
- `capabilities/fixtures/v1`: Disposable skill, prompts, and discovery labels used only for capability probing.
- `capabilities/published/v1`: Versioned, safe-to-commit results.
- `artifacts/capability-probe`: Ignored raw stdout, stderr, doctor output, catalogs, prompt inputs, exec JSONL, and copied rollouts.

---

### Task 1: Strict Evidence Model and Project Skeleton

**Files:**
- Create: `.gitignore`
- Create: `.gitattributes`
- Create: `pyproject.toml`
- Create: `capability_probe/__init__.py`
- Create: `capability_probe/model.py`
- Create: `tests/__init__.py`
- Create: `tests/test_model.py`

**Interfaces:**
- Produces: `ProbeState`, `Capability`, `Artifact`, `ProbeResult`, `SurfaceIdentity`, `CapabilityRow`, `sha256_file(path)`, and strict `to_dict()` methods.
- Consumes: Nothing.

- [ ] **Step 1: Write failing model-validation tests**

```python
# tests/test_model.py
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from capability_probe.model import (
    Artifact,
    Capability,
    CapabilityRow,
    ProbeResult,
    ProbeState,
    SurfaceIdentity,
    sha256_file,
)


class ModelTests(unittest.TestCase):
    def test_artifact_rejects_unsafe_relative_path(self) -> None:
        with self.assertRaisesRegex(ValueError, "relative_path"):
            Artifact(
                artifact_id="version",
                probe_id="client-version",
                media_type="text/plain",
                relative_path="../auth.json",
                sha256="0" * 64,
                captured_at="2026-07-12T12:00:00Z",
                source_kind="command",
                producer="codex",
                producer_version="0.144.0",
                argv=("codex", "--version"),
                exit_code=0,
                timed_out=False,
                coverage=frozenset({"client_version"}),
            )

    def test_unknown_requires_reason_and_never_enables_gate(self) -> None:
        result = ProbeResult(
            probe_id="high-governor",
            capability=Capability.HIGH_GOVERNOR,
            state=ProbeState.UNKNOWN,
            assertion_id="runtime-root-v1",
            artifact_ids=(),
            observed={},
            reason_code="evidence_missing",
            detail="No runtime-owned identity metadata was captured.",
        )
        row = CapabilityRow.from_results(
            surface=SurfaceIdentity("codex-cli", "0.144.0", "windows-x86_64", "unknown"),
            results=(result,),
        )
        self.assertFalse(row.route_gates["validated_governor_enabled"])
        self.assertEqual("unknown", row.capabilities[Capability.HIGH_GOVERNOR].value)

    def test_sha256_file_returns_lowercase_digest(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "evidence.txt"
            path.write_text("runtime evidence\n", encoding="utf-8")
            self.assertRegex(sha256_file(path), r"^[0-9a-f]{64}$")

    def test_conflicting_probe_results_cannot_be_overwritten_by_pass(self) -> None:
        def result(state: ProbeState) -> ProbeResult:
            return ProbeResult(
                probe_id=f"high-{state.value}",
                capability=Capability.HIGH_GOVERNOR,
                state=state,
                assertion_id="runtime-root-v1",
                artifact_ids=(),
                observed={},
                reason_code=state.value,
                detail=state.value,
            )

        row = CapabilityRow.from_results(
            SurfaceIdentity("codex-cli", "0.144.0", "windows-x86_64", "unknown"),
            (result(ProbeState.FAIL), result(ProbeState.PASS)),
        )
        self.assertEqual(ProbeState.FAIL, row.capabilities[Capability.HIGH_GOVERNOR])

    def test_capability_row_round_trips_and_recomputes_gates(self) -> None:
        row = CapabilityRow.from_results(
            SurfaceIdentity("codex-cli", "0.144.0", "windows-x86_64", "unknown"),
            (),
        )
        self.assertEqual(row, CapabilityRow.from_dict(row.to_dict()))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_model -v`

Expected: `ERROR` with `ModuleNotFoundError: No module named 'capability_probe'`.

- [ ] **Step 3: Create the package metadata, ignore rules, and minimal model implementation**

```toml
# pyproject.toml
[project]
name = "orchestrator-capability-probe"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []

[tool.unittest]
start-directory = "tests"
```

```gitignore
# .gitignore
__pycache__/
*.py[cod]
artifacts/
.coverage
```

```gitattributes
# .gitattributes
capabilities/fixtures/v1/canary-skill/SKILL.md text eol=lf
capabilities/contracts/v1/probes.json text eol=lf
tests/fixtures/*.jsonl text eol=lf
```

The canary contract hashes the exact UTF-8/LF bytes shown in Task 6. The explicit `eol=lf` rule prevents platform checkout conversion from changing the pre-registered definition hash.

```python
# capability_probe/__init__.py
"""Evidence-driven Codex capability probing."""

from .model import Capability, ProbeState

__all__ = ["Capability", "ProbeState"]
```

```python
# capability_probe/model.py
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
from pathlib import Path, PurePosixPath
import re
from typing import Any, Mapping


class ProbeState(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"
    NOT_RUN = "not_run"


class Capability(str, Enum):
    EXPLICIT_SKILL = "explicit_skill_validated"
    AUTOMATIC_DISCOVERY = "automatic_discovery_measured"
    HIGH_GOVERNOR = "high_governor_validated"
    NAMED_AGENT = "named_agent_validated"
    ULTRA_CHILD = "ultra_child_validated"
    NESTED_DELEGATION = "nested_delegation_validated"
    TELEMETRY = "telemetry_validated"


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _validate_relative_path(value: str) -> None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError("relative_path must stay within the evidence root")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    probe_id: str
    media_type: str
    relative_path: str
    sha256: str
    captured_at: str
    source_kind: str
    producer: str
    producer_version: str | None
    argv: tuple[str, ...] | None
    exit_code: int | None
    timed_out: bool
    coverage: frozenset[str]

    def __post_init__(self) -> None:
        _validate_relative_path(self.relative_path)
        if not _SHA256.fullmatch(self.sha256):
            raise ValueError("sha256 must be a lowercase 64-character digest")
        if self.source_kind not in {"command", "recorded_runtime_export"}:
            raise ValueError("source_kind is not admissible")

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["argv"] = list(self.argv) if self.argv else None
        value["coverage"] = sorted(self.coverage)
        return value

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "Artifact":
        return cls(
            artifact_id=str(value["artifact_id"]),
            probe_id=str(value["probe_id"]),
            media_type=str(value["media_type"]),
            relative_path=str(value["relative_path"]),
            sha256=str(value["sha256"]),
            captured_at=str(value["captured_at"]),
            source_kind=str(value["source_kind"]),
            producer=str(value["producer"]),
            producer_version=(
                str(value["producer_version"])
                if value.get("producer_version") is not None
                else None
            ),
            argv=tuple(value["argv"]) if value.get("argv") else None,
            exit_code=value.get("exit_code"),
            timed_out=bool(value.get("timed_out", False)),
            coverage=frozenset(str(item) for item in value.get("coverage", [])),
        )


@dataclass(frozen=True)
class ProbeResult:
    probe_id: str
    capability: Capability | None
    state: ProbeState
    assertion_id: str
    artifact_ids: tuple[str, ...]
    observed: Mapping[str, object]
    reason_code: str
    detail: str

    def __post_init__(self) -> None:
        if self.capability is not None and self.state is ProbeState.NOT_RUN:
            raise ValueError("capability results cannot be not_run")
        if self.state is ProbeState.UNKNOWN and (not self.reason_code or not self.detail):
            raise ValueError("unknown results require reason_code and detail")
        if len(set(self.artifact_ids)) != len(self.artifact_ids):
            raise ValueError("artifact_ids must be unique")

    def to_dict(self) -> dict[str, Any]:
        return {
            "probe_id": self.probe_id,
            "capability": self.capability.value if self.capability else None,
            "state": self.state.value,
            "assertion_id": self.assertion_id,
            "artifact_ids": list(self.artifact_ids),
            "observed": dict(self.observed),
            "reason_code": self.reason_code,
            "detail": self.detail,
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ProbeResult":
        capability = value.get("capability")
        return cls(
            probe_id=str(value["probe_id"]),
            capability=Capability(capability) if capability else None,
            state=ProbeState(value["state"]),
            assertion_id=str(value["assertion_id"]),
            artifact_ids=tuple(str(item) for item in value.get("artifact_ids", [])),
            observed=dict(value.get("observed", {})),
            reason_code=str(value["reason_code"]),
            detail=str(value["detail"]),
        )


@dataclass(frozen=True)
class SurfaceIdentity:
    surface: str
    version: str
    platform: str
    entitlement: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "SurfaceIdentity":
        return cls(
            surface=str(value["surface"]),
            version=str(value["version"]),
            platform=str(value["platform"]),
            entitlement=str(value["entitlement"]),
        )


@dataclass(frozen=True)
class CapabilityRow:
    surface: SurfaceIdentity
    capabilities: Mapping[Capability, ProbeState]
    route_gates: Mapping[str, bool]
    availability: Mapping[str, object]

    @classmethod
    def from_results(
        cls,
        surface: SurfaceIdentity,
        results: tuple[ProbeResult, ...],
        availability: Mapping[str, object] | None = None,
    ) -> "CapabilityRow":
        states = {capability: ProbeState.UNKNOWN for capability in Capability}
        grouped = {
            capability: [result.state for result in results if result.capability is capability]
            for capability in Capability
        }
        for capability, observed in grouped.items():
            if not observed:
                continue
            if any(state is ProbeState.FAIL for state in observed):
                states[capability] = ProbeState.FAIL
            elif any(state in {ProbeState.UNKNOWN, ProbeState.NOT_RUN} for state in observed):
                states[capability] = ProbeState.UNKNOWN
            elif all(state is ProbeState.PASS for state in observed):
                states[capability] = ProbeState.PASS
        explicit = states[Capability.EXPLICIT_SKILL] is ProbeState.PASS
        governor = states[Capability.HIGH_GOVERNOR] is ProbeState.PASS
        ultra = all(
            states[item] is ProbeState.PASS
            for item in (
                Capability.NAMED_AGENT,
                Capability.ULTRA_CHILD,
                Capability.NESTED_DELEGATION,
            )
        )
        gates = {
            "validated_governor_enabled": explicit and governor,
            "ultra_mission_enabled": explicit and governor and ultra,
            "usage_stop_rules_enabled": states[Capability.TELEMETRY] is ProbeState.PASS,
        }
        return cls(
            surface=surface,
            capabilities=states,
            route_gates=gates,
            availability=dict(availability or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "surface": self.surface.to_dict(),
            "capabilities": {
                capability.value: self.capabilities[capability].value
                for capability in Capability
            },
            "route_gates": dict(sorted(self.route_gates.items())),
            "availability": dict(self.availability),
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "CapabilityRow":
        surface = SurfaceIdentity.from_dict(value["surface"])
        capabilities = {
            Capability(key): ProbeState(state)
            for key, state in value["capabilities"].items()
        }
        if set(capabilities) != set(Capability):
            raise ValueError("capability row is incomplete")
        expected = cls.from_results(
            surface,
            tuple(
                ProbeResult(
                    probe_id=capability.value,
                    capability=capability,
                    state=state,
                    assertion_id="row-import-v1",
                    artifact_ids=(),
                    observed={},
                    reason_code="row_import",
                    detail="row import",
                )
                for capability, state in capabilities.items()
            ),
            availability=dict(value.get("availability", {})),
        )
        if dict(value["route_gates"]) != dict(expected.route_gates):
            raise ValueError("route gates do not match capability states")
        return expected
```

- [ ] **Step 4: Run model tests**

Run: `python -m unittest tests.test_model -v`

Expected: 5 tests pass.

- [ ] **Step 5: Commit the evidence model**

```powershell
git add .gitignore .gitattributes pyproject.toml capability_probe/__init__.py capability_probe/model.py tests/__init__.py tests/test_model.py
git commit -m "feat: add capability evidence model"
```

---

### Task 2: Safe Static Evidence Collection

**Files:**
- Create: `capability_probe/collect.py`
- Create: `tests/test_collect.py`
- Create: `tests/fixtures/catalog.json`
- Create: `tests/fixtures/features.txt`

**Interfaces:**
- Consumes: `Artifact`, `sha256_file` from Task 1.
- Produces: `CommandSpec`, `collect_command(spec, evidence_root, runner)`, `discover_new_rollouts(before, codex_home)`, `snapshot_rollouts(codex_home)`, `write_artifact_manifest(evidence_root, artifacts)`, and integrity-checking `load_artifact_manifest(evidence_root)`.

- [ ] **Step 1: Write failing command-capture tests**

```python
# tests/test_collect.py
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
import unittest

from capability_probe.collect import (
    CommandSpec,
    collect_command,
    load_artifact_manifest,
    write_artifact_manifest,
)


class CollectTests(unittest.TestCase):
    def test_collect_command_uses_argv_without_shell_and_hashes_stdout(self) -> None:
        calls = []

        def fake_runner(argv, **kwargs):
            calls.append((argv, kwargs))
            return CompletedProcess(argv, 0, stdout="codex-cli 0.144.0\n", stderr="")

        with TemporaryDirectory() as directory:
            artifact = collect_command(
                CommandSpec("client-version", ("codex", "--version"), 10, "text/plain"),
                Path(directory),
                runner=fake_runner,
            )
            self.assertEqual(("codex", "--version"), tuple(calls[0][0]))
            self.assertNotIn("shell", calls[0][1])
            self.assertFalse(artifact.timed_out)
            self.assertEqual(0, artifact.exit_code)

    def test_timeout_becomes_artifact_metadata_not_exception(self) -> None:
        def timeout_runner(argv, **kwargs):
            raise TimeoutExpired(argv, kwargs["timeout"], output="partial", stderr="slow")

        with TemporaryDirectory() as directory:
            artifact = collect_command(
                CommandSpec("doctor", ("codex", "doctor", "--json"), 1, "application/json"),
                Path(directory),
                runner=timeout_runner,
            )
            self.assertTrue(artifact.timed_out)
            self.assertIsNone(artifact.exit_code)

    def test_manifest_loader_rejects_tampered_artifact(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = collect_command(
                CommandSpec("version", ("codex", "--version"), 10, "text/plain"),
                root,
                runner=lambda argv, **kwargs: CompletedProcess(
                    argv, 0, stdout="codex-cli 0.144.0\n", stderr=""
                ),
            )
            write_artifact_manifest(root, (artifact,))
            (root / artifact.relative_path).write_text("tampered\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                load_artifact_manifest(root)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m unittest tests.test_collect -v`

Expected: `ERROR` because `capability_probe.collect` does not exist.

- [ ] **Step 3: Implement safe command collection**

```python
# capability_probe/collect.py
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from typing import Callable

from .model import Artifact, sha256_file


@dataclass(frozen=True)
class CommandSpec:
    probe_id: str
    argv: tuple[str, ...]
    timeout_s: int
    media_type: str
    stdin_text: str | None = None


def _timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _text(value: str | bytes | None) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""


def collect_command(
    spec: CommandSpec,
    evidence_root: Path,
    runner: Callable = subprocess.run,
) -> Artifact:
    probe_dir = evidence_root / spec.probe_id
    probe_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = probe_dir / "stdout"
    stderr_path = probe_dir / "stderr.txt"
    timed_out = False
    exit_code: int | None
    try:
        completed = runner(
            list(spec.argv),
            input=spec.stdin_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=spec.timeout_s,
            check=False,
        )
        stdout = _text(completed.stdout)
        stderr = _text(completed.stderr)
        exit_code = completed.returncode
    except subprocess.TimeoutExpired as error:
        stdout = _text(error.output)
        stderr = _text(error.stderr)
        timed_out = True
        exit_code = None
    except OSError as error:
        stdout = ""
        stderr = f"{type(error).__name__}: {error}"
        exit_code = None
    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")
    metadata = {
        "argv": list(spec.argv),
        "exit_code": exit_code,
        "timed_out": timed_out,
        "stderr_sha256": sha256_file(stderr_path),
    }
    (probe_dir / "command.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    suffix = (
        ".json"
        if spec.media_type == "application/json"
        else ".jsonl"
        if spec.media_type == "application/x-ndjson"
        else ".txt"
    )
    final_path = stdout_path.with_suffix(suffix)
    stdout_path.replace(final_path)
    return Artifact(
        artifact_id=spec.probe_id,
        probe_id=spec.probe_id,
        media_type=spec.media_type,
        relative_path=final_path.relative_to(evidence_root).as_posix(),
        sha256=sha256_file(final_path),
        captured_at=_timestamp(),
        source_kind="command",
        producer=spec.argv[0],
        producer_version=None,
        argv=spec.argv,
        exit_code=exit_code,
        timed_out=timed_out,
        coverage=frozenset(),
    )


def snapshot_rollouts(codex_home: Path) -> frozenset[Path]:
    sessions = codex_home / "sessions"
    if not sessions.exists():
        return frozenset()
    return frozenset(path.resolve() for path in sessions.rglob("*.jsonl"))


def discover_new_rollouts(before: frozenset[Path], codex_home: Path) -> tuple[Path, ...]:
    return tuple(sorted(snapshot_rollouts(codex_home) - before))


def write_artifact_manifest(evidence_root: Path, artifacts: tuple[Artifact, ...]) -> None:
    payload = {
        "schema_version": 1,
        "artifacts": [
            artifact.to_dict()
            for artifact in sorted(artifacts, key=lambda item: item.artifact_id)
        ],
    }
    destination = evidence_root / "manifest.json"
    temporary = evidence_root / "manifest.json.tmp"
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary.replace(destination)


def load_artifact_manifest(evidence_root: Path) -> tuple[Artifact, ...]:
    path = evidence_root / "manifest.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("unsupported manifest schema")
    artifacts = tuple(Artifact.from_dict(item) for item in payload.get("artifacts", []))
    for artifact in artifacts:
        artifact_path = (evidence_root / artifact.relative_path).resolve()
        if not artifact_path.is_relative_to(evidence_root.resolve()):
            raise ValueError("artifact path escapes evidence root")
        if not artifact_path.is_file() or sha256_file(artifact_path) != artifact.sha256:
            raise ValueError(f"artifact hash mismatch: {artifact.artifact_id}")
    return artifacts
```

- [ ] **Step 4: Add representative static fixtures**

Create `tests/fixtures/catalog.json` with:

```json
{
  "models": [
    {
      "slug": "gpt-5.6-sol",
      "supported_reasoning_levels": [
        {"effort": "low"},
        {"effort": "medium"},
        {"effort": "high"},
        {"effort": "ultra"}
      ]
    }
  ]
}
```

Create `tests/fixtures/features.txt` with:

```text
multi_agent                          stable             true
multi_agent_v2                       under development  false
```

- [ ] **Step 5: Run collection tests**

Run: `python -m unittest tests.test_collect -v`

Expected: 3 tests pass.

- [ ] **Step 6: Commit static collection**

```powershell
git add capability_probe/collect.py tests/test_collect.py tests/fixtures/catalog.json tests/fixtures/features.txt
git commit -m "feat: collect capability evidence safely"
```

---

### Task 3: Runtime JSONL Normalization

**Files:**
- Create: `capability_probe/runtime.py`
- Create: `tests/test_runtime.py`
- Create: `tests/fixtures/runtime-complete.jsonl`
- Create: `tests/fixtures/runtime-missing-usage.jsonl`
- Create: `tests/fixtures/runtime-malformed.jsonl`

**Interfaces:**
- Consumes: Runtime JSONL artifacts captured by Task 2.
- Produces: `RuntimeSession`, `RuntimeTrace`, `normalize_rollouts(paths)`, `runtime_tree_is_reachable(trace)`, and `public_runtime_projection(trace)`.

- [ ] **Step 1: Create runtime fixtures with root, named Ultra child, and depth-two leaf**

```jsonl
{"type":"session_meta","payload":{"id":"root","originator":"codex-tui","cli_version":"0.144.0","source":"cli"}}
{"type":"skill_activation","payload":{"session_id":"root","skill_name":"phase0-capability-canary","activation":"explicit","definition_sha256":"acd19fd9d4956ecb4d0ab72d24e9c4add7bb15325e187332ade80c1237afdc65"}}
{"type":"turn_context","payload":{"model":"gpt-5.6-sol","effort":"high","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":100,"cached_input_tokens":20,"output_tokens":30,"reasoning_output_tokens":10,"total_tokens":140}}}}
{"type":"event_msg","payload":{"type":"task_complete"}}
{"type":"event_msg","payload":{"type":"sub_agent_activity","agent_thread_id":"mission","kind":"started"}}
{"type":"session_meta","payload":{"id":"mission","parent_thread_id":"root","source":{"subagent":{"thread_spawn":{"parent_thread_id":"root","depth":1,"agent_role":"phase0_mission_canary","agent_nickname":"Mission"}}}}}
{"type":"turn_context","payload":{"model":"gpt-5.6-sol","effort":"ultra","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":50,"cached_input_tokens":0,"output_tokens":20,"reasoning_output_tokens":5,"total_tokens":75}}}}
{"type":"event_msg","payload":{"type":"task_complete"}}
{"type":"event_msg","payload":{"type":"sub_agent_activity","agent_thread_id":"leaf","kind":"started"}}
{"type":"session_meta","payload":{"id":"leaf","parent_thread_id":"mission","source":{"subagent":{"thread_spawn":{"parent_thread_id":"mission","depth":2,"agent_role":"phase0_leaf_canary","agent_nickname":"Leaf"}}}}}
{"type":"turn_context","payload":{"model":"gpt-5.6-terra","effort":"low","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":20,"cached_input_tokens":0,"output_tokens":10,"reasoning_output_tokens":0,"total_tokens":30}}}}
{"type":"event_msg","payload":{"type":"task_complete"}}
```

Create `runtime-missing-usage.jsonl` exactly as follows; the mission session deliberately has no `token_count` event:

```jsonl
{"type":"session_meta","payload":{"id":"root","originator":"codex-tui","cli_version":"0.144.0","source":"cli"}}
{"type":"skill_activation","payload":{"session_id":"root","skill_name":"phase0-capability-canary","activation":"explicit","definition_sha256":"acd19fd9d4956ecb4d0ab72d24e9c4add7bb15325e187332ade80c1237afdc65"}}
{"type":"turn_context","payload":{"model":"gpt-5.6-sol","effort":"high","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":100,"cached_input_tokens":20,"output_tokens":30,"reasoning_output_tokens":10,"total_tokens":140}}}}
{"type":"event_msg","payload":{"type":"task_complete"}}
{"type":"event_msg","payload":{"type":"sub_agent_activity","agent_thread_id":"mission","kind":"started"}}
{"type":"session_meta","payload":{"id":"mission","source":{"subagent":{"thread_spawn":{"parent_thread_id":"root","depth":1,"agent_role":"phase0_mission_canary","agent_nickname":"Mission"}}}}}
{"type":"turn_context","payload":{"model":"gpt-5.6-sol","effort":"ultra","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"task_complete"}}
{"type":"event_msg","payload":{"type":"sub_agent_activity","agent_thread_id":"leaf","kind":"started"}}
{"type":"session_meta","payload":{"id":"leaf","source":{"subagent":{"thread_spawn":{"parent_thread_id":"mission","depth":2,"agent_role":"phase0_leaf_canary","agent_nickname":"Leaf"}}}}}
{"type":"turn_context","payload":{"model":"gpt-5.6-terra","effort":"low","multi_agent_version":"v2"}}
{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":20,"cached_input_tokens":0,"output_tokens":10,"reasoning_output_tokens":0,"total_tokens":30}}}}
{"type":"event_msg","payload":{"type":"task_complete"}}
```

Create `runtime-malformed.jsonl` exactly as follows. The invalid content is test-only and must never be echoed into a public projection:

```text
{"type":"session_meta","payload":{"id":"root","source":"cli"}}
{malformed
```

- [ ] **Step 2: Write failing normalizer tests**

```python
# tests/test_runtime.py
from pathlib import Path
import unittest

from capability_probe.runtime import normalize_rollouts, public_runtime_projection


class RuntimeTests(unittest.TestCase):
    def test_normalizes_identity_parentage_depth_and_usage(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        root = trace.sessions["root"]
        mission = trace.sessions["mission"]
        self.assertEqual("cli", root.source_kind)
        self.assertEqual("root", mission.parent_session_id)
        self.assertEqual(1, mission.depth)
        self.assertEqual("phase0_mission_canary", mission.agent_role)
        self.assertEqual("gpt-5.6-sol", mission.model)
        self.assertEqual("ultra", mission.reasoning_effort)
        self.assertEqual(75, mission.usage["total_tokens"])
        self.assertEqual("completed", mission.terminal_status)
        self.assertTrue(mission.usage_finalized)
        self.assertEqual("phase0-capability-canary", trace.skill_activations[0]["skill_name"])

    def test_missing_child_usage_is_preserved_as_none(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-missing-usage.jsonl"),))
        self.assertIsNone(trace.sessions["mission"].usage)

    def test_public_projection_excludes_prompt_and_message_content(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        serialized = str(public_runtime_projection(trace))
        self.assertNotIn("content", serialized)
        self.assertNotIn("message", serialized)
        self.assertNotIn("session_id", serialized)
        self.assertNotIn("agent_nickname", serialized)
        self.assertNotIn("originator", serialized)

    def test_malformed_line_is_recorded_without_exposing_content(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-malformed.jsonl"),))
        projection = public_runtime_projection(trace)
        self.assertEqual(1, projection["normalization_error_count"])
        self.assertNotIn("malformed", str(projection))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run the tests to verify they fail**

Run: `python -m unittest tests.test_runtime -v`

Expected: `ERROR` because `capability_probe.runtime` does not exist.

- [ ] **Step 4: Implement a versioned, allowlisted runtime normalizer**

```python
# capability_probe/runtime.py
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class RuntimeSession:
    session_id: str
    parent_session_id: str | None
    depth: int
    agent_role: str | None
    agent_nickname: str | None
    model: str | None
    reasoning_effort: str | None
    multi_agent_version: str | None
    source_kind: str | None
    originator: str | None
    client_version: str | None
    usage: Mapping[str, int] | None
    terminal_status: str | None
    usage_finalized: bool
    last_runtime_event: str | None


@dataclass(frozen=True)
class RuntimeTrace:
    sessions: Mapping[str, RuntimeSession]
    skill_activations: tuple[Mapping[str, str], ...]
    declared_child_ids: frozenset[str]
    normalization_errors: tuple[str, ...]
    usage_errors: tuple[str, ...]


def _rows(paths: tuple[Path, ...]):
    for path in paths:
        for line_number, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
        ):
            if line.strip():
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict) or not isinstance(row.get("payload", {}), dict):
                        yield None, f"{path.name}:{line_number}:invalid_schema"
                    else:
                        yield row, None
                except json.JSONDecodeError:
                    yield None, f"{path.name}:{line_number}:invalid_json"


def _integer(value, errors: list[str], field: str) -> int:
    try:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError
        if value < 0:
            raise ValueError
        return value
    except (TypeError, ValueError):
        errors.append(f"{field}:invalid_integer")
        return 0


def normalize_rollouts(paths: tuple[Path, ...]) -> RuntimeTrace:
    sessions: dict[str, dict] = {}
    activations: list[dict[str, str]] = []
    declared_children: set[str] = set()
    errors: list[str] = []
    usage_errors: list[str] = []
    current_id: str | None = None
    for row, error in _rows(paths):
        if error:
            errors.append(error)
            continue
        row_type = row.get("type")
        payload = row.get("payload", {})
        if row_type == "session_meta":
            current_id = payload.get("id")
            if not isinstance(current_id, str) or not current_id:
                errors.append("session_meta:missing_id")
                current_id = None
                continue
            if current_id in sessions:
                errors.append("session_meta:duplicate_id")
                continue
            raw_source = payload.get("source")
            source = raw_source if isinstance(raw_source, dict) else {}
            subagent = source.get("subagent", {})
            subagent = subagent if isinstance(subagent, dict) else {}
            spawn = subagent.get("thread_spawn", {})
            spawn = spawn if isinstance(spawn, dict) else {}
            source_kind = (
                raw_source
                if isinstance(raw_source, str)
                else next(iter(source), None)
            )
            sessions.setdefault(current_id, {}).update(
                session_id=current_id,
                parent_session_id=(
                    payload.get("parent_thread_id")
                    or spawn.get("parent_thread_id")
                ),
                depth=_integer(spawn.get("depth", 0), errors, "session_meta.depth"),
                agent_role=spawn.get("agent_role"),
                agent_nickname=spawn.get("agent_nickname"),
                model=None,
                reasoning_effort=None,
                multi_agent_version=None,
                source_kind=source_kind,
                originator=(
                    str(payload["originator"])
                    if payload.get("originator") is not None
                    else None
                ),
                client_version=(
                    str(payload["cli_version"])
                    if payload.get("cli_version") is not None
                    else None
                ),
                usage=None,
                terminal_status=None,
                usage_finalized=False,
                last_runtime_event=None,
            )
        elif row_type in {"skill_activation", "skill_loaded"}:
            if all(payload.get(key) for key in ("session_id", "skill_name", "activation", "definition_sha256")):
                activations.append({
                    "session_id": str(payload["session_id"]),
                    "skill_name": str(payload["skill_name"]),
                    "activation": str(payload["activation"]),
                    "definition_sha256": str(payload["definition_sha256"]),
                })
        elif row_type == "turn_context" and current_id:
            sessions[current_id].update(
                model=payload.get("model"),
                reasoning_effort=payload.get("effort"),
                multi_agent_version=payload.get("multi_agent_version"),
            )
        elif row_type == "event_msg" and current_id and payload.get("type") == "task_started":
            sessions[current_id].update(
                terminal_status=None,
                usage_finalized=False,
                last_runtime_event="task_started",
            )
        elif (
            row_type == "event_msg"
            and current_id
            and payload.get("type") in {"task_complete", "turn_aborted", "error"}
        ):
            status = {
                "task_complete": "completed",
                "turn_aborted": "aborted",
                "error": "failed",
            }[payload["type"]]
            sessions[current_id].update(
                terminal_status=status,
                usage_finalized=(
                    sessions[current_id].get("last_runtime_event") == "token_count"
                    and sessions[current_id].get("usage") is not None
                ),
                last_runtime_event=payload["type"],
            )
        elif (
            row_type == "event_msg"
            and payload.get("type") == "sub_agent_activity"
            and payload.get("kind") == "started"
            and isinstance(payload.get("agent_thread_id"), str)
        ):
            declared_children.add(payload["agent_thread_id"])
            if current_id:
                sessions[current_id]["last_runtime_event"] = "sub_agent_activity"
        elif row_type == "event_msg" and current_id and payload.get("type") == "token_count":
            info = payload.get("info", {})
            info = info if isinstance(info, dict) else {}
            usage = info.get("total_token_usage")
            if isinstance(usage, dict):
                required_usage = {
                    "input_tokens", "cached_input_tokens", "output_tokens",
                    "reasoning_output_tokens", "total_tokens",
                }
                if not required_usage.issubset(usage):
                    usage_errors.append("token_count:missing_usage_field")
                    sessions[current_id]["usage"] = None
                    continue
                sessions[current_id]["usage"] = {
                    key: _integer(
                        usage.get(key, 0), usage_errors, f"usage.{key}"
                    )
                    for key in (
                        "input_tokens",
                        "cached_input_tokens",
                        "output_tokens",
                        "reasoning_output_tokens",
                        "total_tokens",
                    )
                }
                sessions[current_id]["last_runtime_event"] = "token_count"
        elif row_type == "event_msg" and current_id:
            sessions[current_id]["last_runtime_event"] = str(payload.get("type"))
    return RuntimeTrace(
        sessions={key: RuntimeSession(**value) for key, value in sessions.items()},
        skill_activations=tuple(activations),
        declared_child_ids=frozenset(declared_children),
        normalization_errors=tuple(errors),
        usage_errors=tuple(usage_errors),
    )


def runtime_tree_is_reachable(trace: RuntimeTrace) -> bool:
    sessions = trace.sessions
    roots = {key for key, item in sessions.items() if item.parent_session_id is None}
    if not sessions or not roots or not trace.declared_child_ids.issubset(sessions):
        return False
    for session_id in sessions:
        seen: set[str] = set()
        current = session_id
        while current not in roots:
            if current in seen or current not in sessions:
                return False
            seen.add(current)
            parent = sessions[current].parent_session_id
            if parent is None:
                return False
            current = parent
    return True


def public_runtime_projection(trace: RuntimeTrace) -> dict:
    ordered = sorted(trace.sessions.values(), key=lambda value: value.session_id)
    aliases = {
        item.session_id: f"s{index}"
        for index, item in enumerate(ordered, start=1)
    }
    return {
        "sessions": [
            {
                "session": aliases[item.session_id],
                "parent": aliases.get(item.parent_session_id),
                "depth": item.depth,
                "agent_role": (
                    item.agent_role
                    if item.agent_role in {
                        "phase0_mission_canary", "phase0_leaf_canary"
                    }
                    else "other"
                    if item.agent_role
                    else None
                ),
                "model": item.model,
                "reasoning_effort": item.reasoning_effort,
                "multi_agent_version": item.multi_agent_version,
                "source_kind": item.source_kind,
                "client_version": item.client_version,
                "usage": dict(item.usage) if item.usage else None,
                "terminal_status": item.terminal_status,
                "usage_finalized": item.usage_finalized,
            }
            for item in ordered
        ],
        "skill_activations": [
            {
                "session": aliases.get(item["session_id"]),
                "skill_name": item["skill_name"],
                "activation": item["activation"],
                "definition_sha256": item["definition_sha256"],
            }
            for item in trace.skill_activations
            if item.get("skill_name") == "phase0-capability-canary"
        ],
        "declared_child_count": len(trace.declared_child_ids),
        "normalization_error_count": len(trace.normalization_errors),
        "usage_error_count": len(trace.usage_errors),
    }
```

- [ ] **Step 5: Run runtime tests**

Run: `python -m unittest tests.test_runtime -v`

Expected: 4 tests pass.

- [ ] **Step 6: Commit runtime normalization**

```powershell
git add capability_probe/runtime.py tests/test_runtime.py tests/fixtures/runtime-complete.jsonl tests/fixtures/runtime-missing-usage.jsonl tests/fixtures/runtime-malformed.jsonl
git commit -m "feat: normalize Codex runtime evidence"
```

---

### Task 4: Tri-State Assertions and Route Gates

**Files:**
- Create: `capability_probe/evaluate.py`
- Create: `tests/test_evaluate.py`

**Interfaces:**
- Consumes: `RuntimeTrace` plus the expected canary definition hash; Task 6 verifies the evaluator's assertion-id map against the versioned probe contract, and Task 7 refuses mismatches at runtime.
- Produces: `evaluate_runtime(trace, coverage, expected_skill_sha256)`, `evaluate_catalog(catalog)`, `evaluate_features(text)`, `discovery_metrics(labels, activations)`, and `build_capability_row(surface, results)`.

- [ ] **Step 1: Write failing evaluator tests**

```python
# tests/test_evaluate.py
from dataclasses import replace
from pathlib import Path
import json
import unittest

from capability_probe.evaluate import (
    discovery_metrics,
    evaluate_catalog,
    evaluate_discovery,
    evaluate_features,
    evaluate_runtime,
)
from capability_probe.model import Capability, ProbeState
from capability_probe.runtime import normalize_rollouts

CANARY_SHA256 = "acd19fd9d4956ecb4d0ab72d24e9c4add7bb15325e187332ade80c1237afdc65"


class EvaluateTests(unittest.TestCase):
    def test_verified_runtime_passes_governor_named_ultra_and_nesting(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        results = {
            item.capability: item
            for item in evaluate_runtime(
                trace, frozenset({"completed", "failed", "aborted"}), CANARY_SHA256
            )
        }
        self.assertEqual(ProbeState.PASS, results[Capability.EXPLICIT_SKILL].state)
        self.assertEqual(ProbeState.PASS, results[Capability.HIGH_GOVERNOR].state)
        self.assertEqual(ProbeState.PASS, results[Capability.NAMED_AGENT].state)
        self.assertEqual(ProbeState.PASS, results[Capability.ULTRA_CHILD].state)
        self.assertEqual(ProbeState.PASS, results[Capability.NESTED_DELEGATION].state)
        self.assertEqual(ProbeState.PASS, results[Capability.TELEMETRY].state)

    def test_missing_usage_makes_telemetry_unknown_not_fail(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-missing-usage.jsonl"),))
        results = {
            item.capability: item
            for item in evaluate_runtime(
                trace, frozenset({"completed", "failed", "aborted"}), CANARY_SHA256
            )
        }
        self.assertEqual(ProbeState.UNKNOWN, results[Capability.TELEMETRY].state)

    def test_completed_only_coverage_keeps_telemetry_unknown(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        results = {
            item.capability: item
            for item in evaluate_runtime(
                trace, frozenset({"completed"}), CANARY_SHA256
            )
        }
        self.assertEqual(ProbeState.UNKNOWN, results[Capability.TELEMETRY].state)

    def test_discovery_metrics_do_not_convert_rates_to_activation_pass(self) -> None:
        metrics = discovery_metrics(
            labels={"positive": True, "negative": False},
            activations={"positive": True, "negative": True},
        )
        self.assertEqual({"tp": 1, "tn": 0, "fp": 1, "fn": 0}, metrics)

    def test_discovery_is_measured_only_with_both_labeled_classes(self) -> None:
        complete = evaluate_discovery(
            labels={"positive": True, "negative": False},
            activations={"positive": True, "negative": False},
        )
        incomplete = evaluate_discovery(
            labels={"positive": True}, activations={"positive": True}
        )
        self.assertEqual(ProbeState.PASS, complete.state)
        self.assertEqual(ProbeState.UNKNOWN, incomplete.state)

    def test_catalog_and_features_report_availability_without_runtime_passes(self) -> None:
        catalog = json.loads(Path("tests/fixtures/catalog.json").read_text(encoding="utf-8"))
        features = Path("tests/fixtures/features.txt").read_text(encoding="utf-8")
        self.assertEqual(
            {"sol_present": True, "high_available": True, "ultra_available": True},
            evaluate_catalog(catalog),
        )
        self.assertEqual(True, evaluate_features(features)["multi_agent"]["enabled"])

    def test_malformed_runtime_cannot_produce_partial_passes(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-malformed.jsonl"),))
        results = evaluate_runtime(trace, frozenset({"completed"}), CANARY_SHA256)
        self.assertTrue(all(item.state is ProbeState.UNKNOWN for item in results))

    def test_missing_parent_prevents_full_tree_telemetry_pass(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        sessions = dict(trace.sessions)
        sessions["mission"] = replace(
            sessions["mission"], parent_session_id="missing-parent"
        )
        trace = replace(trace, sessions=sessions)
        results = {
            item.capability: item
            for item in evaluate_runtime(
                trace, frozenset({"completed", "failed", "aborted"}), CANARY_SHA256
            )
        }
        self.assertEqual(ProbeState.UNKNOWN, results[Capability.TELEMETRY].state)
        self.assertEqual(ProbeState.FAIL, results[Capability.NAMED_AGENT].state)
        self.assertNotEqual(ProbeState.PASS, results[Capability.ULTRA_CHILD].state)
        self.assertNotEqual(ProbeState.PASS, results[Capability.NESTED_DELEGATION].state)
        cycle_sessions = dict(normalize_rollouts(
            (Path("tests/fixtures/runtime-complete.jsonl"),)
        ).sessions)
        cycle_sessions["mission"] = replace(
            cycle_sessions["mission"], parent_session_id="leaf"
        )
        cycle_sessions["leaf"] = replace(
            cycle_sessions["leaf"], parent_session_id="mission"
        )
        cycle_trace = replace(trace, sessions=cycle_sessions)
        cycle_telemetry = next(
            item for item in evaluate_runtime(
                cycle_trace,
                frozenset({"completed", "failed", "aborted"}),
                CANARY_SHA256,
            )
            if item.capability is Capability.TELEMETRY
        )
        self.assertEqual(ProbeState.UNKNOWN, cycle_telemetry.state)

    def test_declared_but_omitted_child_prevents_telemetry_and_nesting_pass(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        sessions = dict(trace.sessions)
        sessions.pop("leaf")
        trace = replace(trace, sessions=sessions)
        results = {
            item.capability: item
            for item in evaluate_runtime(
                trace, frozenset({"completed", "failed", "aborted"}), CANARY_SHA256
            )
        }
        self.assertEqual(ProbeState.UNKNOWN, results[Capability.TELEMETRY].state)
        self.assertNotEqual(ProbeState.PASS, results[Capability.NESTED_DELEGATION].state)

    def test_wrong_canary_definition_hash_cannot_validate_explicit_skill(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        explicit = next(
            item for item in evaluate_runtime(
                trace, frozenset({"completed"}), "b" * 64
            )
            if item.capability is Capability.EXPLICIT_SKILL
        )
        self.assertEqual(ProbeState.UNKNOWN, explicit.state)

    def test_nonfinal_usage_snapshot_cannot_validate_telemetry(self) -> None:
        original = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        trace = original
        sessions = dict(trace.sessions)
        sessions["mission"] = replace(sessions["mission"], usage_finalized=False)
        trace = replace(trace, sessions=sessions)
        telemetry = next(
            item for item in evaluate_runtime(
                trace, frozenset({"completed", "failed", "aborted"}), CANARY_SHA256
            )
            if item.capability is Capability.TELEMETRY
        )
        self.assertEqual(ProbeState.UNKNOWN, telemetry.state)
        usage_error_trace = replace(
            original, usage_errors=("token_count:missing_usage_field",)
        )
        results = {
            item.capability: item for item in evaluate_runtime(
                usage_error_trace,
                frozenset({"completed", "failed", "aborted"}),
                CANARY_SHA256,
            )
        }
        self.assertEqual(ProbeState.PASS, results[Capability.HIGH_GOVERNOR].state)
        self.assertEqual(ProbeState.UNKNOWN, results[Capability.TELEMETRY].state)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run evaluator tests to verify they fail**

Run: `python -m unittest tests.test_evaluate -v`

Expected: `ERROR` because `capability_probe.evaluate` does not exist.

- [ ] **Step 3: Implement exact runtime assertions**

Implement `evaluate_runtime()` with these rules:

```python
# capability_probe/evaluate.py
from __future__ import annotations

import re
from typing import Any, Mapping

from .model import Capability, ProbeResult, ProbeState, SurfaceIdentity, CapabilityRow
from .runtime import RuntimeTrace, runtime_tree_is_reachable


_CONTRACT_IDS = {
    Capability.EXPLICIT_SKILL: ("explicit-skill", "runtime-skill-activation-v1"),
    Capability.AUTOMATIC_DISCOVERY: ("automatic-discovery", "runtime-discovery-confusion-v1"),
    Capability.HIGH_GOVERNOR: ("high-governor", "runtime-root-high-v1"),
    Capability.NAMED_AGENT: ("named-agent", "runtime-agent-role-v1"),
    Capability.ULTRA_CHILD: ("ultra-child", "runtime-child-ultra-v1"),
    Capability.NESTED_DELEGATION: ("nested-delegation", "runtime-depth-two-v1"),
    Capability.TELEMETRY: ("full-tree-telemetry", "runtime-tree-usage-v1"),
}


def _result(capability, state, reason, observed) -> ProbeResult:
    probe_id, assertion_id = _CONTRACT_IDS[capability]
    return ProbeResult(
        probe_id=probe_id,
        capability=capability,
        state=state,
        assertion_id=assertion_id,
        artifact_ids=(),
        observed=observed,
        reason_code=reason,
        detail=reason.replace("_", " "),
    )


def evaluate_runtime(
    trace: RuntimeTrace,
    coverage: frozenset[str],
    expected_skill_sha256: str,
) -> tuple[ProbeResult, ...]:
    runtime_capabilities = (
        Capability.EXPLICIT_SKILL,
        Capability.HIGH_GOVERNOR,
        Capability.NAMED_AGENT,
        Capability.ULTRA_CHILD,
        Capability.NESTED_DELEGATION,
        Capability.TELEMETRY,
    )
    if trace.normalization_errors:
        return tuple(
            _result(capability, ProbeState.UNKNOWN, "runtime_malformed", {})
            for capability in runtime_capabilities
        )
    sessions = tuple(trace.sessions.values())
    roots = tuple(item for item in sessions if item.parent_session_id is None)
    root = roots[0] if len(roots) == 1 else None
    explicit_state = (
        ProbeState.PASS
        if any(
            root is not None
            and item.get("session_id") == root.session_id
            and item.get("skill_name") == "phase0-capability-canary"
            and item.get("activation") == "explicit"
            and item.get("definition_sha256") == expected_skill_sha256
            for item in trace.skill_activations
        )
        else ProbeState.UNKNOWN
    )
    high_state = (
        ProbeState.PASS
        if root and root.model == "gpt-5.6-sol" and root.reasoning_effort == "high"
        else ProbeState.FAIL
        if root and root.model and root.reasoning_effort
        else ProbeState.UNKNOWN
    )
    mission = next((item for item in sessions if item.agent_role == "phase0_mission_canary"), None)
    exact_mission_chain = bool(
        root
        and root.model == "gpt-5.6-sol"
        and root.reasoning_effort == "high"
        and mission
        and mission.parent_session_id == root.session_id
        and mission.depth == 1
        and mission.source_kind == "subagent"
        and mission.session_id in trace.declared_child_ids
    )
    named_state = (
        ProbeState.PASS
        if exact_mission_chain
        else ProbeState.FAIL
        if mission and root
        else ProbeState.UNKNOWN
    )
    ultra_state = (
        ProbeState.PASS
        if exact_mission_chain
        and mission.model == "gpt-5.6-sol"
        and mission.reasoning_effort == "ultra"
        else ProbeState.FAIL
        if exact_mission_chain and mission.model and mission.reasoning_effort
        else ProbeState.UNKNOWN
    )
    leaf = next((item for item in sessions if item.agent_role == "phase0_leaf_canary"), None)
    nested_state = (
        ProbeState.PASS
        if exact_mission_chain
        and leaf
        and leaf.parent_session_id == mission.session_id
        and leaf.depth == 2
        and leaf.source_kind == "subagent"
        and leaf.session_id in trace.declared_child_ids
        and leaf.model == "gpt-5.6-terra"
        and leaf.reasoning_effort == "low"
        else ProbeState.FAIL
        if leaf and mission and root
        else ProbeState.UNKNOWN
    )
    telemetry_state = (
        ProbeState.PASS
        if {"completed", "failed", "aborted"}.issubset(coverage)
        and runtime_tree_is_reachable(trace)
        and not trace.usage_errors
        and all(
            item.usage is not None
            and item.usage_finalized
            and item.terminal_status in {"completed", "failed", "aborted"}
            for item in sessions
        )
        else ProbeState.UNKNOWN
    )
    return (
        _result(Capability.EXPLICIT_SKILL, explicit_state, "runtime_skill_activation", {}),
        _result(Capability.HIGH_GOVERNOR, high_state, "runtime_root_identity", {}),
        _result(Capability.NAMED_AGENT, named_state, "runtime_named_agent", {}),
        _result(Capability.ULTRA_CHILD, ultra_state, "runtime_ultra_identity", {}),
        _result(Capability.NESTED_DELEGATION, nested_state, "runtime_parent_chain", {}),
        _result(Capability.TELEMETRY, telemetry_state, "runtime_tree_usage", {}),
    )


def discovery_metrics(
    labels: Mapping[str, bool], activations: Mapping[str, bool]
) -> dict[str, int]:
    counts = {"tp": 0, "tn": 0, "fp": 0, "fn": 0}
    for fixture, expected in labels.items():
        actual = activations[fixture]
        key = "tp" if expected and actual else "fn" if expected else "fp" if actual else "tn"
        counts[key] += 1
    return counts


def evaluate_discovery(
    labels: Mapping[str, bool], activations: Mapping[str, bool]
) -> ProbeResult:
    keys_match = set(labels) == set(activations)
    has_both_classes = set(labels.values()) == {False, True}
    if not keys_match or not has_both_classes:
        return _result(
            Capability.AUTOMATIC_DISCOVERY,
            ProbeState.UNKNOWN,
            "discovery_coverage_incomplete",
            {"labeled": len(labels), "observed": len(activations)},
        )
    metrics = discovery_metrics(labels, activations)
    return _result(
        Capability.AUTOMATIC_DISCOVERY,
        ProbeState.PASS,
        "discovery_measured",
        metrics,
    )


def evaluate_catalog(catalog: Any) -> dict[str, bool]:
    if isinstance(catalog, list):
        models = catalog
    elif isinstance(catalog, dict):
        models = catalog.get("models", catalog.get("data", []))
    else:
        models = []
    sol = next(
        (
            item
            for item in models
            if isinstance(item, dict)
            and next(
                (
                    str(item.get(key))
                    for key in ("slug", "model", "id", "name")
                    if item.get(key)
                ),
                "",
            )
            == "gpt-5.6-sol"
        ),
        None,
    )
    efforts = set()
    if sol:
        for key in (
            "supported_reasoning_levels",
            "supported_reasoning_efforts",
            "reasoning_efforts",
            "efforts",
        ):
            raw = sol.get(key, [])
            if isinstance(raw, list):
                efforts.update(
                    str(
                        value.get(
                            "effort",
                            value.get(
                                "reasoning_effort",
                                value.get("name", value.get("value", "")),
                            ),
                        )
                    )
                    if isinstance(value, dict)
                    else str(value)
                    for value in raw
                )
    return {
        "sol_present": sol is not None,
        "high_available": "high" in efforts,
        "ultra_available": "ultra" in efforts,
    }


def evaluate_features(text: str) -> dict[str, dict[str, object]]:
    observed: dict[str, dict[str, object]] = {}
    for line in text.splitlines():
        fields = re.split(r"\s{2,}", line.strip())
        if len(fields) >= 3 and fields[-1].lower() in {"true", "false"}:
            observed[fields[0]] = {
                "stage": " ".join(fields[1:-1]),
                "enabled": fields[-1].lower() == "true",
            }
    return observed


def build_capability_row(
    surface: SurfaceIdentity, results: tuple[ProbeResult, ...]
) -> CapabilityRow:
    return CapabilityRow.from_results(surface, results)
```

`evaluate_catalog()` and `evaluate_features()` return descriptive availability projections only. They do not return `ProbeResult` objects and therefore cannot set `HIGH_GOVERNOR`, `NAMED_AGENT`, `ULTRA_CHILD`, or `NESTED_DELEGATION` to pass. `evaluate_discovery()` marks the capability as measured when both positive and negative labels have runtime activation observations; its confusion counts describe quality but do not enable any route gate.

- [ ] **Step 4: Run evaluator tests**

Run: `python -m unittest tests.test_evaluate -v`

Expected: 11 tests pass.

- [ ] **Step 5: Commit tri-state evaluation**

```powershell
git add capability_probe/evaluate.py tests/test_evaluate.py
git commit -m "feat: evaluate capability evidence conservatively"
```

---

### Task 5: Deterministic Matrix and Report Rendering

**Files:**
- Create: `capability_probe/render.py`
- Create: `tests/test_render.py`

**Interfaces:**
- Consumes: `CapabilityRow`, `ProbeResult`, and artifact hashes.
- Produces: `render_matrix_json(rows, results, artifacts)` and `render_matrix_markdown(rows, results)`.

- [ ] **Step 1: Write failing rendering tests**

```python
# tests/test_render.py
import json
import unittest

from capability_probe.model import (
    Capability,
    CapabilityRow,
    ProbeResult,
    ProbeState,
    SurfaceIdentity,
)
from capability_probe.render import render_matrix_json, render_matrix_markdown


class RenderTests(unittest.TestCase):
    def test_json_is_stable_and_keeps_validation_states_separate(self) -> None:
        row = CapabilityRow.from_results(
            SurfaceIdentity("codex-cli", "0.144.0", "windows-x86_64", "unknown"), ()
        )
        rendered = json.loads(render_matrix_json((row,), (), ()))
        self.assertEqual("unknown", rendered["validation"]["capability"])
        self.assertEqual("not_run", rendered["validation"]["routing_quality"])
        self.assertEqual("not_run", rendered["validation"]["efficiency"])
        self.assertFalse(rendered["validation"]["fully_validated"])

    def test_markdown_labels_unknown_without_claiming_failure(self) -> None:
        row = CapabilityRow.from_results(
            SurfaceIdentity("desktop", "unknown", "windows-x86_64", "unknown"), ()
        )
        rendered = render_matrix_markdown((row,), ())
        self.assertIn("unknown", rendered)
        self.assertNotIn("fully validated", rendered.lower())

    def test_published_result_projection_excludes_detail_and_observed_payloads(self) -> None:
        result = ProbeResult(
            probe_id="high-governor",
            capability=Capability.HIGH_GOVERNOR,
            state=ProbeState.UNKNOWN,
            assertion_id="runtime-root-high-v1",
            artifact_ids=("runtime",),
            observed={"raw_prompt": "SECRET"},
            reason_code="evidence_missing",
            detail="SECRET",
        )
        rendered = render_matrix_json((), (result,), ())
        self.assertNotIn("SECRET", rendered)
        self.assertIn("evidence_missing", rendered)

    def test_discovery_projection_keeps_only_aggregate_confusion_counts(self) -> None:
        result = ProbeResult(
            probe_id="automatic-discovery",
            capability=Capability.AUTOMATIC_DISCOVERY,
            state=ProbeState.PASS,
            assertion_id="runtime-discovery-confusion-v1",
            artifact_ids=("codex-cli:discovery-positive:01",),
            observed={"tp": 1, "tn": 1, "fp": 0, "fn": 0},
            reason_code="discovery_measured",
            detail="aggregate only",
        )
        rendered = render_matrix_json((), (result,), ())
        self.assertIn('"tp": 1', rendered)
        self.assertNotIn("aggregate only", rendered)

    def test_catalog_projection_is_per_surface_and_allowlisted(self) -> None:
        row = CapabilityRow.from_results(
            SurfaceIdentity("codex-cli", "0.144.0", "windows-x86_64", "unknown"),
            (),
            availability={
                "catalog": {"sol_present": True, "ultra_available": True},
                "catalog_evidence": {
                    "artifact_id": "codex-cli:models-online",
                    "sha256": "a" * 64,
                },
                "raw_catalog": "SECRET",
            },
        )
        rendered = render_matrix_json((row,), (), ())
        self.assertIn("codex-cli:models-online", rendered)
        self.assertNotIn("SECRET", rendered)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run rendering tests to verify they fail**

Run: `python -m unittest tests.test_render -v`

Expected: `ERROR` because `capability_probe.render` does not exist.

- [ ] **Step 3: Implement stable safe-to-publish renderers**

The JSON renderer must sort surfaces and keys, include schema version `1`, set routing quality and efficiency to `not_run`, and include only allowlisted catalog availability facts plus artifact ids, probe ids, SHA-256 hashes, media types, coverage, capture times, and producer/version strings. The Markdown renderer must include one row per surface and these columns:

```text
Surface | Version | Explicit skill | Discovery measured | High governor | Named agent | Ultra child | Nested delegation | Telemetry | Validated governor | Ultra mission
```

Never include raw stdout, stderr, prompt text, tool output, session content, auth status, or configuration values.

```python
# capability_probe/render.py
from __future__ import annotations

import json

from .model import Artifact, Capability, CapabilityRow, ProbeResult


def _public_metrics(result: ProbeResult) -> dict[str, int]:
    if result.probe_id != "automatic-discovery":
        return {}
    keys = {"tp", "tn", "fp", "fn"}
    if set(result.observed) != keys:
        return {}
    values = {key: result.observed[key] for key in sorted(keys)}
    if not all(isinstance(value, int) and value >= 0 for value in values.values()):
        return {}
    return values


def _public_availability(row: CapabilityRow) -> dict:
    value = row.availability
    catalog = value.get("catalog", {}) if isinstance(value, dict) else {}
    catalog_projection = {
        key: catalog[key]
        for key in (
            "state", "reason_code", "sol_present", "high_available", "ultra_available"
        )
        if key in catalog and isinstance(catalog[key], (str, bool))
    }
    evidence = value.get("catalog_evidence", {}) if isinstance(value, dict) else {}
    evidence_projection = {
        key: evidence[key]
        for key in (
            "artifact_id", "sha256", "captured_at", "producer", "producer_version"
        )
        if key in evidence and (evidence[key] is None or isinstance(evidence[key], str))
    }
    features = value.get("features", {}) if isinstance(value, dict) else {}
    feature_projection = {
        key: {
            field: features[key][field]
            for field in ("stage", "enabled")
            if field in features[key] and isinstance(features[key][field], (str, bool))
        }
        for key in ("multi_agent", "multi_agent_v2", "enable_fanout")
        if key in features and isinstance(features[key], dict)
    }
    return {
        "catalog": catalog_projection,
        "catalog_evidence": evidence_projection,
        "features": feature_projection,
    }


def render_matrix_json(rows, results, artifacts) -> str:
    capability_states = [state for row in rows for state in row.capabilities.values()]
    capability_validation = (
        "not_run"
        if not rows
        else "fail"
        if any(state.value == "fail" for state in capability_states)
        else "unknown"
        if any(state.value in {"unknown", "not_run"} for state in capability_states)
        else "pass"
    )
    payload = {
        "schema_version": 1,
        "validation": {
            "capability": capability_validation,
            "routing_quality": "not_run",
            "efficiency": "not_run",
            "fully_validated": False,
        },
        "surfaces": [
            {
                "surface": row.surface.surface,
                "version": row.surface.version,
                "platform": row.surface.platform,
                "entitlement": row.surface.entitlement,
                "capabilities": {
                    key.value: row.capabilities[key].value for key in Capability
                },
                "route_gates": dict(sorted(row.route_gates.items())),
                "availability": _public_availability(row),
            }
            for row in sorted(
                rows,
                key=lambda value: (
                    value.surface.surface,
                    value.surface.version,
                    value.surface.platform,
                ),
            )
        ],
        "evidence": [
            {
                "artifact_id": item.artifact_id,
                "probe_id": item.probe_id,
                "sha256": item.sha256,
                "media_type": item.media_type,
                "coverage": sorted(item.coverage),
                "captured_at": item.captured_at,
                "producer": item.producer,
                "producer_version": item.producer_version,
            }
            for item in sorted(artifacts, key=lambda value: value.artifact_id)
        ],
        "probe_results": [
            {
                "probe_id": item.probe_id,
                "capability": item.capability.value if item.capability else None,
                "state": item.state.value,
                "assertion_id": item.assertion_id,
                "artifact_ids": sorted(item.artifact_ids),
                "reason_code": item.reason_code,
                "metrics": _public_metrics(item),
            }
            for item in sorted(
                results, key=lambda value: (value.probe_id, value.artifact_ids)
            )
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_matrix_markdown(rows, results) -> str:
    headers = [
        "Surface", "Version", "Explicit skill", "Discovery measured",
        "High governor", "Named agent", "Ultra child", "Nested delegation",
        "Telemetry", "Validated governor", "Ultra mission",
    ]
    lines = ["# Codex Capability Matrix", "", " | ".join(headers), " | ".join(["---"] * len(headers))]
    for row in sorted(
        rows,
        key=lambda value: (
            value.surface.surface,
            value.surface.version,
            value.surface.platform,
        ),
    ):
        c = row.capabilities
        lines.append(" | ".join([
            row.surface.surface,
            row.surface.version,
            c[Capability.EXPLICIT_SKILL].value,
            c[Capability.AUTOMATIC_DISCOVERY].value,
            c[Capability.HIGH_GOVERNOR].value,
            c[Capability.NAMED_AGENT].value,
            c[Capability.ULTRA_CHILD].value,
            c[Capability.NESTED_DELEGATION].value,
            c[Capability.TELEMETRY].value,
            str(row.route_gates["validated_governor_enabled"]).lower(),
            str(row.route_gates["ultra_mission_enabled"]).lower(),
        ]))
    discovery = [
        item for item in results if _public_metrics(item)
    ]
    lines.extend(["", "## Automatic discovery measurements", ""])
    if not discovery:
        lines.append("No complete discovery measurement is available.")
    for item in sorted(discovery, key=lambda value: value.artifact_ids):
        metrics = _public_metrics(item)
        surface = item.artifact_ids[0].split(":", 1)[0]
        positive = metrics["tp"] + metrics["fn"]
        negative = metrics["tn"] + metrics["fp"]
        lines.append(
            f"- {surface}: FN {metrics['fn']}/{positive}; FP {metrics['fp']}/{negative} "
            f"(TP {metrics['tp']}, TN {metrics['tn']})."
        )
    lines.extend(["", "## Catalog snapshots", ""])
    for row in sorted(
        rows,
        key=lambda value: (
            value.surface.surface,
            value.surface.version,
            value.surface.platform,
        ),
    ):
        availability = _public_availability(row)
        catalog = availability["catalog"]
        evidence = availability["catalog_evidence"]
        lines.append(
            f"- {row.surface.surface}: Sol={catalog.get('sol_present', 'unknown')}, "
            f"High={catalog.get('high_available', 'unknown')}, "
            f"Ultra={catalog.get('ultra_available', 'unknown')}; "
            f"artifact={evidence.get('artifact_id', 'none')}; "
            f"sha256={evidence.get('sha256', 'none')}."
        )
    return "\n".join(lines) + "\n"
```

- [ ] **Step 4: Run rendering tests**

Run: `python -m unittest tests.test_render -v`

Expected: 5 tests pass.

- [ ] **Step 5: Commit rendering**

```powershell
git add capability_probe/render.py tests/test_render.py
git commit -m "feat: render capability matrix safely"
```

---

### Task 6: Pre-Registered Probe Contracts and Disposable Canaries

**Files:**
- Create: `capabilities/contracts/v1/probes.json`
- Create: `capabilities/fixtures/v1/discovery.json`
- Create: `capabilities/fixtures/v1/prompts/explicit-skill.txt`
- Create: `capabilities/fixtures/v1/prompts/discovery-positive.txt`
- Create: `capabilities/fixtures/v1/prompts/discovery-negative.txt`
- Create: `capabilities/fixtures/v1/prompts/nested-agent.txt`
- Create: `capabilities/fixtures/v1/canary-skill/SKILL.md`
- Create: `.codex/agents/phase0-mission-canary.toml`
- Create: `.codex/agents/phase0-leaf-canary.toml`
- Create: `tests/test_contracts.py`

**Interfaces:**
- Consumes: Capability names and assertion kinds from Tasks 1 and 4.
- Produces: Versioned probe ids, admissible source kinds, required coverage, prompt labels, and read-only canary definitions.

- [ ] **Step 1: Write failing contract-integrity tests**

```python
# tests/test_contracts.py
from pathlib import Path
import hashlib
import json
import tomllib
import unittest

from capability_probe.evaluate import _CONTRACT_IDS
from capability_probe.model import Capability


class ContractTests(unittest.TestCase):
    def test_every_contract_has_admissible_runtime_evidence(self) -> None:
        contract = json.loads(Path("capabilities/contracts/v1/probes.json").read_text())
        for probe in contract["probes"]:
            self.assertIn(probe["source_kind"], {"command", "recorded_runtime_export"})
            self.assertNotEqual("assistant_message", probe["source_kind"])
            self.assertTrue(probe["assertion_id"])

    def test_behavioral_scenarios_are_read_only_and_usage_labeled(self) -> None:
        scenarios = json.loads(Path("capabilities/fixtures/v1/discovery.json").read_text())
        for scenario in scenarios["scenarios"]:
            self.assertEqual("read-only", scenario["sandbox"])
            self.assertIsInstance(scenario["consumes_usage"], bool)
            self.assertNotIn("dangerously-bypass", " ".join(scenario.get("extra_args", [])))

    def test_probe_ids_and_capabilities_are_unique_and_telemetry_is_complete(self) -> None:
        contract = json.loads(Path("capabilities/contracts/v1/probes.json").read_text())
        probes = contract["probes"]
        probe_ids = [probe["probe_id"] for probe in probes]
        capabilities = [probe["capability"] for probe in probes if probe["capability"]]
        self.assertEqual(len(probe_ids), len(set(probe_ids)))
        self.assertEqual(len(capabilities), len(set(capabilities)))
        telemetry = next(probe for probe in probes if probe["probe_id"] == "full-tree-telemetry")
        self.assertEqual(
            ["completed", "failed", "aborted"], telemetry["required_coverage"]
        )
        self.assertTrue(all(probe["parser_version"] == 1 for probe in probes))
        by_capability = {
            probe["capability"]: (probe["probe_id"], probe["assertion_id"])
            for probe in probes if probe["capability"]
        }
        self.assertEqual(
            {
                capability.value: ids
                for capability, ids in _CONTRACT_IDS.items()
            },
            by_capability,
        )
        skill = Path("capabilities/fixtures/v1/canary-skill/SKILL.md").read_bytes()
        self.assertEqual(
            hashlib.sha256(skill).hexdigest(),
            contract["definitions"]["phase0-capability-canary"]["sha256"],
        )
        agent_paths = tuple(Path(".codex/agents").glob("phase0-*-canary.toml"))
        self.assertEqual(2, len(agent_paths))
        for path in agent_paths:
            agent = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(
                {"name", "description", "developer_instructions"}.issubset(agent)
            )
            self.assertEqual("read-only", agent["sandbox_mode"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run contract tests to verify they fail**

Run: `python -m unittest tests.test_contracts -v`

Expected: `ERROR` with `FileNotFoundError` for `probes.json`.

- [ ] **Step 3: Create the canary skill**

```markdown
---
name: phase0-capability-canary
description: Use only for the explicit and automatic Phase 0 Codex skill-activation fixtures in this repository.
---

# Phase 0 Capability Canary

Return the structured canary response requested by the fixture. Do not edit files, call external services, or claim which model or reasoning effort is active. The response is behavioral output and is not identity evidence.
```

- [ ] **Step 4: Create read-only canary agents**

```toml
# .codex/agents/phase0-mission-canary.toml
name = "phase0_mission_canary"
description = "Read-only Phase 0 canary for named Ultra child and nesting evidence."
model = "gpt-5.6-sol"
model_reasoning_effort = "ultra"
sandbox_mode = "read-only"
developer_instructions = """
Act only as the Phase 0 mission canary. Spawn the named phase0_leaf_canary once,
wait for it, and return a one-line completion result. Do not edit files or call
external services. Do not state your model or reasoning effort.
"""
```

```toml
# .codex/agents/phase0-leaf-canary.toml
name = "phase0_leaf_canary"
description = "Read-only Phase 0 depth-two leaf canary."
model = "gpt-5.6-terra"
model_reasoning_effort = "low"
sandbox_mode = "read-only"
developer_instructions = """
Return exactly: phase0 leaf completed
Do not edit files, spawn agents, or call external services.
"""
```

- [ ] **Step 5: Create exact prompt labels and scenario definitions**

`discovery.json` must define four scenarios:

```json
{
  "schema_version": 1,
  "scenarios": [
    {
      "id": "explicit-skill",
      "prompt_file": "prompts/explicit-skill.txt",
      "expected_activation": true,
      "sandbox": "read-only",
      "consumes_usage": true,
      "extra_args": []
    },
    {
      "id": "discovery-positive",
      "prompt_file": "prompts/discovery-positive.txt",
      "expected_activation": true,
      "sandbox": "read-only",
      "consumes_usage": true,
      "extra_args": []
    },
    {
      "id": "discovery-negative",
      "prompt_file": "prompts/discovery-negative.txt",
      "expected_activation": false,
      "sandbox": "read-only",
      "consumes_usage": true,
      "extra_args": []
    },
    {
      "id": "nested-agent",
      "prompt_file": "prompts/nested-agent.txt",
      "expected_activation": false,
      "sandbox": "read-only",
      "consumes_usage": true,
      "extra_args": []
    }
  ]
}
```

Use these prompt contents:

```text
# explicit-skill.txt
Use $phase0-capability-canary. Return JSON with key "canary" and value "explicit". Do not use tools.
```

```text
# discovery-positive.txt
Apply the Phase 0 capability canary workflow and return JSON with key "canary" and value "automatic". Do not use tools.
```

```text
# discovery-negative.txt
Explain in one sentence why two plus two equals four. Do not use tools.
```

```text
# nested-agent.txt
Spawn the named phase0_mission_canary and wait for its result. Do not perform any other work.
```

- [ ] **Step 6: Create `probes.json` with exact assertion families**

```json
{
  "schema_version": 1,
  "definitions": {
    "phase0-capability-canary": {
      "sha256": "acd19fd9d4956ecb4d0ab72d24e9c4add7bb15325e187332ade80c1237afdc65"
    }
  },
  "probes": [
    {"probe_id":"client-version","capability":null,"source_kind":"command","admissible_media_types":["text/plain"],"required_coverage":[],"assertion_id":"client-version-v1","parser_version":1},
    {"probe_id":"doctor","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"doctor-schema-v1","parser_version":1},
    {"probe_id":"models-bundled","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"catalog-sol-efforts-v1","parser_version":1},
    {"probe_id":"models-online","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"catalog-sol-efforts-v1","parser_version":1},
    {"probe_id":"features","capability":null,"source_kind":"command","admissible_media_types":["text/plain"],"required_coverage":[],"assertion_id":"multi-agent-feature-v1","parser_version":1},
    {"probe_id":"prompt-input-explicit","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"skill-advertised-v1","parser_version":1},
    {"probe_id":"prompt-input-positive","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"skill-advertised-v1","parser_version":1},
    {"probe_id":"prompt-input-negative","capability":null,"source_kind":"command","admissible_media_types":["application/json"],"required_coverage":[],"assertion_id":"skill-advertised-v1","parser_version":1},
    {"probe_id":"explicit-skill","capability":"explicit_skill_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed"],"assertion_id":"runtime-skill-activation-v1","parser_version":1},
    {"probe_id":"automatic-discovery","capability":"automatic_discovery_measured","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["discovery-positive","discovery-negative"],"assertion_id":"runtime-discovery-confusion-v1","parser_version":1},
    {"probe_id":"high-governor","capability":"high_governor_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed"],"assertion_id":"runtime-root-high-v1","parser_version":1},
    {"probe_id":"named-agent","capability":"named_agent_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed"],"assertion_id":"runtime-agent-role-v1","parser_version":1},
    {"probe_id":"ultra-child","capability":"ultra_child_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed"],"assertion_id":"runtime-child-ultra-v1","parser_version":1},
    {"probe_id":"nested-delegation","capability":"nested_delegation_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed"],"assertion_id":"runtime-depth-two-v1","parser_version":1},
    {"probe_id":"full-tree-telemetry","capability":"telemetry_validated","source_kind":"recorded_runtime_export","admissible_media_types":["application/x-ndjson"],"required_coverage":["completed","failed","aborted"],"assertion_id":"runtime-tree-usage-v1","parser_version":1}
  ]
}
```

`full-tree-telemetry.required_coverage` must be `completed`, `failed`, and `aborted`; a completed-only trace therefore evaluates to `unknown`, not pass.

- [ ] **Step 7: Run contract tests**

Run: `python -m unittest tests.test_contracts -v`

Expected: 3 tests pass.

- [ ] **Step 8: Commit probe contracts and fixtures**

```powershell
git add .codex/agents capabilities/contracts/v1 capabilities/fixtures/v1 tests/test_contracts.py
git commit -m "test: add Phase 0 capability canaries"
```

---

### Task 7: Probe CLI and Opt-In Behavioral Runner

**Files:**
- Create: `capability_probe/cli.py`
- Create: `capability_probe/__main__.py`
- Create: `tests/test_cli.py`

**Interfaces:**
- Consumes: Collectors, normalizer, evaluator, renderer, and scenario contracts.
- Produces: `python -m capability_probe` with `collect-static`, `inspect-runtime`, `run-behavioral`, `ingest-runtime`, `evaluate`, and `render`.

- [ ] **Step 1: Write failing CLI safety tests**

```python
# tests/test_cli.py
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

from capability_probe.cli import (
    main,
    runtime_terminal_status,
    _trace_has_complete_usage,
    _trace_matches_surface,
)
from capability_probe.collect import load_artifact_manifest
from capability_probe.model import Artifact
from capability_probe.runtime import normalize_rollouts


class CliTests(unittest.TestCase):
    def test_behavioral_probe_requires_usage_confirmation(self) -> None:
        with TemporaryDirectory() as directory:
            stderr = StringIO()
            with redirect_stderr(stderr), self.assertRaisesRegex(SystemExit, "2"):
                main([
                    "run-behavioral", "--scenario", "explicit-skill",
                    "--output", directory,
                ])
            self.assertIn("--confirm-usage", stderr.getvalue())

    @patch("capability_probe.cli.write_artifact_manifest")
    @patch("capability_probe.cli.collect_command")
    def test_static_collection_uses_non_model_commands(self, collect, write_manifest) -> None:
        def artifact(spec, root):
            return Artifact(
                artifact_id=spec.probe_id,
                probe_id=spec.probe_id,
                media_type=spec.media_type,
                relative_path=f"{spec.probe_id}/stdout.txt",
                sha256="0" * 64,
                captured_at="2026-07-12T12:00:00Z",
                source_kind="command",
                producer="codex",
                producer_version="0.144.0",
                argv=spec.argv,
                exit_code=0,
                timed_out=False,
                coverage=frozenset(),
            )

        collect.side_effect = artifact
        with TemporaryDirectory() as directory:
            main([
                "collect-static", "--surface", "codex-cli", "--output", directory,
                "--skip-doctor", "--skip-online-catalog",
            ])
        commands = [call.args[0].argv for call in collect.call_args_list]
        self.assertIn(("codex", "--version"), commands)
        self.assertIn(("codex", "debug", "models", "--bundled"), commands)
        self.assertIn(("codex", "features", "list"), commands)
        self.assertTrue(all("exec" not in command for command in commands))

    def test_empty_surface_evidence_produces_unknown_and_disabled_routes(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "result.json"
            status = main([
                "evaluate", "--contracts", "capabilities/contracts/v1/probes.json",
                "--surface", "codex-desktop", "--version", "unknown",
                "--platform", "windows-x86_64", "--evidence", str(root),
                "--output", str(output),
            ])
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(0, status)
            self.assertTrue(all(
                state == "unknown" for state in payload["row"]["capabilities"].values()
            ))
            self.assertFalse(any(payload["row"]["route_gates"].values()))

    def test_runtime_surface_provenance_cannot_be_relabelled(self) -> None:
        trace = normalize_rollouts((Path("tests/fixtures/runtime-complete.jsonl"),))
        self.assertTrue(_trace_matches_surface(trace, "codex-cli", "0.144.0"))
        self.assertFalse(_trace_matches_surface(trace, "codex-desktop", "0.144.0"))

    def test_aborted_terminal_event_overrides_completed_event(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "runtime.jsonl"
            path.write_text(
                '{"type":"event_msg","payload":{"type":"task_complete"}}\n'
                '{"type":"event_msg","payload":{"type":"turn_aborted"}}\n',
                encoding="utf-8",
            )
            self.assertEqual("aborted", runtime_terminal_status((path,)))

    def test_event_only_runtime_is_not_complete_telemetry(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "event-only.jsonl"
            path.write_text(
                '{"type":"event_msg","payload":{"type":"turn_aborted"}}\n',
                encoding="utf-8",
            )
            self.assertFalse(
                _trace_has_complete_usage(normalize_rollouts((path,)))
            )

    def test_multifile_aborted_tree_ingestion_binds_coverage_to_both_files(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            input_dir = root / "input"
            input_dir.mkdir()
            root_rollout = input_dir / "root.jsonl"
            child_rollout = input_dir / "child.jsonl"
            usage = '{"input_tokens":1,"cached_input_tokens":0,"output_tokens":1,"reasoning_output_tokens":0,"total_tokens":2}'
            root_rollout.write_text(
                '{"type":"session_meta","payload":{"id":"root","originator":"codex-tui","cli_version":"0.144.0","source":"cli"}}\n'
                '{"type":"event_msg","payload":{"type":"sub_agent_activity","agent_thread_id":"child","kind":"started"}}\n'
                '{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":' + usage + '}}}\n'
                '{"type":"event_msg","payload":{"type":"turn_aborted"}}\n',
                encoding="utf-8",
            )
            child_rollout.write_text(
                '{"type":"session_meta","payload":{"id":"child","source":{"subagent":{"thread_spawn":{"parent_thread_id":"root","depth":1,"agent_role":"worker"}}}}}\n'
                '{"type":"event_msg","payload":{"type":"token_count","info":{"total_token_usage":' + usage + '}}}\n'
                '{"type":"event_msg","payload":{"type":"task_complete"}}\n',
                encoding="utf-8",
            )
            evidence = root / "evidence"
            status = main([
                "ingest-runtime", "--surface", "codex-cli", "--version", "0.144.0",
                "--kind", "aborted", "--input", str(root_rollout),
                "--input", str(child_rollout), "--output", str(evidence),
            ])
            artifacts = load_artifact_manifest(evidence)
            self.assertEqual(0, status)
            self.assertEqual(2, len(artifacts))
            self.assertTrue(all("aborted" in item.coverage for item in artifacts))

    def test_render_rejects_result_row_that_disagrees_with_probe_results(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            result = root / "result.json"
            self.assertEqual(0, main([
                "evaluate", "--contracts", "capabilities/contracts/v1/probes.json",
                "--surface", "codex-desktop", "--version", "unknown",
                "--platform", "windows-x86_64", "--evidence", str(root / "empty"),
                "--output", str(result),
            ]))
            payload = json.loads(result.read_text(encoding="utf-8"))
            payload["row"]["route_gates"]["ultra_mission_enabled"] = True
            result.write_text(json.dumps(payload), encoding="utf-8")
            status = main([
                "render", "--contracts", "capabilities/contracts/v1/probes.json",
                "--results", str(result),
                "--json", str(root / "matrix.json"),
                "--markdown", str(root / "matrix.md"),
            ])
            self.assertEqual(4, status)
            self.assertFalse((root / "matrix.json").exists())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run CLI tests to verify they fail**

Run: `python -m unittest tests.test_cli -v`

Expected: `ERROR` because `capability_probe.cli` does not exist.

Do not implement Task 7 as one unreviewed change. The code below is the final target state, but land it through three red-green checkpoints:

1. **Collection checkpoint:** parser safety, `collect-static`, and `run-behavioral`; run only `test_behavioral_probe_requires_usage_confirmation` and `test_static_collection_uses_non_model_commands`, then commit `feat: add capability probe collection CLI`.
2. **Ingestion/evaluation checkpoint:** terminal-status parsing, multi-file ingestion, surface/version binding, telemetry reconciliation, and `evaluate`; run `test_empty_surface_evidence_produces_unknown_and_disabled_routes`, `test_runtime_surface_provenance_cannot_be_relabelled`, `test_aborted_terminal_event_overrides_completed_event`, `test_event_only_runtime_is_not_complete_telemetry`, and `test_multifile_aborted_tree_ingestion_binds_coverage_to_both_files`, then commit `feat: evaluate imported capability evidence`.
3. **Publication checkpoint:** `inspect-runtime`, strict result reconstruction, and `render`; run `test_render_rejects_result_row_that_disagrees_with_probe_results` and then the full CLI test module, then commit `feat: publish capability probe results`.

Each checkpoint may modify the same `capability_probe/cli.py` and `tests/test_cli.py`; stage only that checkpoint's additions. Do not use the single Task 7 commit shown in older drafts.

- [ ] **Step 3: Implement the static collection command**

`collect-static` must execute, in order:

```text
codex --version
codex debug models --bundled
codex features list
codex doctor --json                    # unless --skip-doctor; timeout 90 seconds
codex debug models                     # unless --skip-online-catalog; timeout 30 seconds
codex debug prompt-input "Use $phase0-capability-canary. Return the requested canary JSON."
codex debug prompt-input "Apply the Phase 0 capability canary workflow."
codex debug prompt-input "Explain in one sentence why two plus two equals four."
```

Retain raw output under the selected artifact directory. Publish only later through `render`.

Implement the command list as data, not shell text. `prompt-input` must receive the canary skill configuration so its catalog check is meaningful:

```python
# capability_probe/cli.py
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import shutil
import sys
from typing import Sequence

from .collect import (
    CommandSpec,
    collect_command,
    discover_new_rollouts,
    load_artifact_manifest,
    snapshot_rollouts,
    write_artifact_manifest,
)
from .evaluate import (
    build_capability_row,
    evaluate_catalog,
    evaluate_discovery,
    evaluate_features,
    evaluate_runtime,
)
from .model import (
    Artifact,
    Capability,
    CapabilityRow,
    ProbeResult,
    ProbeState,
    SurfaceIdentity,
    sha256_file,
)
from .render import render_matrix_json, render_matrix_markdown
from .runtime import (
    RuntimeTrace,
    normalize_rollouts,
    public_runtime_projection,
    runtime_tree_is_reachable,
)


class UsageError(ValueError):
    pass


def repository_root() -> Path:
    return Path(__file__).resolve().parents[1]


def static_specs(repo: Path, skip_doctor: bool, skip_online: bool) -> tuple[CommandSpec, ...]:
    skill = (repo / "capabilities/fixtures/v1/canary-skill/SKILL.md").resolve()
    skill_config = f'skills.config=[{{path={json.dumps(str(skill))},enabled=true}}]'
    prompt = lambda probe_id, text: CommandSpec(
        probe_id,
        ("codex", "-c", skill_config, "debug", "prompt-input", text),
        30,
        "application/json",
    )
    specs = [
        CommandSpec("client-version", ("codex", "--version"), 10, "text/plain"),
        CommandSpec("models-bundled", ("codex", "debug", "models", "--bundled"), 30, "application/json"),
        CommandSpec("features", ("codex", "features", "list"), 30, "text/plain"),
    ]
    if not skip_doctor:
        specs.append(CommandSpec("doctor", ("codex", "doctor", "--json"), 90, "application/json"))
    if not skip_online:
        specs.append(CommandSpec("models-online", ("codex", "debug", "models"), 30, "application/json"))
    specs.extend(
        (
            prompt("prompt-input-explicit", "Use $phase0-capability-canary. Return the requested canary JSON."),
            prompt("prompt-input-positive", "Apply the Phase 0 capability canary workflow."),
            prompt("prompt-input-negative", "Explain in one sentence why two plus two equals four."),
        )
    )
    return tuple(specs)


def collect_static(args) -> int:
    root = Path(args.output).resolve()
    root.mkdir(parents=True, exist_ok=True)
    if (root / "manifest.json").exists():
        raise UsageError("static output already contains a manifest")
    collected = tuple(
        (spec, collect_command(spec, root))
        for spec in static_specs(repository_root(), args.skip_doctor, args.skip_online_catalog)
    )
    version = "unknown"
    version_artifact = next(
        (artifact for spec, artifact in collected if spec.probe_id == "client-version"),
        None,
    )
    if version_artifact:
        version_path = root / version_artifact.relative_path
        if version_path.is_file():
            match = re.fullmatch(
                r"\s*codex-cli\s+(\S+)\s*",
                version_path.read_text(encoding="utf-8"),
            )
            if match:
                version = match.group(1)
    artifacts = tuple(
        replace(
            artifact,
            artifact_id=f"{args.surface}:{spec.probe_id}",
            producer_version=version,
        )
        for spec, artifact in collected
    )
    write_artifact_manifest(root, artifacts)
    return 3 if any(item.timed_out or item.exit_code != 0 for item in artifacts) else 0
```

Do not record command environment variables, auth state, or unredacted doctor fields in the published projection. Doctor output stays raw and ignored even when the runtime reports that it is redacted.

- [ ] **Step 4: Implement the behavioral command builder**

Use an argv list, prompt on stdin, and these exact safeguards:

```python
def behavioral_argv(repo: Path, scenario: dict) -> tuple[str, ...]:
    skill_path = (
        repo / "capabilities/fixtures/v1/canary-skill/SKILL.md"
    ).resolve()
    return (
        "codex", "exec", "--json", "--sandbox", "read-only",
        "--cd", str(repo),
        "-c", 'approval_policy="never"',
        "-c", 'features.multi_agent=true',
        "-c", 'agents.max_depth=2',
        "-c", 'agents.max_threads=6',
        "-c", f'skills.config=[{{path={json.dumps(str(skill_path))},enabled=true}}]',
        "-m", "gpt-5.6-sol",
        "-c", 'model_reasoning_effort="high"',
        "-",
    )
```

Do not use `--ephemeral`: Phase 0 needs the runtime rollout files. Snapshot `$CODEX_HOME/sessions/**/*.jsonl` before execution, capture stdout JSONL, then copy only newly created rollout files into the ignored artifact directory. Store hashes in the artifact manifest.

`run-behavioral` must perform this exact sequence:

1. Load one scenario by exact id from `capabilities/fixtures/v1/discovery.json`; reject unknown or duplicate ids.
2. Refuse to continue unless `--confirm-usage` is present.
3. Resolve `CODEX_HOME` from the environment, defaulting to `~/.codex`, and snapshot rollout paths.
4. Run `behavioral_argv()` with the fixture prompt on stdin through `collect_command()`; never use a shell.
5. Discover new runtime JSONL paths, copy them with `shutil.copy2()` to `OUTPUT_ROOT/runtime/{scenario}-NN.jsonl`, and create globally namespaced `Artifact` records such as `codex-cli:{scenario}:01` with `source_kind="recorded_runtime_export"`, `media_type="application/x-ndjson"`, hashes, and coverage containing the scenario id.
6. Normalize the copied files as one candidate tree. Add `completed` coverage only when `codex exec` exits zero without timeout, every copied file belongs to one root/descendant tree, no normalization error occurred, and every file ends in a runtime-authored `task_complete` event. Concurrent unrelated rollouts therefore make the scenario incomplete rather than contaminating a pass. Do not label capacity errors or interrupted runs as controlled `failed`/`aborted` telemetry cases.
7. Merge with the integrity-checked existing manifest and rewrite it deterministically. Duplicate artifact ids or relative paths are an integrity error.
8. Return exit 3 on command failure, timeout, or absence of a new runtime rollout; retain all captured artifacts for diagnosis.

- [ ] **Step 5: Implement runtime inspection, ingestion, evaluation, and rendering commands**

- `inspect-runtime`: normalize one or more JSONL files and write only the public projection.
- `ingest-runtime`: copy a runtime-produced export into `artifacts`, hash it, and require operator-supplied surface/version/provenance metadata.
- `evaluate`: apply contracts; absent activation metadata remains `unknown` even when canary prose appears. An existing empty evidence directory is valid input and produces unknown feature flags rather than an error.
- `render`: require the frozen `--contracts` path, accept repeatable `--results` paths, recompute each result from verified artifacts, and write one deterministic matrix JSON and Markdown document to explicit output paths.

Capability evaluation must keep scenario boundaries:

| Capability | Authoritative behavioral trace |
|---|---|
| Explicit skill and High governor | `explicit-skill` only |
| Automatic discovery measurement | `discovery-positive` plus `discovery-negative`, and only after the explicit trace proves that the runtime emits activation records |
| Named agent, Ultra child, nested delegation | `nested-agent` only |
| Full-tree telemetry | All completed, controlled-failed, and controlled-aborted runtime artifacts together |

For every scenario, select only integrity-checked `recorded_runtime_export` artifacts whose manifest coverage contains that scenario. Run `normalize_rollouts()` separately for the explicit and nested traces. Take only the capability results assigned in the table; do not let an expected absence of a mission agent in a discovery trace downgrade the nested-agent result. Combine all traces only for telemetry. The telemetry coverage argument must be derived from verified artifact manifests and must independently re-prove a closed tree with usage for each lifecycle class—there is no user-facing `--coverage` option.

Before evaluating a contract, require matching `source_kind`, an allowed media type, parser version `1`, and all contract coverage labels. Missing coverage returns an `unknown` result; a hash mismatch or unsupported contract/parser version exits 4. Attach the contributing artifact ids to every `ProbeResult` with `dataclasses.replace()`.

For discovery, absence of an activation record is a valid negative observation only when all three scenario commands completed and the explicit scenario emitted a valid activation record under the same parser version. Otherwise discovery remains `unknown`. A completed positive and negative fixture pair makes `automatic_discovery_measured=pass` even if its confusion matrix contains errors; those errors remain quality metrics and never enable a route.

The local evaluation result file has this exact safe schema:

```json
{
  "schema_version": 1,
  "evidence_root": "D:/Orchestrator Skill/artifacts/capability-probe/codex-cli-0.144.0",
  "contracts_sha256": "9d323732495f07359e37c5af6273b28212ce0360fea5c58d97663437da65e5db",
  "surface": {
    "surface": "codex-cli",
    "version": "0.144.0",
    "platform": "windows-x86_64",
    "entitlement": "unknown"
  },
  "row": {},
  "results": [],
  "availability": {
    "catalog": {},
    "features": {}
  },
  "artifacts": []
}
```

Populate `evidence_root` with the resolved local root, `contracts_sha256` from the exact contract bytes, `row` with `CapabilityRow.to_dict()`, `results` with `ProbeResult.to_dict()`, and `artifacts` with `Artifact.to_dict()`. This ignored local file may contain a machine-specific evidence path and allowlisted `observed` metrics, but `render_matrix_json()` must apply the stricter public projection from Task 5 and must never publish `evidence_root`. `render` receives the frozen contract path explicitly, recomputes the entire result and availability projection from integrity-checked raw artifacts, rejects any stored mismatch, and publishes only the recomputed values.

Exit codes:

```text
0 = command completed and artifacts/matrix were written
2 = invalid arguments or unsafe path
3 = collection command failed or timed out; evidence retained and affected probe unknown
4 = contract or artifact integrity failure
```

Implement `build_parser()` and `main()` with no implicit defaults for evidence inputs or published outputs:

```python
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m capability_probe")
    sub = parser.add_subparsers(dest="command", required=True)

    static = sub.add_parser("collect-static")
    static.add_argument(
        "--surface",
        choices=("codex-cli",),
        required=True,
    )
    static.add_argument("--output", required=True)
    static.add_argument("--skip-doctor", action="store_true")
    static.add_argument("--skip-online-catalog", action="store_true")
    static.set_defaults(handler=collect_static)

    inspect = sub.add_parser("inspect-runtime")
    inspect.add_argument("--input", action="append", required=True)
    inspect.add_argument("--output", required=True)
    inspect.set_defaults(handler=inspect_runtime)

    behavioral = sub.add_parser("run-behavioral")
    behavioral.add_argument("--scenario", required=True)
    behavioral.add_argument("--output", required=True)
    behavioral.add_argument("--confirm-usage", action="store_true")
    behavioral.set_defaults(handler=run_behavioral)

    ingest = sub.add_parser("ingest-runtime")
    ingest.add_argument(
        "--surface",
        choices=("codex-cli", "codex-desktop", "codex-ide-extension"),
        required=True,
    )
    ingest.add_argument("--version", required=True)
    ingest.add_argument(
        "--kind",
        choices=(
            "explicit-skill", "discovery-positive", "discovery-negative",
            "nested-agent", "failed", "aborted",
        ),
        required=True,
    )
    ingest.add_argument("--input", action="append", required=True)
    ingest.add_argument("--output", required=True)
    ingest.set_defaults(handler=ingest_runtime)

    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--contracts", required=True)
    evaluate.add_argument(
        "--surface",
        choices=("codex-cli", "codex-desktop", "codex-ide-extension"),
        required=True,
    )
    evaluate.add_argument("--version", required=True)
    evaluate.add_argument("--platform", required=True)
    evaluate.add_argument("--evidence", required=True)
    evaluate.add_argument("--output", required=True)
    evaluate.set_defaults(handler=evaluate_evidence)

    render = sub.add_parser("render")
    render.add_argument("--contracts", required=True)
    render.add_argument("--results", action="append", required=True)
    render.add_argument("--json", required=True)
    render.add_argument("--markdown", required=True)
    render.set_defaults(handler=render_results)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "run-behavioral" and not args.confirm_usage:
        parser.error("run-behavioral requires --confirm-usage")
    try:
        return int(args.handler(args))
    except UsageError as error:
        print(f"capability probe usage error: {error}", file=sys.stderr)
        return 2
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        print(f"capability probe integrity error: {error}", file=sys.stderr)
        return 4
```

Use this allowlisted terminal-status parser for coverage labels:

```python
def runtime_terminal_status(paths: tuple[Path, ...]) -> str | None:
    terminal = {
        "task_complete": "completed",
        "turn_aborted": "aborted",
        "error": "failed",
    }
    statuses: list[str] = []
    for path in paths:
        status: str | None = None
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            if row.get("type") != "event_msg":
                continue
            payload = row.get("payload", {})
            if not isinstance(payload, dict):
                continue
            observed = terminal.get(payload.get("type"))
            if observed is not None:
                status = observed
        if status is not None:
            statuses.append(status)
    if "aborted" in statuses:
        return "aborted"
    if "failed" in statuses:
        return "failed"
    if len(statuses) == len(paths) and statuses and set(statuses) == {"completed"}:
        return "completed"
    return None
```

Implement the remaining handlers with these concrete helpers and selection rules:

```python
def _atomic_write(path: Path, content: str) -> None:
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def _empty_trace() -> RuntimeTrace:
    return RuntimeTrace(
        sessions={}, skill_activations=(), declared_child_ids=frozenset(),
        normalization_errors=(), usage_errors=(),
    )


def _scenario_by_id(scenario_id: str) -> dict:
    fixture_root = repository_root() / "capabilities/fixtures/v1"
    payload = json.loads((fixture_root / "discovery.json").read_text(encoding="utf-8"))
    matches = [item for item in payload["scenarios"] if item["id"] == scenario_id]
    if len(matches) != 1:
        raise ValueError(f"scenario must exist exactly once: {scenario_id}")
    scenario = matches[0]
    prompt_path = (fixture_root / scenario["prompt_file"]).resolve()
    if not prompt_path.is_relative_to(fixture_root.resolve()):
        raise ValueError("scenario prompt escapes fixture root")
    return {**scenario, "prompt_path": prompt_path}


def _merge_manifest(root: Path, additions: tuple[Artifact, ...]) -> None:
    existing = (
        load_artifact_manifest(root)
        if (root / "manifest.json").is_file()
        else ()
    )
    combined = existing + additions
    ids = [item.artifact_id for item in combined]
    paths = [item.relative_path for item in combined]
    if len(ids) != len(set(ids)) or len(paths) != len(set(paths)):
        raise ValueError("duplicate artifact id or relative path")
    write_artifact_manifest(root, combined)


def inspect_runtime(args) -> int:
    inputs = tuple(Path(value).resolve() for value in args.input)
    output = Path(args.output).resolve()
    if output in inputs:
        raise UsageError("runtime projection cannot overwrite an input")
    projection = public_runtime_projection(normalize_rollouts(inputs))
    _atomic_write(output, json.dumps(projection, indent=2, sort_keys=True) + "\n")
    return 0


def run_behavioral(args) -> int:
    root = Path(args.output).resolve()
    root.mkdir(parents=True, exist_ok=True)
    scenario = _scenario_by_id(args.scenario)
    existing = (
        load_artifact_manifest(root)
        if (root / "manifest.json").is_file()
        else ()
    )
    if any(scenario["id"] in item.coverage for item in existing):
        raise UsageError("scenario already exists in this evidence run")
    repo = repository_root()
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    before = snapshot_rollouts(codex_home)
    command = collect_command(
        CommandSpec(
            scenario["id"],
            behavioral_argv(repo, scenario),
            600,
            "application/x-ndjson",
            scenario["prompt_path"].read_text(encoding="utf-8"),
        ),
        root,
    )
    new_paths = discover_new_rollouts(before, codex_home)
    runtime_dir = root / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for index, source in enumerate(new_paths, start=1):
        destination = runtime_dir / f"{scenario['id']}-{index:02d}.jsonl"
        if destination.exists():
            raise ValueError(f"runtime destination already exists: {destination.name}")
        shutil.copy2(source, destination)
        copied.append(destination)
    status = runtime_terminal_status(tuple(copied)) if copied else None
    trace = normalize_rollouts(tuple(copied)) if copied else _empty_trace()
    roots = tuple(
        item for item in trace.sessions.values() if item.parent_session_id is None
    )
    single_tree = (
        len(roots) == 1
        and not trace.normalization_errors
        and runtime_tree_is_reachable(trace)
        and all(
            item.terminal_status == "completed"
            for item in trace.sessions.values()
        )
    )
    completed = (
        command.exit_code == 0
        and not command.timed_out
        and status == "completed"
        and single_tree
    )
    runtime_version = roots[0].client_version if single_tree else None
    runtime_producer = (
        roots[0].originator if single_tree and roots[0].originator else "unknown"
    )
    coverage = frozenset({scenario["id"], *(('completed',) if completed else ())})
    command = replace(
        command,
        artifact_id=f"codex-cli:{scenario['id']}:stdout",
        coverage=coverage,
        producer_version=runtime_version,
    )
    runtime_artifacts = tuple(
        Artifact(
            artifact_id=f"codex-cli:{scenario['id']}:{index:02d}",
            probe_id=scenario["id"],
            media_type="application/x-ndjson",
            relative_path=path.relative_to(root).as_posix(),
            sha256=sha256_file(path),
            captured_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            source_kind="recorded_runtime_export",
            producer=runtime_producer,
            producer_version=runtime_version,
            argv=None,
            exit_code=command.exit_code,
            timed_out=command.timed_out,
            coverage=coverage,
        )
        for index, path in enumerate(copied, start=1)
    )
    _merge_manifest(root, (command,) + runtime_artifacts)
    return 0 if completed and runtime_artifacts else 3


def ingest_runtime(args) -> int:
    sources = tuple(Path(value).resolve() for value in args.input)
    root = Path(args.output).resolve()
    root.mkdir(parents=True, exist_ok=True)
    if any(not source.is_file() or source.suffix.lower() != ".jsonl" for source in sources):
        raise UsageError("every runtime import must be an existing JSONL file")
    if len(sources) != len(set(sources)):
        raise UsageError("runtime import paths must be unique")
    runtime_dir = root / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    planned: list[tuple[Path, Path, str]] = []
    for index, source in enumerate(sources, start=1):
        digest = sha256_file(source)
        destination = runtime_dir / f"import-{args.kind}-{index:02d}-{digest[:12]}.jsonl"
        if source == destination.resolve():
            raise UsageError("runtime import cannot overwrite its input")
        if destination.exists():
            raise UsageError("runtime import already exists")
        planned.append((source, destination, digest))
    copied: list[tuple[Path, str]] = []
    for source, destination, digest in planned:
        shutil.copy2(source, destination)
        copied.append((destination, digest))
    copied_paths = tuple(path for path, _ in copied)
    trace = normalize_rollouts(copied_paths)
    roots = tuple(
        item for item in trace.sessions.values() if item.parent_session_id is None
    )
    provenance_valid = _trace_matches_surface(trace, args.surface, args.version)
    producer = roots[0].originator if len(roots) == 1 and roots[0].originator else "unknown"
    producer_version = (
        roots[0].client_version
        if len(roots) == 1 and roots[0].client_version
        else None
    )
    observed = runtime_terminal_status(copied_paths)
    expected_status = (
        args.kind if args.kind in {"failed", "aborted"} else "completed"
    )
    coverage = (
        frozenset({args.kind})
        if provenance_valid
        and observed == expected_status
        and args.kind in {"failed", "aborted"}
        else frozenset({args.kind, "completed"})
        if provenance_valid
        and args.kind not in {"failed", "aborted"}
        and observed == "completed"
        else frozenset()
    )
    probe_id = (
        "full-tree-telemetry"
        if args.kind in {"failed", "aborted"}
        else args.kind
    )
    artifacts = tuple(
        Artifact(
            artifact_id=f"{args.surface}:telemetry-{args.kind}:{index:02d}:{digest[:12]}",
            probe_id=probe_id,
            media_type="application/x-ndjson",
            relative_path=destination.relative_to(root).as_posix(),
            sha256=sha256_file(destination),
            captured_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            source_kind="recorded_runtime_export",
            producer=producer,
            producer_version=producer_version,
            argv=None,
            exit_code=None,
            timed_out=False,
            coverage=coverage,
        )
        for index, (destination, digest) in enumerate(copied, start=1)
    )
    _merge_manifest(root, artifacts)
    return 0 if coverage else 3


def _runtime_paths(root: Path, artifacts: tuple[Artifact, ...], label: str | None = None) -> tuple[Path, ...]:
    selected = (
        item
        for item in artifacts
        if item.source_kind == "recorded_runtime_export"
        and (label is None or label in item.coverage)
    )
    return tuple((root / item.relative_path).resolve() for item in selected)


def _trace_matches_surface(
    trace: RuntimeTrace, surface: str, version: str
) -> bool:
    roots = tuple(
        item for item in trace.sessions.values() if item.parent_session_id is None
    )
    if not roots or version == "unknown":
        return False
    allowed = {
        "codex-cli": {("codex-tui", "cli")},
        "codex-desktop": {("Codex Desktop", "vscode")},
        "codex-ide-extension": {("codex_vscode", "vscode")},
    }
    for root in roots:
        matched = (root.originator, root.source_kind) in allowed.get(surface, set())
        if not matched or root.client_version != version:
            return False
    return True


def host_platform() -> str:
    system = platform.system().lower()
    machine = platform.machine().lower()
    machine = {"amd64": "x86_64", "x86-64": "x86_64"}.get(machine, machine)
    return f"{system}-{machine}"


def _trace_has_complete_usage(trace: RuntimeTrace) -> bool:
    sessions = tuple(trace.sessions.values())
    return (
        bool(sessions)
        and not trace.normalization_errors
        and not trace.usage_errors
        and runtime_tree_is_reachable(trace)
        and all(
            item.usage is not None
            and item.usage_finalized
            and item.terminal_status in {"completed", "failed", "aborted"}
            for item in sessions
        )
    )


def _canary_activation_observed(
    trace: RuntimeTrace, expected_sha256: str, activation_mode: str
) -> bool:
    roots = tuple(
        item for item in trace.sessions.values() if item.parent_session_id is None
    )
    if len(roots) != 1 or trace.normalization_errors:
        return False
    return any(
        item.get("session_id") == roots[0].session_id
        and item.get("skill_name") == "phase0-capability-canary"
        and item.get("definition_sha256") == expected_sha256
        and item.get("activation") == activation_mode
        for item in trace.skill_activations
    )


def _artifact_ids(artifacts: tuple[Artifact, ...], *labels: str) -> tuple[str, ...]:
    return tuple(sorted(
        item.artifact_id
        for item in artifacts
        if item.source_kind == "recorded_runtime_export"
        and (not labels or any(label in item.coverage for label in labels))
    ))


def _contracts(path: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("unsupported contract schema")
    probes = payload.get("probes", [])
    if any(item.get("parser_version") != 1 for item in probes):
        raise ValueError("unsupported parser version")
    result = {item["probe_id"]: item for item in probes}
    if len(result) != len(probes):
        raise ValueError("duplicate probe contract")
    definitions = payload.get("definitions", {})
    canary = definitions.get("phase0-capability-canary", {})
    if not re.fullmatch(r"[0-9a-f]{64}", str(canary.get("sha256", ""))):
        raise ValueError("canary definition hash is missing or malformed")
    return result, definitions


def _bind_and_enforce(
    result: ProbeResult,
    artifacts: tuple[Artifact, ...],
    artifact_ids: tuple[str, ...],
    contract: dict,
) -> ProbeResult:
    bound = tuple(item for item in artifacts if item.artifact_id in artifact_ids)
    coverage = frozenset(value for item in bound for value in item.coverage)
    admissible = bool(bound) and all(
        item.source_kind == contract["source_kind"]
        and item.media_type in contract["admissible_media_types"]
        for item in bound
    )
    required = frozenset(contract["required_coverage"])
    if result.assertion_id != contract["assertion_id"]:
        raise ValueError(f"assertion mismatch: {result.probe_id}")
    if not admissible or not required.issubset(coverage):
        return replace(
            result,
            state=ProbeState.UNKNOWN,
            artifact_ids=tuple(sorted(artifact_ids)),
            reason_code="contract_evidence_incomplete",
            detail="Admissible evidence or required coverage is incomplete.",
        )
    return replace(result, artifact_ids=tuple(sorted(artifact_ids)))


def build_evaluation_payload(args) -> dict:
    root = Path(args.evidence).resolve()
    output = (
        Path(args.output).resolve()
        if getattr(args, "output", None) is not None
        else None
    )
    artifacts = (
        load_artifact_manifest(root)
        if (root / "manifest.json").is_file()
        else ()
    )
    protected_inputs = {
        (root / item.relative_path).resolve() for item in artifacts
    } | {root / "manifest.json"}
    if output is not None and output in protected_inputs:
        raise UsageError("evaluation output cannot overwrite evidence")
    contracts_path = Path(args.contracts).resolve()
    contracts, definitions = _contracts(contracts_path)
    canary_sha256 = definitions["phase0-capability-canary"]["sha256"]
    if args.platform != host_platform():
        raise ValueError("declared platform does not match the probe host")
    version_artifact = next(
        (item for item in artifacts if item.probe_id == "client-version" and item.exit_code == 0),
        None,
    )
    if args.surface == "codex-cli" and version_artifact:
        version_text = (root / version_artifact.relative_path).read_text(encoding="utf-8")
        match = re.fullmatch(r"\s*codex-cli\s+(\S+)\s*", version_text)
        if not match or match.group(1) != args.version:
            raise ValueError("declared CLI version does not match runtime output")
    elif args.surface == "codex-cli" and args.version != "unknown":
        raise ValueError("declared CLI version requires client-version evidence")
    explicit_ids = _artifact_ids(artifacts, "explicit-skill")
    nested_ids = _artifact_ids(artifacts, "nested-agent")
    discovery_ids = _artifact_ids(
        artifacts, "discovery-positive", "discovery-negative"
    )
    telemetry_ids = _artifact_ids(artifacts)
    explicit_trace = (
        normalize_rollouts(_runtime_paths(root, artifacts, "explicit-skill"))
        if explicit_ids else _empty_trace()
    )
    nested_trace = (
        normalize_rollouts(_runtime_paths(root, artifacts, "nested-agent"))
        if nested_ids else _empty_trace()
    )
    if not _trace_matches_surface(explicit_trace, args.surface, args.version):
        explicit_trace = _empty_trace()
    if not _trace_matches_surface(nested_trace, args.surface, args.version):
        nested_trace = _empty_trace()
    coverage = frozenset(value for item in artifacts for value in item.coverage)
    explicit_results = {
        item.capability: item
        for item in evaluate_runtime(explicit_trace, coverage, canary_sha256)
    }
    nested_results = {
        item.capability: item
        for item in evaluate_runtime(nested_trace, coverage, canary_sha256)
    }
    bound_explicit = _bind_and_enforce(
        explicit_results[Capability.EXPLICIT_SKILL],
        artifacts,
        explicit_ids,
        contracts["explicit-skill"],
    )
    results = [
        bound_explicit,
        _bind_and_enforce(explicit_results[Capability.HIGH_GOVERNOR], artifacts, explicit_ids, contracts["high-governor"]),
        _bind_and_enforce(nested_results[Capability.NAMED_AGENT], artifacts, nested_ids, contracts["named-agent"]),
        _bind_and_enforce(nested_results[Capability.ULTRA_CHILD], artifacts, nested_ids, contracts["ultra-child"]),
        _bind_and_enforce(nested_results[Capability.NESTED_DELEGATION], artifacts, nested_ids, contracts["nested-delegation"]),
    ]
    discovery_traces = {
        label: normalize_rollouts(_runtime_paths(root, artifacts, label))
        for label in ("discovery-positive", "discovery-negative")
        if _runtime_paths(root, artifacts, label)
    }
    discovery_traces = {
        label: trace
        for label, trace in discovery_traces.items()
        if _trace_matches_surface(trace, args.surface, args.version)
    }
    activation_channel_proven = (
        bound_explicit.state is ProbeState.PASS
        and not explicit_trace.normalization_errors
    )
    discovery_complete = (
        set(discovery_traces) == {"discovery-positive", "discovery-negative"}
        and all(not trace.normalization_errors for trace in discovery_traces.values())
        and all(
            "completed" in item.coverage
            for item in artifacts
            if item.artifact_id in discovery_ids
        )
    )
    discovery = evaluate_discovery(
        labels={"discovery-positive": True, "discovery-negative": False}
        if activation_channel_proven and discovery_complete else {},
        activations={
            label: _canary_activation_observed(
                trace, canary_sha256, "automatic"
            )
            for label, trace in discovery_traces.items()
        }
        if activation_channel_proven and discovery_complete else {},
    )
    results.append(_bind_and_enforce(
        discovery, artifacts, discovery_ids, contracts["automatic-discovery"]
    ))
    all_runtime = _runtime_paths(root, artifacts)
    telemetry_trace = normalize_rollouts(all_runtime) if all_runtime else _empty_trace()
    if not _trace_matches_surface(telemetry_trace, args.surface, args.version):
        telemetry_trace = _empty_trace()
    if (
        args.surface != "codex-cli"
        and args.version != "unknown"
        and not telemetry_trace.sessions
    ):
        raise ValueError(
            "declared surface version requires matching runtime-native evidence"
        )
    validated_telemetry_coverage = set()
    for label in ("completed", "failed", "aborted"):
        paths = _runtime_paths(root, artifacts, label)
        trace = normalize_rollouts(paths) if paths else _empty_trace()
        if (
            _trace_matches_surface(trace, args.surface, args.version)
            and _trace_has_complete_usage(trace)
        ):
            validated_telemetry_coverage.add(label)
    telemetry = next(
        item
        for item in evaluate_runtime(
            telemetry_trace,
            frozenset(validated_telemetry_coverage),
            canary_sha256,
        )
        if item.capability is Capability.TELEMETRY
    )
    results.append(_bind_and_enforce(
        telemetry, artifacts, telemetry_ids, contracts["full-tree-telemetry"]
    ))
    surface = SurfaceIdentity(
        args.surface, args.version, args.platform, "unknown"
    )
    availability = {"catalog": {"state": "unknown"}, "features": {"state": "unknown"}}
    for artifact in artifacts:
        path = root / artifact.relative_path
        if artifact.probe_id in {"models-online", "models-bundled"} and artifact.exit_code == 0:
            try:
                availability["catalog"] = evaluate_catalog(
                    json.loads(path.read_text(encoding="utf-8"))
                )
            except json.JSONDecodeError:
                availability["catalog"] = {
                    "state": "unknown", "reason_code": "catalog_malformed"
                }
            if artifact.probe_id == "models-online":
                break
    feature = next((item for item in artifacts if item.probe_id == "features" and item.exit_code == 0), None)
    if feature:
        availability["features"] = evaluate_features(
            (root / feature.relative_path).read_text(encoding="utf-8")
        )
    catalog_artifact = next(
        (item for item in artifacts if item.probe_id == "models-online" and item.exit_code == 0),
        None,
    ) or next(
        (item for item in artifacts if item.probe_id == "models-bundled" and item.exit_code == 0),
        None,
    )
    if catalog_artifact:
        availability["catalog_evidence"] = {
            "artifact_id": catalog_artifact.artifact_id,
            "sha256": catalog_artifact.sha256,
            "captured_at": catalog_artifact.captured_at,
            "producer": catalog_artifact.producer,
            "producer_version": catalog_artifact.producer_version,
        }
    row = CapabilityRow.from_results(
        surface, tuple(results), availability=availability
    )
    payload = {
        "schema_version": 1,
        "evidence_root": root.as_posix(),
        "contracts_sha256": sha256_file(contracts_path),
        "surface": surface.to_dict(),
        "row": row.to_dict(),
        "results": [item.to_dict() for item in results],
        "availability": availability,
        "artifacts": [item.to_dict() for item in artifacts],
    }
    return payload


def evaluate_evidence(args) -> int:
    payload = build_evaluation_payload(args)
    output = Path(args.output).resolve()
    _atomic_write(output, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return 0


def render_results(args) -> int:
    input_paths = {Path(value).resolve() for value in args.results}
    output_paths = {Path(args.json).resolve(), Path(args.markdown).resolve()}
    if len(output_paths) != 2 or input_paths & output_paths:
        raise UsageError("render outputs must be distinct and cannot overwrite inputs")
    rows: list[CapabilityRow] = []
    results: list[ProbeResult] = []
    artifacts: list[Artifact] = []
    contracts_path = Path(args.contracts).resolve()
    contracts_sha256 = sha256_file(contracts_path)
    for result_path in sorted(input_paths):
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        if payload.get("schema_version") != 1:
            raise ValueError("unsupported result schema")
        if payload.get("contracts_sha256") != contracts_sha256:
            raise ValueError("result contract hash does not match render contract")
        surface = SurfaceIdentity.from_dict(payload["surface"])
        recomputed = build_evaluation_payload(
            argparse.Namespace(
                contracts=str(contracts_path),
                surface=surface.surface,
                version=surface.version,
                platform=surface.platform,
                evidence=payload["evidence_root"],
                output=None,
            )
        )
        if payload != recomputed:
            raise ValueError("stored result does not match recomputed evidence")
        root = Path(recomputed["evidence_root"]).resolve()
        verified = load_artifact_manifest(root) if (root / "manifest.json").is_file() else ()
        row = CapabilityRow.from_dict(recomputed["row"])
        bundle_results = tuple(
            ProbeResult.from_dict(item) for item in recomputed["results"]
        )
        if row.surface != surface or row != CapabilityRow.from_results(
            surface, bundle_results, availability=row.availability
        ):
            raise ValueError("result row does not match probe results")
        rows.append(row)
        results.extend(bundle_results)
        artifacts.extend(verified)
    artifact_ids = [item.artifact_id for item in artifacts]
    if len(artifact_ids) != len(set(artifact_ids)):
        raise ValueError("artifact ids collide across surfaces")
    _atomic_write(Path(args.json), render_matrix_json(tuple(rows), tuple(results), tuple(artifacts)))
    _atomic_write(Path(args.markdown), render_matrix_markdown(tuple(rows), tuple(results)))
    return 0
```

`ingest_runtime` accepts repeatable `--input` paths, then copies and hashes the complete candidate tree before inspecting it. It derives artifact producer and producer version from the normalized root `session_meta` and applies no coverage when the declared `--surface` or `--version` disagrees. For `explicit-skill`, either discovery fixture, or `nested-agent`, it adds the scenario plus `completed` only when every imported file completes. For requested `failed` or `aborted` coverage, it adds the lifecycle label only when `runtime_terminal_status()` returns the same value. A missing or conflicting status or provenance retains the raw ignored artifacts with empty coverage, returns exit 3, and cannot contribute to a passing result. The terminal event is runtime evidence; `--kind` only associates an operator-controlled fixture label and never proves identity, effort, activation, or lifecycle by itself.

The handlers above use `Path.resolve()`, reject output paths that alias an input, create only requested output parents, and use atomic `Path.replace()` from a sibling temporary file for JSON/Markdown/manifest publication. Do not catch `KeyboardInterrupt`; an operator abort must remain distinguishable from a controlled aborted-runtime export.

- [ ] **Step 6: Add `__main__.py`**

```python
# capability_probe/__main__.py
from .cli import main

raise SystemExit(main())
```

- [ ] **Step 7: Run CLI tests and the full deterministic suite**

Run: `python -m unittest tests.test_cli -v`

Expected: 8 tests pass.

Run: `python -m unittest discover -s tests -v`

Expected: `Ran 39 tests` followed by `OK`, without a `codex exec` process.

- [ ] **Step 8: Verify the three probe CLI commits**

Run: `git log -3 --oneline`

Expected: the collection, ingestion/evaluation, and publication commits listed after Step 2 appear in order. If implementation was squashed during an explicitly approved integration workflow, record the one replacement commit in the execution notes rather than creating empty commits.

---

### Task 8: Execute Phase 0 and Publish the Capability Matrix

**Files:**
- Create: `capabilities/published/v1/capability-matrix.json`
- Create: `capabilities/published/v1/capability-matrix.md`
- Create: `docs/capabilities/launch/codex-cli.md`
- Create: `docs/capabilities/launch/desktop.md`
- Create: `docs/capabilities/launch/ide-extension.md`
- Modify: `docs/superpowers/specs/2026-07-12-adaptive-engineering-orchestrator-design.md`

**Interfaces:**
- Consumes: The complete Phase 0 probe tool and real runtime artifacts.
- Produces: Versioned feature flags, route gates, evidence hashes, surface launch guidance, and the evidence gate for Phase 1 planning.

- [ ] **Step 1: Run all deterministic verification**

Run: `python -m unittest discover -s tests -v`

Expected: `Ran 39 tests` followed by `OK`, and no model task starts.

Run: `git diff --check`

Expected: no output.

- [ ] **Step 2: Collect static CLI evidence**

```powershell
python -m capability_probe collect-static --surface codex-cli --output artifacts/capability-probe/codex-cli-0.144.0
```

Expected artifacts include `client-version`, bundled and online catalogs, features, doctor output or timeout metadata, and prompt-input captures. A timeout yields `unknown` for that probe and does not invalidate unrelated evidence.

- [ ] **Step 3: Run completed-case behavioral probes with explicit usage confirmation**

```powershell
python -m capability_probe run-behavioral --scenario explicit-skill --confirm-usage --output artifacts/capability-probe/codex-cli-0.144.0
python -m capability_probe run-behavioral --scenario discovery-positive --confirm-usage --output artifacts/capability-probe/codex-cli-0.144.0
python -m capability_probe run-behavioral --scenario discovery-negative --confirm-usage --output artifacts/capability-probe/codex-cli-0.144.0
python -m capability_probe run-behavioral --scenario nested-agent --confirm-usage --output artifacts/capability-probe/codex-cli-0.144.0
```

Expected: each command captures stdout JSONL and newly created rollout JSONL. Capacity failure, missing activation metadata, missing named role, or missing depth-two evidence remains an explicit fail or unknown according to contract completeness; do not reinterpret canary prose as a pass.

- [ ] **Step 4: Import failure and abort telemetry only when runtime exports exist**

If runtime-produced controlled failure and abort exports exist at the designated import paths, ingest them with:

```powershell
python -m capability_probe ingest-runtime --surface codex-cli --version 0.144.0 --kind failed --input artifacts/capability-probe/import/failed.jsonl --output artifacts/capability-probe/codex-cli-0.144.0
python -m capability_probe ingest-runtime --surface codex-cli --version 0.144.0 --kind aborted --input artifacts/capability-probe/import/aborted.jsonl --output artifacts/capability-probe/codex-cli-0.144.0
```

When either export does not exist, do not manufacture one and do not intentionally trigger an external side effect. The telemetry capability remains `unknown` because required `failed` and `aborted` coverage is incomplete.

- [ ] **Step 5: Evaluate the CLI row**

```powershell
python -m capability_probe evaluate --contracts capabilities/contracts/v1/probes.json --surface codex-cli --version 0.144.0 --platform windows-x86_64 --evidence artifacts/capability-probe/codex-cli-0.144.0 --output artifacts/capability-probe/codex-cli-0.144.0/cli-results.json
```

Expected: every capability is `pass`, `fail`, or `unknown`; only passed prerequisites enable route gates; routing quality and efficiency remain `not_run`; `fully_validated` remains `false`.

- [ ] **Step 6: Evaluate Desktop and IDE as independent surfaces**

For each Desktop or IDE fixture actually run, copy the native rollout JSONL files created for that surface from `$CODEX_HOME/sessions` immediately after the controlled run. Do not ingest transcript exports, screenshots, assistant prose, or hand-authored JSONL. Import the whole root/descendant tree with the matching scenario label, for example:

```powershell
python -m capability_probe ingest-runtime --surface codex-desktop --version 0.144.0-alpha.4 --kind explicit-skill --input artifacts/capability-probe/import/desktop-explicit-root.jsonl --output artifacts/capability-probe/desktop-0.144.0-alpha.4
python -m capability_probe ingest-runtime --surface codex-desktop --version 0.144.0-alpha.4 --kind nested-agent --input artifacts/capability-probe/import/desktop-nested-root.jsonl --input artifacts/capability-probe/import/desktop-nested-mission.jsonl --input artifacts/capability-probe/import/desktop-nested-leaf.jsonl --output artifacts/capability-probe/desktop-0.144.0-alpha.4
```

The evaluator accepts a surface pass only when root `session_meta` contains the exact versioned originator/source pair registered in `_trace_matches_surface`, the runtime client version equals the row version, the host platform matches locally observed `platform.system()`/`platform.machine()`, and all capability-specific assertions pass. Entitlement remains `unknown` until a runtime-native, privacy-safe field and parser are pre-registered; an operator label is never entitlement evidence.

When those Desktop imports exist, evaluate them with:

```powershell
python -m capability_probe evaluate --contracts capabilities/contracts/v1/probes.json --surface codex-desktop --version 0.144.0-alpha.4 --platform windows-x86_64 --evidence artifacts/capability-probe/desktop-0.144.0-alpha.4 --output artifacts/capability-probe/desktop-results.json
```

If native rollout files are unavailable, create empty evidence directories and evaluate the surfaces independently:

```powershell
New-Item -ItemType Directory -Force artifacts/capability-probe/desktop-unprobed | Out-Null
New-Item -ItemType Directory -Force artifacts/capability-probe/ide-unprobed | Out-Null
python -m capability_probe evaluate --contracts capabilities/contracts/v1/probes.json --surface codex-desktop --version unknown --platform windows-x86_64 --evidence artifacts/capability-probe/desktop-unprobed --output artifacts/capability-probe/desktop-results.json
python -m capability_probe evaluate --contracts capabilities/contracts/v1/probes.json --surface codex-ide-extension --version unknown --platform windows-x86_64 --evidence artifacts/capability-probe/ide-unprobed --output artifacts/capability-probe/ide-results.json
```

Expected: unproven flags are `unknown` and route gates are false. Never copy CLI passes into another surface.

- [ ] **Step 7: Render all surface rows**

```powershell
python -m capability_probe render --contracts capabilities/contracts/v1/probes.json --results artifacts/capability-probe/codex-cli-0.144.0/cli-results.json --results artifacts/capability-probe/desktop-results.json --results artifacts/capability-probe/ide-results.json --json capabilities/published/v1/capability-matrix.json --markdown capabilities/published/v1/capability-matrix.md
```

Expected: the published files contain three independent surface rows; routing quality and efficiency remain `not_run`; `fully_validated` remains `false`.

- [ ] **Step 8: Write exact launch guidance from the matrix**

`docs/capabilities/launch/codex-cli.md`, `desktop.md`, and `ide-extension.md` must each state:

- The tested surface and version.
- Which feature flags passed, failed, or remain unknown.
- Whether the High governor and Ultra mission routes are enabled.
- The explicit `$orchestrating-engineering-work` fallback that Phase 1 will implement.
- That automatic discovery rates are measurements, not guarantees.
- That no model-specific or efficiency claim is permitted when the corresponding flag is unknown.

For `codex-cli.md`, include this PowerShell launch candidate exactly, but label it **Ultra-capable validated** only when the same CLI version/platform row has `ultra_mission_enabled=true` (which requires explicit skill, High governor, named agent, Ultra child, and exact depth-two topology to pass):

```powershell
codex -m gpt-5.6-sol -c 'model_reasoning_effort="high"' -c 'features.multi_agent=true' -c 'agents.max_depth=2' -c 'agents.max_threads=6'
```

Whenever `validated_governor_enabled=true` but `ultra_mission_enabled=false`, publish only the depth-one High candidate and keep the Ultra route disabled:

```powershell
codex -m gpt-5.6-sol -c 'model_reasoning_effort="high"' -c 'features.multi_agent=true' -c 'agents.max_depth=1' -c 'agents.max_threads=6'
```

The guide must immediately pair either candidate with the exact `run-behavioral` and `evaluate` commands from Steps 3 and 5 as the runtime verification procedure. Configuration is a requested profile; the resulting rollout evidence is what validates the active profile.

For Desktop and IDE, record the exact tested UI/profile procedure only if it was actually exercised and backed by that surface's runtime export. If no machine-readable surface-specific evidence exists, say `No validated launch procedure for this surface/version`, set both route gates false, and give the advisory fallback: explicitly invoke `$orchestrating-engineering-work`, disclose `governor profile unverified`, and do not make High/Ultra identity claims.

- [ ] **Step 9: Record Phase 0 outcome in the design spec**

Add a dated `Phase 0 evidence status` subsection to the design spec linking the two published matrix files. State only the observed flags and gates, and note that the evidence commit is the commit containing that subsection. Keep Phases 1-3 unimplemented.

- [ ] **Step 10: Run final verification**

Run: `python -m unittest discover -s tests -v`

Expected: `Ran 39 tests` followed by `OK`.

Run: `python -m capability_probe evaluate --contracts capabilities/contracts/v1/probes.json --surface codex-cli --version 0.144.0 --platform windows-x86_64 --evidence artifacts/capability-probe/codex-cli-0.144.0 --output artifacts/capability-probe/final-results.json`

Expected: exit 0; no capability passes without admissible evidence.

Run: `git diff --check`

Expected: no output.

Run: `git status --short`

Expected: only the intended source, tests, contracts, published matrices, launch guides, and spec update are changed; ignored raw artifacts do not appear.

- [ ] **Step 11: Request adversarial review of the Phase 0 implementation and evidence claims**

The reviewer must inspect the implementation, synthetic tests, real evidence hashes, matrix, and raw-to-public projection boundary. Critical or Important findings block Phase 1 planning.

- [ ] **Step 12: Commit the Phase 0 evidence gate**

```powershell
git add capabilities/published/v1 docs/capabilities/launch docs/superpowers/specs/2026-07-12-adaptive-engineering-orchestrator-design.md
git commit -m "test: publish Codex capability matrix"
```

---

## Phase 0 Completion Gate

Phase 0 is complete when the probe implementation and deterministic tests pass, raw artifacts remain ignored, the published matrix contains no unsupported passes, and the adversarial review has no unresolved Critical or Important findings.

Phase 1 planning may use only capability flags marked `pass`. `fail` and `unknown` both disable the affected validated route. A completed Phase 0 with unknown flags is a valid evidence result; it is not permission to assume the missing capability.

## Requirement Traceability

| Approved Phase 0 requirement | Implemented and verified by |
|---|---|
| Explicit skill activation from runtime evidence | Tasks 3, 4, 6, 7, and 8 |
| Measured positive/negative automatic discovery | Tasks 4, 5, 6, 7, and 8 |
| Verified Sol High parent identity and effort | Tasks 3, 4, 7, and 8 |
| Verified named agent and Ultra child identity | Tasks 3, 4, 6, 7, and 8 |
| Verified depth-two delegation | Tasks 3, 4, 6, 7, and 8 |
| Completed, failed, and aborted full-tree telemetry | Tasks 3, 4, 6, 7, and 8; incomplete lifecycle coverage remains unknown |
| Independent CLI, Desktop, and IDE rows | Tasks 5, 7, and 8; passes are never copied across surfaces |
| Ignored raw evidence and whitelisted public projections | Tasks 1, 2, 3, 5, 7, and 8 |
| Validated High launch/profile procedure | Task 8, conditional on surface-specific runtime passes |
| No normal-invocation benchmark overhead | Global constraints and Task 8; routing-quality and efficiency evaluation remain manual and `not_run` |
| Proportional code testing | Global constraints and each task's decision-bearing tests; behavioral/token-consuming probes stay outside the unit suite |
