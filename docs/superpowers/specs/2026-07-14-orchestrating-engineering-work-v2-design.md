# Orchestrating Engineering Work v2 Design

**Date:** 2026-07-14
**Status:** Implemented; hands-on comparative evaluation pending
**Skill name:** `orchestrating-engineering-work`

## Outcome

Redesign the engineering orchestrator as a lightweight, task-first workflow for coordinating substantial multi-task engineering work. The parent creates an evolving work graph, generates a purpose-built assignment for each useful node, delegates work in dependency-aware waves, and retains responsibility for decisions, synthesis, verification, and user communication.

V2 removes the fixed roster of named engineering roles. Native Codex subagents receive dynamically generated tasks while the active runtime supplies their model and reasoning configuration. The design preserves an executor-independent boundary so a future App Server or Wayfinder integration can apply exact per-task model, effort, sandbox, and event controls without changing how the parent reasons about the work.

The skill supplies enough structure to improve coordination while leaving situational judgment with the parent. It is an operating doctrine, not a workflow engine.

## Problem with v1

V1 combines three separate concerns in six static agent profiles:

- task identity, such as explorer, implementer, or reviewer;
- execution configuration, such as model and reasoning effort;
- authority, such as read-only or workspace-writing access.

This makes the roster the ontology through which every task must pass. Work is classified into predefined professional roles before the parent has derived the actual evidence boundaries and deliverables. A generic reviewer is selected instead of generating verification around the concrete failure mode. Model-tier routing becomes the center of the workflow even when coordination shape is the more consequential decision.

Native [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md) already support task-specific prompts. V2 therefore focuses the skill on the part that provides additional value: constructing, evolving, and integrating a useful multi-task workflow. It does not claim to introduce a new spawning mechanism.

## Governing principle

> Use the minimum structure that materially improves coordination, safety, or confidence, and otherwise let the parent exercise judgment.

The skill must be strict only where looseness creates material risk or makes the workflow untrustworthy. It should not encode taxonomies, forms, or gates merely because they are possible to describe.

### Required structure

- Confirm that the request benefits from a coordinated multi-task workflow.
- Keep an evolving work graph owned by the parent.
- Give each delegated agent a clear objective, relevant context, bounded scope, and expected result.
- Keep spawning, authority, synthesis, and final accountability with the parent.
- Inspect actual evidence and workspace state rather than trusting summaries alone.
- Avoid unsafe overlapping writes and unsupported runtime claims.

### Parent judgment

The parent decides proportionally how to decompose, schedule, retry, replan, verify, communicate, and stop. It may omit ceremony that does not improve the current workflow.

## Goals

- Coordinate substantial engineering requests that contain multiple meaningful work packages, dependencies, or evidence-driven waves.
- Generate agents around project-specific deliverables rather than hardcoded roles.
- Preserve a clean parent context by delegating noisy or independent work and receiving concise results.
- Adapt the work graph as evidence changes the plan.
- Use the smallest useful coordination structure and avoid unnecessary agents.
- Support safe parallel read work and an advanced isolated-worktree route for qualified parallel writes.
- Make orchestration understandable through concise updates and an optional HTML work-graph visualization.
- Compose with specialized skills rather than duplicating them.
- Keep the native implementation small while preserving a future execution-layer boundary.
- Evaluate whether the workflow improves real outcomes instead of validating prose compliance alone.

## Non-goals

- Do not invoke the skill merely because one subagent would be helpful.
- Do not create agents to fill predefined roles or software-development phases.
- Do not require a particular parent or child model.
- Do not claim deterministic per-spawn model, reasoning, or sandbox selection in native mode.
- Do not let child agents recursively create an untracked agent tree.
- Do not maximize agent count, parallelism, graph size, test count, or documentation volume.
- Do not create graph files during ordinary use.
- Do not make visualization, worktrees, or persistent workflow records mandatory.
- Do not build a task database, persistent orchestration service, custom spawning daemon, Wayfinder wrapper, or App Server adapter in v2.
- Do not replace applicable domain or process skills.
- Do not preserve the v1 named roster as an alternate active routing path.

## Core concepts

### Work graph

The parent's current representation of the coordinated work. Nodes are meaningful work packages; edges express dependencies, evidence flow, integration, or verification relationships. The graph may change as work proceeds.

