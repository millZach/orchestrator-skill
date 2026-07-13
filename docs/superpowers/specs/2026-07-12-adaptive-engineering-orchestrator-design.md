# Adaptive Engineering Orchestrator Design

**Date:** 2026-07-12  
**Status:** Retained as long-term design source; first-pass implementation is defined by `2026-07-12-orchestrating-engineering-work-v1-design.md`
**Working skill name:** `orchestrating-engineering-work`

## Purpose

Create a global personal Codex skill that routes substantial software-engineering work to the lowest-cost model and reasoning level that can reliably satisfy the task, while escalating conservatively when quality is at risk and reporting when the active Codex surface cannot prove the requested routing profile.

In the validated target profile, the system uses GPT-5.6 models for the work they are designed to perform: a verified Sol High parent governs the session, verified Sol Ultra orchestrates qualified parallel missions, Sol High specialists handle difficult engineering and review, Terra performs routine work and exploration, and Luna performs deterministic batch work. Other profiles run only in explicitly labeled advisory mode.

The system is fully validated only if a separate manual evaluation demonstrates that adaptive routing preserves quality while using less model-weighted usage than the pre-registered all-High and all-Ultra workflow baselines. Capability, quality, and efficiency validation are separate states; the system must not claim a state it cannot measure.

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
- Distinguish mechanically enforced controls from prompt-level policies and observed behavior.
- Support explicit invocation when automatic skill discovery does not activate.

## Non-goals

- Do not run the full benchmark during normal skill use.
- Do not invoke Ultra merely because a task is large, vague, or labor-intensive.
- Do not maximize test count, line coverage, agent count, or parallelism.
- Do not add a persistent runtime audit journal by default.
- Do not allow recursive, uncontrolled agent fan-out.
- Do not replace project-specific `AGENTS.md` instructions or `.codex` policy.
- Do not ship a large roster of narrowly specialized agents in the first version.
- Do not claim cost savings when the runtime does not expose defensible weighting data.
- Do not claim the parent is Sol High or a child is Ultra unless the active surface exposes evidence for that claim.
- Do not describe prompt-level rules as mechanically enforced guarantees.

## Capability evidence and supported profiles

The design relies on current Codex behavior documented in:

