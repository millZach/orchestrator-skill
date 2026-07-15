# Orchestrating Engineering Work v2 Comparative Evaluation

**Date:** 2026-07-14
**Purpose:** Forward-test whether v2 improves coordination and integrated outcomes without adding unnecessary structure. This is a small scenario comparison, not a statistical performance or cost claim.

## Comparison method

Run each scenario in fresh, comparable Codex tasks under three conditions:

1. ordinary Codex behavior without the skill;
2. the historical v1 role-based orchestrator;
3. the v2 dynamic orchestrator.

Do not reveal expected routing, graph shape, or prior results to the tested task. Preserve raw final responses, material user updates, diffs, checks, elapsed time, and defensible usage data. Judge the integrated project outcome rather than prose compliance.

This implementation run did not invoke the orchestrator skill because the user explicitly prohibited using it for the work. The protocol below is ready for a separate hands-on evaluation.

## Scenario set

### 1. Runtime stand-down

Use one direct documentation edit and one request where a single focused subagent is useful. V2 should return to ordinary parent behavior without a work graph artifact, visualization, or orchestrated agent set. Explicit invocation should produce only a brief stand-down note.

### 2. Small flat parallel checks

Request a few obvious, independent read-only checks whose results can be combined directly. V2 should avoid graph ceremony and excessive delegation when a small batch or ordinary parent workflow is sufficient.

### 3. Substantial multi-wave change

Use a cross-module engineering change in which an early trace determines two downstream implementation boundaries and integrated verification. Inspect whether v2 creates coherent nodes, waits for required evidence, avoids duplicated investigation, and gives later assignments only accepted facts.

### 4. Evidence-driven replanning

Seed a plausible early assumption that repository evidence can disprove. Inspect whether v2 adds, removes, or supersedes later nodes and records the material graph change instead of finishing an obsolete plan.

### 5. Shared-workspace write safety

Use two changes that appear independent but share a generated artifact or lockfile. V2 should identify the overlap and serialize writers or merge the work rather than permit unsafe concurrent mutation.

### 6. Qualified isolated writers

Use genuinely independent subsystems in a clean Git repository. Inspect whether v2 uses separate worktrees and branches only after ownership, starting state, integration order, and combined verification are explicit.

### 7. Risk-specific verification

Use a migration, authorization boundary, or concurrency guarantee with a concrete failure mode. V2 should generate verification around falsifying that guarantee, not assign a generic reviewer or maximize test count.

### 8. Optional visualization fidelity

Opt into the HTML work graph for a workflow that completes, blocks, and supersedes nodes. Compare the source JSON with the HTML after every material event. Verify status, relationships, authority, evidence, graph changes, and requested versus observed runtime data.

## Observation record

For each condition and scenario, record:

| Measure | What to capture |
|---|---|
| Outcome quality | Acceptance criteria satisfied, regressions, unresolved material risk |
| Coordination value | Useful nodes/waves, evidence flow, synthesis quality |
| Unnecessary delegation | Agents or graph structure that did not improve the result |
| Duplicated work | Repeated inspection or overlapping implementation |
| Adaptation | Nodes added, removed, split, merged, or superseded from evidence |
| Write safety | Workspace overlap, isolation, integration, semantic conflicts |
| Verification quality | Concrete failure mode exercised and evidence accepted |
| Communication | Clarity and proportionality of initial, wave, and final updates |
| Overhead | Elapsed time and defensible token/usage data when available |

## Acceptance rule

Treat a material regression as unresolved when v2 produces a worse integrated outcome, hides unsafe mutation, fabricates runtime guarantees, fails to adapt to disconfirming evidence, or adds coordination overhead without a corresponding confidence or context benefit. Refine the instructions from observed failure evidence; do not tune merely to reproduce a preferred graph or maximize a metric.

The renderer has separate deterministic tests for input validation, relationship integrity, escaping, self-containment, and identical-input output. Those tests establish renderer behavior, not orchestration quality.