In normal use, the graph lives in the parent's plan and conversation state. It is materialized as data only when visualization, explicit export, or a future executor needs it.

### Work node

A coherent, independently useful assignment with an expected deliverable and enough substance to justify delegation. A node is not an agent role. The parent generates an agent for a node only when delegation offers a concrete benefit.

### Wave

A set of currently ready nodes that can proceed without waiting for unfinished dependencies. The parent integrates a wave's results before deciding what to run next.

### Executor

The mechanism that launches and observes a work node. V2 uses native Codex subagents. Future executors may use App Server, Wayfinder, or another supported runtime without changing the work-graph model.

## Activation

Use two gates so automatic discovery does not force unnecessary orchestration.

### Discovery gate

The skill description should target substantial engineering design, planning, implementation, debugging, refactoring, migration, or review that appears to contain multiple interacting work packages or successive evidence-driven stages.

Negative triggers include:

- a task the parent can complete directly;
- one useful subagent assignment;
- one explorer followed by parent work;
- one implementation followed by one ordinary review;
- a small flat set of obvious checks;
- repetitive work better handled as one batch operation;
- any request where coordination overhead exceeds the expected benefit.

### Runtime gate

After bounded inspection, the parent confirms that the request has an orchestration-shaped workflow. Activation normally requires coordination across multiple meaningful nodes, dependencies, parallel branches, or successive waves whose later work depends on earlier evidence.

Three meaningful work packages or two evidence-driven waves are useful heuristics, not hard thresholds. Workflow structure and expected coordination value control the decision.

If the runtime gate fails:

- an automatic invocation quietly returns to ordinary parent behavior;
- an explicit invocation reports briefly that orchestration is unnecessary;
- no work graph artifact, visualization, or orchestrated agent set is created.

Explicit invocation requests an orchestration assessment. It does not force delegation.

## Architecture

### Parent-owned orchestration

The parent:

- interprets the user's objective and applicable instructions;
- performs only enough initial inspection to form useful work boundaries;
- creates and evolves the work graph;
- maintains settled, delegated, parent-owned, and user-reserved decisions as needed;
- decides which nodes are ready and worth delegating;
- generates each agent's assignment and relevant context;
- creates every subagent directly;
- integrates returned evidence and actual workspace changes;
- decides whether to replan, verify, continue, or stop;
- owns approvals, user communication, and final acceptance.

### Dynamic agents

An agent is generated for a specific work node after the parent understands why that node exists. Its identity should describe the work product when a label is useful, such as `trace-auth-state` or `test-migration-rollback`, rather than a permanent title such as senior engineer or reviewer.

Generated agents may make reversible local decisions necessary to complete their assignment. They may not redefine the overall objective, create sibling tasks, change protected decisions, or expand their authority. They may recommend graph changes in their result; the parent decides whether to act on them.

### Flat topology

Use a hub-and-spoke topology. All spawning remains with the parent, and generated agents do not spawn descendants. Parent-mediated communication is the default.

Agents may communicate directly only when the parent authorizes a specific exchange that materially helps an existing node. Such communication does not transfer task ownership or create new work.

Use depth one when the runtime can enforce it. Concurrency remains a parent decision within the active runtime's limits rather than a second hardcoded skill limit.

## Progressive workflow

1. Read applicable user, project, and skill instructions.
2. Inspect enough context to determine whether the runtime gate passes.
3. Establish the objective, acceptance criteria, important decisions, and initial graph.
4. Identify the ready nodes that provide the greatest current value.
5. Generate proportional assignments and delegate the useful nodes.
6. Wait for the required results and inspect their evidence or workspace effects.
7. Integrate accepted results into the parent's understanding and active workspace.
8. Add, remove, split, merge, or supersede nodes when evidence changes the plan.
9. Generate the next wave only when it remains useful.
10. Verify the integrated outcome and stop when acceptance criteria are satisfied and more delegation would add only marginal value.

The parent should not invent a complete agent tree upfront. It may establish a broad initial plan, but it creates only the assignments that are ready and justified.

## Decomposition and scheduling heuristics

These are judgment aids, not mandatory algorithms.

### Useful node shape

A useful node normally has:

- one coherent deliverable;
- a bounded evidence, file, or subsystem scope;
- acceptance that can be assessed independently;
- enough work to justify context transfer;
- limited dependence on another agent's unfinished reasoning.

Split work when parts rely on disjoint primary evidence, can proceed independently, or require materially different authority or verification. Merge work when assignments repeatedly inspect the same context or cannot produce useful results independently.

Avoid both broad prompts such as `review the backend` and artificial fragmentation such as one agent per file.

### Scheduling preference

Prefer work that:

1. tests assumptions capable of invalidating the plan;
2. unblocks the most downstream work;
3. reduces high-impact or expensive-to-reverse risk;
4. benefits from independent parallel execution;
5. completes routine implementation or cleanup.

This is an uncertainty-first preference, not a fixed queue.

### Bounded graph evolution

The parent may evolve the graph autonomously when changes are necessary to satisfy the existing request. Record material changes in the user-visible ledger. Pause when graph expansion changes the authorized scope, risk, expected commitment, external effects, or user-visible deliverable materially.

There is no arbitrary total-node limit. Runtime concurrency and the rule against child spawning bound active fan-out. The parent stops when acceptance is achieved and additional nodes would serve curiosity rather than the objective.

## Assignment construction

Use a hybrid context model. Supply the agent with the objective, relevant known facts, settled decisions, scope, authority, and expected evidence, while allowing it to inspect the permitted project area rather than attempting to preload every relevant file.

An assignment should contain only the detail needed for reliable execution. Depending on the node, useful elements include:

- objective and expected deliverable;
- relevant facts and decisions;
- permitted files, subsystem, evidence, or worktree;
- local choices the agent may make;
- write or external-action authority;
- acceptance or verification expectations;
- conditions that should return control to the parent;
- desired result shape.

For a straightforward node, this may be two concise sentences. For a risky cross-system change, it may be a detailed contract. Do not require agents to repeat obvious boilerplate.

### Capability intent

When useful, describe model-neutral needs such as demanding reasoning, low-latency exploration, large-context reading, or read-only execution. Treat these as intent rather than proof of the runtime configuration.

Do not tie work nodes to Sol, Terra, Luna, High, or another model name in native v2. Do not report a child model, effort, or permission mode unless the active runtime exposes admissible evidence for it.

## Native execution and future control

### Native v2

Native subagent spawning dynamically controls the task prompt but does not expose deterministic per-spawn model, reasoning-effort, or sandbox arguments to the skill. Unpinned execution may inherit session configuration or be selected by the Codex runtime.

V2 therefore:

- uses generic native subagents;
- accepts the model and effort supplied by the active runtime;
- inherits the active runtime's real permission ceiling;
- treats narrower behavioral instructions as policy unless mechanically enforced;
- reports requested capabilities separately from observed settings when that distinction matters.

### Future execution layer

