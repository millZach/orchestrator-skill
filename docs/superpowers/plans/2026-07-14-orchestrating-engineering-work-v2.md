# Orchestrating Engineering Work v2 Implementation Plan

**Goal:** Replace the v1 role-and-model router with a lightweight, task-first orchestration skill that uses parent-owned work graphs, dynamic assignments, adaptive waves, safe mutation rules, risk-specific verification, and an optional deterministic HTML graph renderer.

**Source:** [`../specs/2026-07-14-orchestrating-engineering-work-v2-design.md`](../specs/2026-07-14-orchestrating-engineering-work-v2-design.md)

## Scope and decisions

- Keep the skill instruction-first and executor-independent.
- Remove the six named custom-agent profiles and project runtime settings so v1 cannot remain an active alternate route.
- Keep normal work graphs in conversation and plan state; create files only for explicit visualization or export.
- Put variable coordination judgment in concise Markdown instructions and fragile rendering behavior in a deterministic standard-library Python script.
- Do not install or remove personal agent/config files as part of repository implementation. Document the compare-before-change migration instead.
- Do not invoke the skill while implementing it, in accordance with the user request.

## Implementation tasks

### 1. Replace the governing skill

- Rewrite `SKILL.md` around the discovery gate, runtime gate, parent-owned graph, adaptive waves, flat topology, evidence inspection, and proportional reporting.
- Replace v1 routing references with focused references for dynamic delegation, verification and authority, and advanced routes.
- Regenerate `agents/openai.yaml` so UI metadata matches v2 activation behavior.

### 2. Remove the v1 active route

- Delete `.codex/config.toml` and the six `.codex/agents/*.toml` profiles.
- Remove all active instructions that claim named models, reasoning levels, sandbox modes, or depth-two delegation.
- Update installation guidance to explain safe migration from existing personal v1 files without silently changing them.

### 3. Add optional graph visualization

- Add a deterministic, dependency-free renderer under the skill's `scripts/` directory.
- Validate graph structure and relationships before rendering.
- Escape all user-controlled content, use no network dependencies, and render status, dependencies, authority, evidence, checks, graph changes, and runtime intent/observations without conflating them.
- Add focused renderer tests for determinism, escaping, graph integrity, and failure behavior.

### 4. Refresh project documentation and evaluation

- Rewrite the README for the v2 workflow and package layout.
- Add a lightweight comparative evaluation protocol covering stand-down behavior, graph evolution, write safety, targeted verification, visualization fidelity, and outcome quality.
- Preserve v1 designs, plans, and evaluation records as historical evidence.

### 5. Validate and publish

- Run the official skill validator.
- Run renderer unit tests and representative CLI renders.
- Parse YAML/TOML-sensitive files where applicable, check links and stale v1 claims, run `git diff --check`, and inspect the complete diff.
- Commit the scoped implementation, push `codex/orchestrator-skill-v2`, and open a draft pull request against `master`.

## Acceptance checks

- Direct and one-subagent requests are negative triggers in metadata and can stand down without artifacts.
- Dynamic work-node assignments replace named roles and model-tier routing.
- The parent owns all spawning, decisions, integration, verification, and user communication.
- Native instructions distinguish requested capabilities from observed runtime evidence.
- Shared-workspace writers serialize; isolated parallel writers require explicit worktree ownership and parent integration.
- Verification is optional and shaped around concrete risks.
- The renderer is deterministic, safe, self-contained, and opt-in.
- The package remains small, progressively disclosed, and free of a workflow engine or persistent task store.