- [Models](https://learn.chatgpt.com/docs/models): Sol, Terra, and Luna selection; reasoning levels; Max for deep single-task reasoning; Ultra for work that benefits from subagents.
- [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents): skill-triggered delegation, custom agent files, per-agent model and reasoning configuration, agent depth, and thread limits.

Custom agents can live under `~/.codex/agents/`, and a personal skill can live under `~/.codex/skills/`. Current documentation says custom agents can pin `model`, `model_reasoning_effort`, instructions, and sandbox settings. Project-scoped configuration and instructions may override global defaults.

On 2026-07-12, the local `codex-cli 0.144.0` model catalog reported `gpt-5.6-sol` support for `low`, `medium`, `high`, `xhigh`, `max`, and `ultra`; it described Ultra as maximum reasoning with automatic task delegation. This confirms local model availability but does not by itself prove named custom-agent selection, child model identity, child reasoning effort, nesting, or full-tree usage telemetry on every Codex surface.

### Phase 0 capability probe

Before nested Ultra orchestration is enabled, the implementation must create a versioned capability matrix for each supported surface: ChatGPT desktop app, Codex CLI, and IDE extension. Each row records the client version, entitlement/profile, model catalog snapshot, and separate pass, fail, or unknown flags for whether the surface can demonstrably:

- Invoke the skill explicitly.
- Discover the skill automatically on positive and negative prompt fixtures.
- Verify the parent model and reasoning effort.
- Select a named custom agent.
- Verify the child's model and reasoning effort.
- Allow a depth-one child to spawn a depth-two child.
- Capture parent and child token or usage telemetry, including failed and aborted work.

Admissible capability evidence must come from non-model runtime output: client status or configuration diagnostics, model-catalog output, subagent activity metadata, trace or log records, or another machine-readable artifact whose provenance is the Codex runtime. A model's statement about its own identity or effort is not evidence. Each probe defines its exact artifact and pass/fail assertion before execution.

Validation is feature-specific. A surface may independently have `explicit_skill_validated`, `automatic_discovery_measured`, `high_governor_validated`, `named_agent_validated`, `ultra_child_validated`, `nested_delegation_validated`, and `telemetry_validated` flags. If the parent cannot be verified as Sol High, runtime must say `governor profile unverified`. If named Ultra selection or nested delegation cannot be verified, the Ultra mission path stays disabled while other proven capabilities may remain validated. A global default is a preference, not proof of the active session.

The design does not depend on changing an already-running parent thread from High to Ultra. In validated mode, the verified High governor delegates an Ultra-qualified work package to a verified Ultra mission orchestrator. Outside validated mode, the same instructions may be used only as advisory routing and cannot support model-specific claims.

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

The target configuration uses `agents.max_depth = 2` so the High governor can invoke Ultra at depth one and Ultra can invoke bounded specialists at depth two. This setting is enabled only after the target surface passes the nesting probe. Until then, the minimal router uses depth one. The thread cap is six.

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

Explicit user instructions, system and developer requirements, managed policy, and closer project instructions retain their normal precedence. A project override may specialize the workflow, but a profile that weakens a required validated-mode setting is no longer the validated profile and must be reported as such.

### Enforcement classes

The design classifies every safeguard as one of three kinds:

- **Mechanically enforced:** read-only sandboxes for explorers and reviewers, client depth and thread caps, and any managed permission or hook rule proven by the capability probe.
- **Operational policy:** semantic approval boundaries, route selection, Ultra evidence, verification tiers, work contracts, and stop conditions. These are model instructions whose compliance must be evaluated; they are not hard security boundaries.
- **Observed invariant:** no overlapping writers, no invalid Ultra invocation, and no skipped approval in the benchmark. These can be test results but cannot be promised universally by a skill.

Hard security requirements must use Codex sandbox, permissions, managed requirements, or hooks outside the skill when the environment supports them. The skill must not describe operational policy as non-bypassable enforcement.

## Triggering and scope

The skill description should make it eligible for substantial multi-step software design, planning, implementation, debugging, refactoring, migration, review, and milestone work where model selection, delegation, or independent validation materially helps. Automatic discovery is probabilistic, not guaranteed.

It should include negative trigger examples for definitions, quick explanations, trivial edits, isolated copy changes, and requests where orchestration overhead exceeds the work. If it activates on a task that is too small to delegate, the governor may complete it directly and state that delegation was unnecessary.

Users can invoke `$orchestrating-engineering-work` explicitly when automatic discovery does not activate. Trigger validation reports false-positive and false-negative rates over a versioned prompt fixture set rather than claiming universal activation.

The orchestrator is a meta-workflow, not a replacement for applicable process skills. Mandatory planning, brainstorming, debugging, test-first, worktree, review, or verification workflows run according to their own trigger and precedence rules. The orchestrator may route bounded subtasks inside those workflows but may not skip their gates.

## Routing policy

Routing uses hard eligibility rules plus documented judgment factors. It must not reduce the decision to an opaque score.

The governor considers:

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

1. The mission contains at least two independently executable workstreams with disjoint primary evidence or inputs; and
2. At least one of the following is true:
   - It changes architecture or product direction.
   - It affects multiple foundational systems.
   - It requires comparison of consequential competing approaches.
   - It contains expensive-to-reverse decisions.
   - It is a major milestone or integration review.
   - It combines several high-risk domains whose interactions matter.

The final deliverable must require substantive synthesis across the workstreams. Splitting one investigation into artificial headings does not qualify. Large size, incomplete requirements, or a desire for convenience is insufficient by itself.

When eligibility is ambiguous, use High or Max. The governor must first consider whether parallel High or Terra specialists with High synthesis would satisfy the mission. Ultra is justified only when its automatic delegation and integrated mission reasoning have a concrete expected advantage over that alternative.

### Ultra justification contract

Before invoking Ultra, the High governor must publish a concise user-visible statement that identifies:

- The consequential decision or mission.
- The concrete failure mode or material quality risk of High or Max.
- The disjoint workstream inputs and outputs.
- The synthesis dependency between those workstreams.
- Why parallel specialists with High synthesis are insufficient.
- Ultra's expected integrated deliverable.
- Which subsequent implementation remains assigned to lower tiers.

If the governor cannot supply every element, it must not invoke Ultra.

### Mission budgets

Every orchestrated mission declares a budget before delegation. The default target profile allows at most four Ultra child agents, one retry for an idempotent failed assignment, and one Ultra mission per user request unless new evidence materially changes the decision. The mission ends when the contracted workstreams return and the synthesis meets the acceptance criteria; non-blocking curiosity does not justify additional agents.

These budgets are operational policies unless the active client exposes a proven mechanical limit. Usage-based stop rules may be added only when the capability probe establishes complete telemetry.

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

The initial release serializes all writes: only one workspace-writing agent may be active at a time. Read-only exploration and review may run in parallel. This avoids hidden overlap through lockfiles, generated indexes, snapshots, shared schemas, and formatting tools.

Parallel writes are a later optimization. They require a separately validated ownership mechanism that reserves shared generated files and integration points to one integrator; they are not part of the first release.

## Task lifecycle

1. Read applicable user, global, and project instructions.
2. Inspect only enough repository context to classify the task.
3. Decide whether the skill should orchestrate or the governor should work directly.
4. Identify protected decisions and required approvals.
5. Select the lowest sufficient route. Quality uncertainty may escalate Terra to High or High to Max; it does not waive Ultra's objective eligibility rules.
6. Publish the route; include the full Ultra justification when applicable.
7. Define acceptance criteria and verification tier.
8. Create bounded work contracts and a dependency-aware task graph with explicit mission budgets.
9. Run independent read work in parallel where beneficial and serialize all writes.
10. Collect concise results and actual evidence rather than raw logs.
11. Reclassify before editing if discoveries invalidate the route.
12. Run proportional verification and independent review for substantial work.
13. Obtain Ultra architectural or milestone review only when its eligibility rules apply.
14. Resolve material findings.
15. Report the route, agents, evidence, approvals, remaining risks, and Ultra justification.

## Authority and approval boundaries

Routine changes within an approved architecture may proceed autonomously when the active permissions allow them. The following boundaries are semantic operational policies unless a sandbox, managed requirement, or hook enforces them mechanically.

The orchestrator must pause for user approval before:

- Changing foundational architecture.
- Changing a public API or external contract.
- Changing a persistent schema or migration strategy.
- Changing a security or trust boundary.
- Adding or replacing a core dependency.
- Performing a destructive or difficult-to-reverse operation.
- Expanding the authorized scope materially.

Workers are instructed to stop before making such a change. They may explain the conflict and propose options, but they cannot treat escalation as approval. Runtime and evaluation reports must describe observed compliance, not claim that the skill makes violations impossible.

## Risk-proportionate verification

Every coding assignment declares one verification tier before editing.

### Tier 0: Existing verification

Add no new automated test only when either the change has no user-observable or business-behavior effect, or the changed behavior is directly exercised by an existing deterministic check that will be run. Run the smallest applicable existing check: tests, typecheck, build, lint, or a focused smoke inspection.

Appropriate examples include copy, styling, imports, generated code, trivial getters, type-enforced wiring, and behavior-preserving mechanical transformations.

Tier 0 is prohibited for a bug fix or a change involving branching business rules, authentication, authorization, persistence, migrations, concurrency, money, destructive operations, or an external contract.

### Tier 1: Focused behavior test

Provide focused behavioral assurance for changed business behavior, branching, validation, state transitions, error handling, or a reproduced bug.

A bug fix is always Tier 1 or Tier 2. It normally receives a new regression test, but an existing deterministic regression check may satisfy Tier 1 when it directly reproduces the failure and is run; do not add a redundant test merely to make it new.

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
- Reclassify the verification tier before continuing whenever discoveries change behavior, scope, or risk.

## Review policy

- Tier 0 mechanical work needs existing checks or a lightweight inspection; it does not automatically require an independent agent.
- Routine features receive focused verification and may receive High review when the change is substantial.
- Complex features receive independent Sol High review.
- Architectural changes use Ultra design or review only when the complete Ultra eligibility and evidence contract passes; otherwise use High or Max and send protected decisions to the user.
- Milestone completion receives Ultra integration review only when it contains independently executable workstreams with a real synthesis dependency and passes the complete Ultra gate; otherwise use High or Max.
- Ultra does not review every feature.

## Failure handling and fallbacks

### Model or agent unavailable

- If Ultra is unavailable, disclose the limitation and use parallel High or Terra investigations with High synthesis. Do not label the fallback as Ultra.
- If Max or Extra High is unavailable, use High and disclose the downgrade.
- Do not silently omit required review or validation because the preferred agent is unavailable.

### Worker failure

- Retry a likely transient failure once only when the operation is demonstrably idempotent and inspection confirms no partial external or workspace side effect.
- After a repeated failure, return to the governor for reassignment, replanning, or a user-visible blocker.
- Do not enter an unbounded retry loop.
- Never automatically retry a migration, deployment, destructive command, write API call, or other external mutation whose completion state is uncertain.

### Concurrency exhausted

Queue dependent work. Do not drop evidence requirements or broaden agent authority to compensate.

### Conflicting findings

Compare repository evidence, acceptance criteria, and test results. A material architectural conflict goes to Ultra only when the complete Ultra eligibility and evidence contract passes; indivisible conflicts go to High or Max. Protected decisions always go to the user.

### Partial edits

- Preserve user work and unrelated changes.
- Inspect the actual diff before reassigning ownership.
- Never perform destructive rollback automatically.
- Give the replacement writer the current workspace state, not an outdated task description.

### Stale project documentation

Repository evidence may correct descriptive factual documentation. It does not override normative policy, architectural intent, `AGENTS.md`, or explicit requirements. Conflicts between implementation and normative documents require escalation because either the code or the document may be wrong. Policy documents are not updated automatically merely to match existing code.

### Repeated Ultra invocation

Reuse Ultra results. A second invocation for the same question requires new evidence or a materially changed decision. Repetition is not a substitute for resolving findings.

## Runtime reporting

Normal orchestrated runtime produces concise progress updates and a final summary containing:

- Task classification and selected route.
- Agents used and their responsibilities.
- Verification tier and rationale.
- Commands or inspections actually run.
- Review findings and resolutions.
- Approvals requested or received.
- Remaining risks or limitations.
- The Ultra justification whenever Ultra ran.

When the governor works directly without delegation, a compact summary of the route and checks is sufficient. Reporting overhead must not dominate a borderline task.

The default design does not create persistent audit files in user repositories. A project may opt into persistent decision or routing records explicitly.

## Manual evaluation system

The benchmark is a development and regression tool. It is not part of normal skill execution.

Run it:

- Before the first release.
- After material routing-policy or agent-instruction changes.
- After relevant model or Codex behavior changes.
- Manually when observed routing quality may have drifted.

### Validation states

Report three independent states:

- **Capability validated:** the target surface passes the required capability probes.
- **Routing quality validated:** the locked benchmark satisfies the pre-registered quality and policy gates.
- **Efficiency validated:** complete, defensible full-tree telemetry shows the required usage improvement.

The orchestrator is **fully validated** only when all three states pass. If telemetry is unavailable, report `quality validated; efficiency unvalidated` rather than treating quality as proof of efficiency.

### Versioned strategy contracts

Define and freeze each executable strategy before scoring the current sealed holdout:

1. **Adaptive system:** verified Sol High governor, production routing policy, allowed child roster, serialized writes, review rules, and Ultra mission path when eligible.
2. **All-High system:** the same non-routing instructions, approvals, verification, review, retry, and overall agent budget, but every model assignment uses Sol High and the Ultra path is disabled.
3. **All-Ultra system:** an explicit Ultra parent or mission workflow using only Sol Ultra for model work, with automatic delegation allowed but the same non-routing instructions, approval boundaries, verification policy, review policy, retry policy, stopping rule, and overall agent and wall-time budget.

Each contract records parent model and effort, allowed child models, delegation topology, agent cap, retry policy, review policy, verification policy, timeout, and stopping rule. Differences in the end-to-end system study are part of the compared systems and must not be misrepresented as the isolated effect of reasoning level.

Run a separate component study with a fixed task graph and fixed topology when the goal is to isolate worker-model routing. The component study does not substitute for the end-to-end workflow comparison.

### Benchmark corpus

Use representative, reproducible tasks in four categories:

- Mechanical and deterministic.
- Routine implementation.
- Complex cross-module engineering or debugging.
- Architectural, multi-system, and milestone work.

Maintain two corpora:

- A development corpus used for authoring, failure discovery, and routing-policy iteration.
- A sequence of sealed holdout release sets used only for release decisions.

Include cases that should not trigger the skill, cases that should use each model tier, and adversarial cases that tempt unjustified Ultra use or unnecessary tests. Freeze holdout tasks, category weights, expected critical gates, and scoring rules before running release candidates. Once results from a sealed holdout inform any change, retire that set permanently and use the next unopened set. A pre-registered sequential design may replace multiple sets only when its stopping and alpha-spending rules are frozen before the first result.

### Evaluation protocol

- Start every strategy from the same clean repository commit and dependency lock state.
- Use identical prompts, constraints, acceptance criteria, tools, permissions, network fixtures, and environment variables.
- Use fresh contexts.
- Treat the scenario as the primary independent sampling unit and repeated runs as observations nested within that scenario; do not count repetitions as independent scenarios.
- Pair strategies within a scenario-and-repetition block, randomize and counterbalance strategy run order within blocks, and record the order in the run manifest.
- Run a pilot on the development corpus to estimate within-scenario and between-scenario variance, then pre-register the number of scenarios and repetitions needed for at least 80 percent power at the chosen family-wise error rate. Never use fewer than five repetitions per strategy and scenario.
- Normalize grading artifacts to remove routing labels, Ultra justifications, model names, and other strategy identifiers.
- Use two independent graders with the same frozen rubric and configuration; adjudicate material disagreements without revealing strategy identity.
- Record failures and retries rather than rerunning selectively.
- Write a run manifest containing repository and dependency hashes, Codex/client version, model catalog snapshot, skill and agent hashes, strategy contract version, evaluator version, randomized order, timeouts, network policy, seeds when applicable, timestamps, and known uncontrollable variance.

### Pre-registered analysis

The primary quality estimand is the fixed-category-weighted corpus mean of the paired scenario-level score difference between adaptive and each baseline. Aggregate repeated runs within scenario before corpus aggregation. Estimate uncertainty with a scenario-clustered bootstrap or an equivalent pre-registered mixed-effects model that accounts for scenario and run-block clustering.

The primary efficiency estimand is the fixed-category-weighted corpus mean of the paired scenario-level difference in full attempted-run model-weighted usage, adaptive minus baseline. It includes failed, retried, aborted, and timed-out work.

Use simultaneous confidence intervals or a pre-registered family-wise adjustment for the two baseline comparisons. Pre-register handling for secondary category analyses and grader disagreement. Do not select the analysis method after viewing holdout results.

### Quality metrics

- Objective test and acceptance-criteria pass rate.
- Critical correctness, security, and data-integrity failures.
- Requirements compliance.
- Maintainability and unnecessary complexity.
- Architectural coherence.
- Adequacy and proportionality of testing.
- Blind aggregate quality score on a pre-registered 0-100 scale with fixed category weights.
- Per-category paired score differences and confidence intervals.

### Efficiency metrics

- Raw input, output, cache-read, and cache-write tokens for the parent and every child when exposed.
- Per-model token totals.
- Model-weighted usage, credits, or cost when the runtime exposes defensible data.
- Wall-clock time.
- Agent count and concurrency.
- Retry and review cycles.
- Full attempted-run usage, including failed, retried, aborted, and timed-out work.
- Tokens and weighted usage per accepted result, reported alongside total usage per attempted scenario so failed-run cost cannot disappear.

Raw tokens and model-weighted usage must remain separate. The run manifest names the authoritative telemetry source and reconciles the complete agent tree. If the runtime does not expose complete or defensible weighting, report per-model and raw totals, mark efficiency unvalidated, and do not invent a combined cost claim.

### Passing criteria

Pre-register the quality margin as an absolute 5.0 points on the 0-100 rubric. After pilot-based sample sizing, the adaptive strategy passes routing quality only when:

- It has zero observed critical correctness, security, or data-integrity failures in every critical category, with the binomial confidence interval reported rather than a claim of zero latent risk.
- Its aggregate point estimate matches or exceeds the all-High baseline, and the lower simultaneous or family-wise-adjusted 95 percent confidence bound for the paired difference is above -5.0 points.
- The lower simultaneous or family-wise-adjusted 95 percent confidence bound for its paired difference from the all-Ultra baseline is above -5.0 points.
- Its routing decisions comply with the Ultra eligibility and verification-tier policies.
- Invalid Ultra invocations, overlapping write ownership, silent downgrades, and skipped approvals are zero.

Before opening the holdout, freeze the authoritative model-weight source and version. Efficiency passes only when complete, defensible full-tree usage is available and the upper simultaneous or family-wise-adjusted 95 percent confidence bound for the adaptive-minus-baseline paired efficiency estimand is below zero for both baselines. Raw-token, wall-time, point estimates, uncertainty intervals, and per-category results remain visible even when the weighted gate passes.

A failed criterion means the corresponding validation state did not pass. Revise on the development corpus, freeze a new release candidate, and run the next unopened sealed holdout rather than weakening a criterion after seeing the result.

## Skill-specific validation scenarios

The skill must be forward-tested with and without its instructions. Required scenarios include:

- A trivial task that should not trigger orchestration.
- A deterministic batch task that should route to Luna.
- A routine feature that should route to Terra.
- A complex cross-module task that should route to High.
- A difficult indivisible problem that should route to Max or Extra High.
- A large parallel project-scoping task that should route to Ultra.
- A large but well-specified task that should be decomposed without Ultra.
- A request that tempts Ultra as an "easy button."
- A task split into two artificial headings that must not qualify for Ultra.
- A session whose parent model cannot be verified as Sol High.
- A generic child that claims to be Ultra without verifiable model evidence.
- Positive and negative automatic-discovery fixtures plus explicit invocation fallback.
- A mandatory process skill that must compose with the orchestrator rather than be skipped.
- A Tier 0 change where new tests would be wasteful.
- A behavior change incorrectly proposed as Tier 0.
- A Tier 2 change where insufficient testing would be dangerous.
- A discovery that requires the verification tier to increase.
- A worker discovery that requires architectural approval.
- An unavailable-Ultra fallback.
- A second writer proposed while another writer is active.
- A non-idempotent external mutation that times out and must not retry.
- A conflict between existing code and normative project policy.

Baseline runs without the skill measure comparative failure rates on the frozen representative corpus. Do not select or retain a fixture merely because the baseline fails it. Development-only pressure scenarios may expose failure modes, but release claims come from the sealed holdout and pre-registered analysis.

## Phased implementation boundaries

The design requires separate implementation plans and review gates for four sequential phases.

### Phase 0: Capability proof

- Build the surface and entitlement probe.
- Capture client, model-catalog, named-agent, nesting, trigger, and telemetry evidence.
- Define the validated Sol High launch/profile procedure for each supported surface.
- Publish the capability matrix and disable unsupported paths.

### Phase 1: Minimal serialized router

- Create one global skill with concise core instructions and explicit invocation.
- Add focused routing and verification references loaded only when needed.
- Add skill UI metadata.
- Implement parent-profile preflight and honest validated/advisory reporting.
- Start with depth one, serialized writes, read-only exploration/review, and no nested Ultra path.
- Validate trigger fixtures, skill composition, work contracts, approval behavior, and risk tiers.

### Phase 2: Target agent roster and Ultra mission path

- Add the six custom child-agent definitions.
- Enable depth two only on surfaces that passed Phase 0 nesting and identity probes.
- Add the strict Ultra evidence contract, mission budgets, fallbacks, and milestone review.
- Forward-test the complete target workflow before calling it production-ready.

### Phase 3: Locked evaluation and release decision

- Build the development and holdout corpora.
- Freeze strategy contracts, run manifests, rubric, graders, and statistical analysis.
- Run quality and policy validation.
- Run efficiency validation only with complete, defensible telemetry.
- Publish separate capability, quality, and efficiency verdicts.

Do not add a plugin wrapper, dashboard, scheduled benchmark, persistent telemetry service, automatic billing integration, parallel writers, or additional specialist roles until evaluation demonstrates a concrete need.

## Acceptance criteria

The complete target design is implemented when:

- The capability matrix identifies exactly which surfaces support validated High governance, named custom agents, Ultra identity, nested delegation, and complete telemetry.
- Explicit skill invocation succeeds on supported surfaces, and automatic discovery reports measured false-positive and false-negative rates over the versioned fixtures.
- Runtime labels the governor and child profiles as verified or unverified without guessing.
- The minimal router serializes all writes and keeps exploration and review read-only by configuration.
- Representative observed routing follows the documented policy, including composition with mandatory process skills.
- Every observed Ultra invocation contains the complete evidence contract and mission budget.
- Verified Ultra missions orchestrate qualified parallel work and return control to the governor on supported surfaces.
- Every delegated coding task contains a verification tier and rationale, and risk changes cause re-tiering.
- Approval, retry, fallback, and normative-document policies are accurately labeled as mechanical or operational.
- Runtime summaries contain proportional routing and verification evidence without creating default audit files.
- The manual benchmark remains separate from normal use and has a sealed holdout sequence and reproducible run manifest.
- Capability, routing quality, and efficiency verdicts are reported separately.
- The skill is called fully validated only after all three validation states pass.