[Codex App Server](https://learn.chatgpt.com/docs/app-server.md) supports per-thread or per-turn execution overrides and streamed lifecycle events. A future App Server or Wayfinder adapter may consume work nodes, apply exact supported settings, and write observed runtime data back to the graph.

The stable conceptual handoff is:

```text
parent reasoning -> work graph and assignment -> executor -> result and evidence
```

The v2 implementation must not depend on the future adapter or simulate guarantees it does not have.

## Communication and results

### Parent-mediated communication

Agents return results to the parent. The parent reconciles conflicting claims, curates facts for later waves, and prevents one agent's unsupported assumption from spreading directly through the workflow.

### Result shape

Every result must communicate its deliverable and supporting evidence. When useful, the assignment may suggest a concise envelope such as:

```text
Status
Deliverable
Claims and evidence
Files changed
Verification performed
Unresolved risks or decisions
Suggested graph changes
```

This is a reporting aid, not a rigid schema. Native subagents return ordinary final text. The parent validates the result and normalizes only the information needed for the active graph or visualization.

For writing nodes, inspect the actual diff and run appropriate checks. The final message does not transfer or prove filesystem changes.

## Workspace mutation

### Shared-workspace route

Parallelize independent read-heavy work when useful. In one shared checkout, allow only one active writing agent at a time unless the parent can rely on a stronger isolation mechanism.

Serialization is a safety default, not a permanent role distinction. A generated agent receives write authority only when its node requires it.

### Advanced isolated-worktree route

Allow parallel writers through [Git worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees.md) when all of the following are true:

- the project is a usable Git repository;
- the starting commit and relevant user changes are represented safely;
- the nodes are genuinely independent;
- file, subsystem, generated-output, schema, lockfile, and integration ownership are clear;
- each agent can work in an explicitly assigned worktree and branch;
- a parent-owned integration step and combined verification are planned.

The parent creates a separate worktree for each qualified writing node, gives the agent its absolute working path and ownership boundary, and inspects the resulting commit or diff. Integrate results in dependency order. A semantic conflict triggers replanning instead of blind resolution.

Dependent writes remain wave-based. Shared services, ports, databases, caches, and generated artifacts also count as possible overlap even when source files differ.

Do not remove a worktree or branch while it contains unintegrated or uncertain work. Keep cleanup proportional and report retained artifacts when they matter.

## Verification

Every producing agent checks its own deliverable in proportion to the work. The parent then evaluates the returned evidence and integrated state.

Generate an independent verification node only when independence materially improves confidence, such as for cross-system behavior, ambiguous root causes, security boundaries, persistence, concurrency, migrations, or expensive-to-reverse decisions. Configure that node around the concrete failure mode rather than a generic reviewer identity.

Examples include attempting to falsify an idempotency guarantee, checking rollback safety, tracing authorization bypass paths, or testing compatibility assumptions.

Routine or mechanically verified work does not automatically receive a second agent. Applicable project checks and specialized verification skills remain authoritative.

## Authority and recovery

Maintain a decision register only to the degree it helps the current workflow. Distinguish as needed:

- settled decisions agents may not reopen;
- local decisions delegated to a node;
- coordination decisions owned by the parent;
- decisions reserved for the user.

Return to the user before materially changing scope, foundational architecture, public contracts, persistent schemas, security boundaries, core dependencies, destructive behavior, or other expensive-to-reverse commitments when those choices are not already authorized.

Do not impose a formal failure taxonomy. Preserve only the safety-critical principles:

- inspect actual workspace state before retrying failed write work;
- do not blindly retry operations with uncertain external side effects;
- treat evidence that disproves the plan as useful input and replan;
- request new authority when recovery exceeds the approved objective or permissions.

Whether to retry, revise, replace, split, abandon, or investigate further remains parent judgment.

## Visibility

### Default workflow ledger

When orchestration activates, give the user a concise initial view of why it qualifies, the meaningful work packages, important dependencies, write mode, and completion criteria.

After each material wave, report completed outcomes, accepted evidence, graph changes, blockers, and why more work remains. Do not expose every generated prompt or flood the conversation with routine node transitions.

At completion, focus on:

- the project outcome;
- important decisions;
- meaningful verification;
- unresolved risks or blocked items;
- material deviations from the initial graph;
- the visualization link when enabled.

Do not list every agent or node unless it helps explain the result.

### Optional HTML work graph

Offer an advanced, opt-in visualization route. When enabled:

1. Materialize the active graph as ephemeral structured data in a Codex-owned artifact location.
2. Generate a self-contained HTML file through a deterministic renderer bundled with the skill.
3. Update the data and HTML at meaningful workflow events such as assignment, completion, blocking, failure, integration, and replanning.
4. Link the artifact in user updates and the final response.

The visualization may show:

- waiting, ready, running, completed, blocked, failed, or superseded nodes;
- dependency, evidence, integration, and verification edges;
- task-derived agent labels;
- current wave and node ownership;
- read or write authority;
- worktree and branch when applicable;
- acceptance and verification status;
- concise evidence and reasons for graph changes;
- requested capabilities and observed runtime settings without conflating them.

Node details may include the assignment, result summary, checks, escalation history, and integration outcome. Exclude secrets, raw chain-of-thought, excessive logs, and private content unnecessary for troubleshooting.

The HTML must use no external network dependency and must safely escape inserted content. The graph data, not the HTML, is the source of truth while visualization is active. Persistent export into the project occurs only when explicitly requested.

The native renderer updates at parent-observed workflow events rather than promising continuous live state. A future App Server executor may supply more granular events without changing the graph concept.

## Composition with other skills

The orchestrator is a meta-workflow. It owns work decomposition, scheduling, coordination, and synthesis. Applicable specialist skills continue to govern their domains.

When a node clearly matches another skill, the parent includes that skill in the assignment or otherwise ensures its process applies. The orchestrator must not weaken specialized safety, validation, or artifact requirements.

Examples include document, spreadsheet, browser, GitHub, debugging, testing, or deployment workflows. Their outputs return through the parent-managed graph like any other node result.

## Skill package

Keep v2 lightweight and progressively disclosed.

The intended package contains:

- a concise `SKILL.md` with activation, runtime gate, core workflow, and navigation;
- short references for dynamic delegation, verification and authority, and advanced routes;
- a deterministic optional work-graph renderer and only the assets it requires;
- UI metadata consistent with the revised trigger description.

Do not add a task database, background service, telemetry framework, persistent audit journal, or non-native executor.

Exact reference boundaries and renderer language are implementation decisions. The core instructions should stay high-freedom because decomposition and recovery depend on context; the visualization renderer should be low-freedom because escaping and deterministic output are fragile.

## Migration from v1

- Remove the six named custom-agent profiles from the active v2 design.
- Remove model-tier and named-role routing from skill instructions and documentation.
- Remove the Ultra mission-orchestrator path and the need for depth-two delegation.
- Use a flat parent-owned topology; recommend depth one where runtime configuration is appropriate, but do not require the skill to overwrite environment-owned settings.
- Do not require a specific parent model, reasoning effort, permission profile, or thread cap.
- Preserve the v1 implementation in Git history and describe the conceptual migration briefly.
- During later installation, compare existing personal agent files and configuration before changing them. Never silently delete or overwrite unrelated personal configuration.

V1 profiles should not remain as optional active routes because doing so would obscure which orchestration model is being evaluated.

## Lightweight comparative evaluation

Evaluate v2 with representative scenarios rather than a large compliance harness.

Compare:

1. ordinary Codex behavior;
2. the v1 role-based orchestrator;
3. the v2 dynamic orchestrator.

Include scenarios where:

- a direct task or one-subagent task does not activate v2;
- a small flat parallel task avoids excessive structure;
- a substantial multi-wave task creates a coherent graph;
- early evidence adds, removes, or supersedes later nodes;
- generated assignments avoid duplicated investigation;
- shared-workspace writers serialize safely;
- qualified independent writers use isolated worktrees and integrate coherently;
- verification targets a real failure mode rather than invoking a generic reviewer;
- optional visualization matches the parent's actual workflow state;
- the final integrated outcome satisfies the project objective with reasonable overhead.

Record observable quality, unnecessary delegation, duplicated work, graph changes, elapsed time, token or usage data when defensibly available, verification quality, and user-facing clarity. Use the results to refine instructions; do not treat a small scenario set as a statistical cost or quality proof.

## Acceptance criteria

V2 is ready for hands-on use when:

- its description avoids triggering for direct and one-subagent work;
- the runtime gate can stand down without ceremony;
- all delegated agents are generated from concrete work nodes rather than a named roster;
- the parent retains the graph, all spawning, decisions, synthesis, and final accountability;
- work proceeds in adaptive waves and can replan from evidence;
- assignments use proportional context and structure;
- native mode makes no unsupported model, effort, or sandbox claims;
- shared-workspace writes are safe and the isolated-worktree route is bounded;
- verification agents are risk-specific and optional;
- normal use creates no graph files;
- the opt-in renderer produces a safe, self-contained, accurate HTML graph;
- specialized skills compose cleanly with generated nodes;
- final reporting is outcome-focused and proportional;
- the package remains small enough to read, revise, and forward-test without a separate orchestration service;
- the lightweight comparative evaluation exposes no material regression that remains unresolved.

## Deferred work

- Exact per-node model and reasoning selection through App Server.
- Mechanically enforced per-node sandbox or permission profiles.
- Wayfinder integration.
- Live event-driven visualization.
- Persistent graph storage, cross-session recovery, or workflow databases.
- Automated performance dashboards or statistical routing claims.
- General parallel-write scheduling beyond isolated Git worktrees.
- Remote or distributed executors.

These remain compatible extensions, not requirements for v2.
