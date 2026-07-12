# Adaptive Engineering Orchestrator Design

**Date:** 2026-07-12  
**Status:** Approved design  
**Working skill name:** `orchestrating-engineering-work`

## Purpose

Create a global personal Codex skill that routes substantial software-engineering work to the lowest-cost model and reasoning level that can reliably satisfy the task, while escalating conservatively when quality is at risk.

The system must use GPT-5.6 models for the work they are designed to perform. Sol High governs the session, Sol Ultra orchestrates qualified parallel missions, Sol High specialists handle difficult engineering and review, Terra performs routine work and exploration, and Luna performs deterministic batch work.

The system is successful only if a separate manual evaluation demonstrates that adaptive routing preserves quality while using less model-weighted usage than running every task through Sol High or Sol Ultra.

## Goals

- Make model and reasoning selection automatic for substantial engineering work.
- Keep user requirements, permissions, and final accountability in a Sol High governor.
- Let Sol Ultra genuinely orchestrate complex, divisible missions without making Ultra the default for every task.
- Bias borderline decisions toward quality while requiring evidence before invoking Ultra.
- Prevent lower-tier agents from changing architecture or expanding authority silently.
- Require critical tests and QA while avoiding low-value test volume.
- Make every Ultra invocation visible with a concise justification.
- Support unrelated repositories through a global core with project-local overrides.
- Prove routing quality and efficiency through a manually invoked regression benchmark.

## Non-goals

- Do not run the full benchmark during normal skill use.
- Do not invoke Ultra merely because a task is large, vague, or labor-intensive.
- Do not maximize test count, line coverage, agent count, or parallelism.
- Do not add a persistent runtime audit journal by default.
- Do not allow recursive, uncontrolled agent fan-out.
- Do not replace project-specific `AGENTS.md` instructions or `.codex` policy.
- Do not ship a large roster of narrowly specialized agents in the first version.
- Do not claim cost savings when the runtime does not expose defensible weighting data.

## Verified Codex capabilities and constraints

The design relies on current Codex behavior documented in:

- [Models](https://learn.chatgpt.com/docs/models): Sol, Terra, and Luna selection; reasoning levels; Max for deep single-task reasoning; Ultra for work that benefits from subagents.
- [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents): skill-triggered delegation, custom agent files, per-agent model and reasoning configuration, agent depth, and thread limits.

Custom agents can live under `~/.codex/agents/`, and a personal skill can live under `~/.codex/skills/`. Custom agents can pin `model`, `model_reasoning_effort`, instructions, and sandbox settings. Project-scoped configuration and instructions may override the global defaults.

The design does not depend on changing an already-running parent thread from High to Ultra. The High governor delegates an Ultra-qualified work package to the configured Ultra mission orchestrator.

## Architecture

### Two-layer orchestration

The design separates session governance from complex mission orchestration.

**Sol High governor**

- Receives and interprets the user's request.
- Reads project instructions and preserves the authoritative requirements.
- Classifies work and selects the route.
- Owns permissions, approval boundaries, user communication, and final acceptance.
- Invokes specialists directly for ordinary work.
- Publishes the justification before invoking Ultra.
- Receives Ultra's integrated result and returns control to the user-facing workflow.

**Sol Ultra mission orchestrator**

- Owns only a qualified complex work package.
- Decomposes the mission into meaningful parallel investigations or workstreams.
- Delegates bounded work to specialists.
- Reconciles competing results and returns an integrated design, plan, diagnosis, or milestone review.
- Does not retain permanent control of the session.
- Does not approve protected changes on the user's behalf.

This gives Ultra real orchestration responsibility where parallel reasoning adds value while keeping routine work out of Ultra.

### Initial agent roster

| Agent | Model and effort | Default authority | Responsibility |
|---|---|---|---|
| Session governor | GPT-5.6 Sol High | Parent session | Routing, permissions, synthesis, user interaction, and final acceptance |
| `mission-orchestrator` | GPT-5.6 Sol Ultra | Delegated mission; may spawn bounded children | Complex parallel decomposition and integration |
| `senior-engineer` | GPT-5.6 Sol High | Workspace write within contract | Difficult implementation, debugging, migrations, and integration |
| `independent-reviewer` | GPT-5.6 Sol High | Read-only | Correctness, architecture, security, regression, and test review |
| `repository-explorer` | GPT-5.6 Terra Low or Medium | Read-only | Repository mapping, call tracing, documentation research, and evidence collection |
| `general-implementer` | GPT-5.6 Terra Medium | Workspace write within contract | Routine features, refactors, documentation, and focused tests |
| `batch-worker` | GPT-5.6 Luna Low | Narrow workspace write within contract | Deterministic, repetitive, mechanically verifiable work |

The initial configuration uses `agents.max_depth = 2` so the High governor can invoke Ultra at depth one and Ultra can invoke bounded specialists at depth two. The initial thread cap is six. Instructions must forbid children at depth two from further delegation even if a future configuration raises the limit.

### Global core and project overrides

The global installation provides:

- The `orchestrating-engineering-work` skill.
- The six custom child-agent definitions.
- A Sol High default for the parent session.
- A maximum agent depth of two and an initial thread cap of six.
- Shared routing, Ultra-justification, authority, verification, failure, and reporting policies.

Individual repositories provide:

- `AGENTS.md` conventions and commands.
- Project architecture and protected boundaries.
- Repository-specific validation commands.
- Optional `.codex` configuration and custom agent overrides.

Explicit user instructions and closer project instructions always take precedence over the global skill.

## Triggering and scope

The skill should trigger for substantial multi-step software design, planning, implementation, debugging, refactoring, migration, review, and milestone work where model selection, delegation, or independent validation materially helps.

It should not hijack definitions, quick explanations, trivial edits, isolated copy changes, or other requests where orchestration overhead exceeds the work. If it activates on a task that is too small to delegate, the High governor may complete it directly and state that delegation was unnecessary.

## Routing policy

Routing uses hard eligibility rules plus documented judgment factors. It must not reduce the decision to an opaque score.

The High governor considers:

- Requirement ambiguity.
- Architectural or product impact.
- Number of interacting systems.
- Reversibility and cost of failure.
- Security, data, persistence, and concurrency risk.
- Verification difficulty.
- Novelty and uncertainty.
- Repetition and mechanical regularity.
- Whether the work can be divided into meaningful independent streams.
- Whether delegation overhead is justified.

### Luna

Use Luna when work is narrow, deterministic, repetitive, easy to verify, and requires no architectural or product judgment.

Examples include approved renames, structured transformations, repetitive fixture updates, import changes, and schema-driven boilerplate.

### Terra

Use Terra when requirements are clear, architecture is established, normal repository patterns apply, and focused tests or existing checks can verify the result.

Use Terra for repository exploration, routine feature implementation, documentation, ordinary refactoring, and focused QA.

### Sol High

Use Sol High for cross-module implementation, difficult debugging, migrations, security-sensitive changes, state consistency, complex integration, substantial edge cases, and independent review.

The High governor may also keep a small task rather than delegate when the handoff would consume more context and tokens than the work itself.

### Sol Max or Extra High

Use Max or Extra High when a problem is exceptionally difficult but fundamentally indivisible. Depth alone is not a reason to invoke Ultra.

### Sol Ultra

Ultra is eligible only when:

1. The mission contains at least two meaningful parallel reasoning streams; and
2. At least one of the following is true:
   - It changes architecture or product direction.
   - It affects multiple foundational systems.
   - It requires comparison of consequential competing approaches.
   - It contains expensive-to-reverse decisions.
   - It is a major milestone or integration review.
   - It combines several high-risk domains whose interactions matter.

Large size, incomplete requirements, or a desire for convenience is insufficient by itself.

### Ultra justification contract

Before invoking Ultra, the High governor must publish a concise user-visible statement that identifies:

- The consequential decision or mission.
- Why High or Max is insufficient.
- The meaningful parallel workstreams.
- Ultra's expected integrated deliverable.
- Which subsequent implementation remains assigned to lower tiers.

If the governor cannot supply all five elements, it must not invoke Ultra.

## Delegated work contract

Every delegated assignment must contain:

- Objective.
- Acceptance criteria.
- Allowed files or subsystem.
- Decisions already settled.
- Decisions the worker may make.
- Editing authority.
- Verification tier and one-sentence rationale.
- Exact validation commands or inspection steps.
- Conditions requiring escalation.
- Expected result and evidence format.

Only one agent may own edits in an overlapping file set or tightly coupled subsystem. Read-only work may run in parallel. Write work may run concurrently only when ownership is disjoint and the interfaces are settled.

## Task lifecycle

1. Read applicable user, global, and project instructions.
2. Inspect only enough repository context to classify the task.
3. Decide whether the skill should orchestrate or the governor should work directly.
4. Identify protected decisions and required approvals.
5. Select the lowest sufficient route, biased toward escalation when quality is genuinely uncertain.
6. Publish the route; include the full Ultra justification when applicable.
7. Define acceptance criteria and verification tier.
8. Create bounded work contracts and a dependency-aware task graph.
9. Run independent read work and disjoint writes in parallel where beneficial.
10. Collect concise results and actual evidence rather than raw logs.
11. Reclassify before editing if discoveries invalidate the route.
12. Run proportional verification and independent review for substantial work.
13. Obtain Ultra architectural or milestone review only when its eligibility rules apply.
14. Resolve material findings.
15. Report the route, agents, evidence, approvals, remaining risks, and Ultra justification.

## Authority and approval boundaries

Routine changes within an approved architecture may proceed autonomously.

The orchestrator must pause for user approval before:

- Changing foundational architecture.
- Changing a public API or external contract.
- Changing a persistent schema or migration strategy.
- Changing a security or trust boundary.
- Adding or replacing a core dependency.
- Performing a destructive or difficult-to-reverse operation.
- Expanding the authorized scope materially.

Workers must stop before making such a change. They may explain the conflict and propose options, but they cannot treat escalation as approval.

## Risk-proportionate verification

Every coding assignment declares one verification tier before editing.

### Tier 0: Existing verification

Add no new automated test when the change is mechanical or when the relevant behavior is already protected adequately. Run the smallest applicable existing check: tests, typecheck, build, lint, or a focused smoke inspection.

Appropriate examples include copy, styling, imports, generated code, trivial getters, type-enforced wiring, and behavior-preserving mechanical transformations.

### Tier 1: Focused behavior test

Add the smallest useful automated test for changed business behavior, branching, validation, state transitions, error handling, or a reproduced bug.

A bug fix normally receives a regression test unless another deterministic check already prevents recurrence.

### Tier 2: Critical assurance

Require focused tests plus appropriate integration, end-to-end, migration, or manual QA for security, permissions, persistence, concurrency, money, destructive operations, external contracts, and critical user journeys.

### Test-value rules

- Test observable behavior, not implementation details.
- Test application behavior, not language or framework guarantees.
- Extend the nearest existing test before creating a redundant suite.
- Prefer one valuable integration test over many low-value unit tests.
- Do not optimize for coverage percentage or test count.
- Do not create a large test merely to prove a trivial invariant.
- “No new automated test” never means “no verification.”
- State why additional testing would or would not add meaningful protection.

## Review policy

- Tier 0 mechanical work needs existing checks or a lightweight inspection; it does not automatically require an independent agent.
- Routine features receive focused verification and may receive High review when the change is substantial.
- Complex features receive independent Sol High review.
- Architectural changes are designed or reviewed by Ultra and implemented by lower tiers.
- Milestone completion receives Ultra integration review when multiple systems must be reconciled.
- Ultra does not review every feature.

## Failure handling and fallbacks

### Model or agent unavailable

- If Ultra is unavailable, disclose the limitation and use parallel High or Terra investigations with High synthesis. Do not label the fallback as Ultra.
- If Max or Extra High is unavailable, use High and disclose the downgrade.
- Do not silently omit required review or validation because the preferred agent is unavailable.

### Worker failure

- Retry a likely transient failure once with the same bounded contract.
- After a repeated failure, return to the governor for reassignment, replanning, or a user-visible blocker.
- Do not enter an unbounded retry loop.

### Concurrency exhausted

Queue dependent work. Do not drop evidence requirements or broaden agent authority to compensate.

### Conflicting findings

Compare repository evidence, acceptance criteria, and test results. Material architectural conflicts go to Ultra. Protected decisions go to the user.

### Partial edits

- Preserve user work and unrelated changes.
- Inspect the actual diff before reassigning ownership.
- Never perform destructive rollback automatically.
- Give the replacement writer the current workspace state, not an outdated task description.

### Stale project documentation

Repository evidence wins. The responsible agent must identify and update the stale project document when the correction is within scope.

### Repeated Ultra invocation

Reuse Ultra results. A second invocation for the same question requires new evidence or a materially changed decision. Repetition is not a substitute for resolving findings.

## Runtime reporting

Normal runtime produces concise progress updates and a final summary containing:

- Task classification and selected route.
- Agents used and their responsibilities.
- Verification tier and rationale.
- Commands or inspections actually run.
- Review findings and resolutions.
- Approvals requested or received.
- Remaining risks or limitations.
- The Ultra justification whenever Ultra ran.

The default design does not create persistent audit files in user repositories. A project may opt into persistent decision or routing records explicitly.

## Manual evaluation system

The benchmark is a development and regression tool. It is not part of normal skill execution.

Run it:

- Before the first release.
- After material routing-policy or agent-instruction changes.
- After relevant model or Codex behavior changes.
- Manually when observed routing quality may have drifted.

### Compared strategies

1. Adaptive orchestration.
2. Sol High for all work.
3. Sol Ultra for all work.

### Benchmark corpus

Use representative, reproducible tasks in four categories:

- Mechanical and deterministic.
- Routine implementation.
- Complex cross-module engineering or debugging.
- Architectural, multi-system, and milestone work.

Include cases that should not trigger the skill, cases that should use each model tier, and adversarial cases that tempt unjustified Ultra use or unnecessary tests.

### Evaluation protocol

- Start every strategy from the same clean repository snapshot.
- Use identical prompts, constraints, acceptance criteria, tools, and permissions.
- Use fresh contexts.
- Run at least five repetitions per strategy and scenario.
- Keep strategy identity hidden from the quality evaluator.
- Use the same scoring rubric and evaluator configuration across strategies.
- Record failures and retries rather than rerunning selectively.

### Quality metrics

- Objective test and acceptance-criteria pass rate.
- Critical correctness, security, and data-integrity failures.
- Requirements compliance.
- Maintainability and unnecessary complexity.
- Architectural coherence.
- Adequacy and proportionality of testing.
- Blind aggregate quality score.

### Efficiency metrics

- Raw input and output tokens for the parent and every child.
- Per-model token totals.
- Model-weighted usage, credits, or cost when the runtime exposes defensible data.
- Wall-clock time.
- Agent count and concurrency.
- Retry and review cycles.
- Tokens and weighted usage per accepted result.

Raw tokens and model-weighted usage must remain separate. If the runtime does not expose a defensible weighting, report per-model and raw totals and do not invent a combined cost claim.

### Passing criteria

The adaptive strategy passes only when:

- It has zero critical correctness, security, or data-integrity regressions.
- Its aggregate quality matches or exceeds the all-High baseline.
- Its aggregate quality is within five percent of the all-Ultra baseline.
- Its total model-weighted usage is lower than both baselines across the representative corpus when defensible weights are available.
- Its routing decisions comply with the Ultra eligibility and verification-tier policies.
- Invalid Ultra invocations, overlapping write ownership, silent downgrades, and skipped approvals are zero.

When defensible usage weights are unavailable, quality gates still apply, but efficiency conclusions must be limited to raw and per-model token evidence.

A failed criterion means the routing policy is not validated. Revise the policy or agent instructions and rerun the benchmark rather than weakening the criterion after seeing the result.

## Skill-specific validation scenarios

The skill must be forward-tested with and without its instructions. Required scenarios include:

- A trivial task that should not trigger orchestration.
- A deterministic batch task that should route to Luna.
- A routine feature that should route to Terra.
- A complex cross-module task that should route to High.
- A difficult indivisible problem that should route to Max or Extra High.
- A large parallel project-scoping task that should route to Ultra.
- A large but well-specified task that should be decomposed without Ultra.
- A request that tempts Ultra as an “easy button.”
- A Tier 0 change where new tests would be wasteful.
- A Tier 2 change where insufficient testing would be dangerous.
- A worker discovery that requires architectural approval.
- An unavailable-Ultra fallback.
- Two proposed writers with overlapping ownership.

Baseline runs without the skill must establish the actual failure modes. Runs with the skill must demonstrate corrected routing, authority, and verification behavior.

## Implementation boundaries

The first release should contain only:

- One global skill with concise core instructions.
- Focused routing and verification reference files loaded only when needed.
- Skill UI metadata.
- Six custom child-agent files.
- Global configuration guidance for Sol High, depth two, and six threads.
- Validation scripts or structured fixtures needed for deterministic checks.
- A separate manual evaluation corpus and scoring contract.

Do not add a plugin wrapper, dashboard, scheduled benchmark, persistent telemetry service, automatic billing integration, or additional specialist roles until evaluation demonstrates a concrete need.

## Acceptance criteria

The design is implemented when:

- Codex discovers and triggers the global skill for substantial engineering work without hijacking trivial requests.
- The Sol High governor routes representative tasks according to the documented policy.
- Ultra cannot run without a visible, complete justification.
- Ultra orchestrates qualified parallel missions and returns control to High.
- Every delegated coding task includes a verification tier and rationale.
- Protected changes pause for user approval.
- Parallel writers never receive overlapping ownership.
- Fallbacks are visible and bounded.
- Runtime summaries contain routing and verification evidence without creating default audit files.
- The manual benchmark runs separately from normal use.
- The benchmark satisfies the quality and efficiency gates before the skill is declared validated.

