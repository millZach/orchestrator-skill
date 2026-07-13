# Orchestrating Engineering Work v1 Design

**Date:** 2026-07-12

**Status:** User-approved first pass implemented and installed for refinement

**Skill name:** `orchestrating-engineering-work`

## Outcome

Create a usable first-pass personal Codex skill that applies the routing and delegation concept already developed in the adaptive orchestrator design. The first release is a working prototype to exercise, observe, and refine. It is not a production-hardened routing system and does not need exhaustive capability proof before it can be tried.

The Phase 0 capability harness remains preserved in Git as potentially useful future work, but it is not merged into, invoked by, or required by this skill.

## Core behavior retained from the original design

The first pass retains the decisions that directly affect day-to-day behavior:

- A Sol High session governor owns requirements, permissions, routing, user communication, and final acceptance.
- Work goes to the lowest-cost model and reasoning level likely to satisfy the task, with borderline quality decisions escalating upward.
- Sol Ultra is reserved for missions with at least two genuinely independent workstreams and a consequential synthesis requirement. Size, vagueness, or convenience alone does not qualify.
- Every Ultra invocation receives a short user-visible justification and a bounded mission.
- Delegated assignments state their objective, scope, authority, acceptance criteria, escalation conditions, and proportional verification.
- Read-only investigation and review may run in parallel; workspace-writing assignments are serialized in v1.
- Protected architectural, security, persistence, destructive, and scope-expanding decisions remain with the user.
- Testing is risk-proportionate. The system verifies critical behavior without adding tests for trivial language, framework, or wiring guarantees.
- If a preferred model or named agent is unavailable, the governor uses the best reasonable fallback and discloses the limitation instead of blocking all work.

## Deliverables

The repository will contain an installable skill package centered on `SKILL.md`, concise references loaded only when relevant, the six custom-agent definitions from the approved concept, and short installation notes.

The skill package will contain:

- `SKILL.md`: trigger guidance and the compact governing workflow.
- A routing reference: Luna, Terra, High, Max/Extra High, and Ultra eligibility and fallback rules.
- A delegation reference: work contracts, authority boundaries, write serialization, budgets, and escalation.
- A verification reference: testing tiers, review selection, and examples of valuable versus wasteful tests.

The custom-agent set will contain:

- `mission-orchestrator`: Sol Ultra; decomposes and integrates qualified parallel missions.
- `senior-engineer`: Sol High; handles difficult implementation, debugging, and integration.
- `independent-reviewer`: Sol High, read-only; reviews correctness and material risk.
- `repository-explorer`: Terra, read-only; maps repositories and gathers evidence.
- `general-implementer`: Terra; performs routine implementation and focused verification.
- `batch-worker`: Luna; performs deterministic repetitive work.

The exact metadata and configuration filenames will follow the currently installed Codex skill and custom-agent conventions. The repository copy is authoritative during development; installation into the user's Codex home occurs only after structural validation.

## Runtime flow

1. Decide whether the request is substantial enough for orchestration. Handle small tasks directly when delegation would cost more than the work.
2. Inspect only enough context to identify risk, ambiguity, reversibility, and meaningful work boundaries.
3. Select the lowest sufficient route, leaning upward when quality is materially uncertain.
4. Apply the full Ultra eligibility check before any Ultra mission. If it does not pass, use High, Max, or bounded High/Terra specialists.
5. Give each delegated worker a bounded work contract and verification tier.
6. Run independent read-only work in parallel where useful and serialize writers.
7. Reclassify when discoveries change the risk or architecture.
8. Verify in proportion to the actual change, obtain independent review when warranted, and report the route and evidence concisely.

The skill does not run a benchmark, create a persistent audit log, or call a capability probe during normal use.

## First-pass validation

Validation is intentionally lightweight and behavior-focused:

- Run the standard skill structure validator.
- Parse or load every custom-agent definition using the supported local mechanism.
- Explicitly invoke the skill in a fresh task to confirm it loads and follows its workflow.
- Exercise a compact routing set covering: direct/no delegation, Luna, Terra, High, Max/Extra High, qualified Ultra, an Ultra "easy button" rejection, and low-value versus critical testing choices.
- Record observed misroutes or unclear instructions and revise the skill directly.

The first pass will not build another automated evaluation framework. It will not add unit tests for prose-only policies or attempt exhaustive platform, filesystem, telemetry, entitlement, trigger, or failure permutations.

After routing behavior is coherent, a separate small comparison may run a few representative tasks under adaptive, all-High, and all-Ultra strategies. It can record observable quality, tokens, time, and escalation decisions. This is an engineering trial for refinement, not a statistically powered release claim.

## Explicitly deferred

- The Phase 0 capability CLI, capability matrix, secure evidence ingestion, and runtime-log normalization.
- Statistical power analysis, sealed holdouts, clustered bootstrap analysis, and production validation claims.
- Automatic billing or model-weight conversion.
- Persistent telemetry, dashboards, scheduled benchmarks, or runtime audit journals.
- Parallel workspace writers, recursive uncontrolled fan-out, additional specialist roles, or a plugin wrapper.
- Production-grade testing for every malformed configuration, platform variation, race condition, or unavailable service.

Deferred work may be reconsidered only after use of the first-pass skill demonstrates a concrete need.

## Archive disposition

- Preserve the completed Phase 0 implementation and history on an archive branch.
- Do not merge the Phase 0 Python package or its test suite into the first-pass skill branch.
- Retain the original adaptive orchestrator design as long-term source material.
- Mark the Phase 0 implementation plan as archived and point active work to this v1 design.

## Acceptance criteria

The first pass is ready for hands-on testing when:

- Codex recognizes the skill through explicit invocation.
- All six custom-agent definitions are structurally valid and available to the skill.
- The skill makes a reasonable distinction among direct, Luna, Terra, High, Max, and Ultra routes in the compact routing set.
- Ultra requires meaningful parallel work and synthesis, publishes its justification, and remains bounded.
- Delegated coding work receives a proportional verification tier, with trivial tests discouraged and critical assurance preserved.
- Fallback behavior is honest when a preferred profile is unavailable.
- Normal invocation has no dependency on the archived Phase 0 harness or an evaluation run.
- The implementation remains small enough to read and revise without specialized tooling.
