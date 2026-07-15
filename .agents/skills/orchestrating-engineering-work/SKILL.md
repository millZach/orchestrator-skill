---
name: orchestrating-engineering-work
description: Coordinate substantial engineering design, planning, implementation, debugging, refactoring, migration, or review that contains multiple interacting work packages, dependencies, parallel evidence branches, or successive evidence-driven waves. Do not use for a task the parent can complete directly, one useful subagent, one explorer followed by parent work, one implementation plus ordinary review, a small flat set of checks, repetitive batch work, or any request where coordination overhead exceeds its value.
---

# Orchestrating Engineering Work

Coordinate project-specific work packages while keeping decisions, spawning, integration, verification, and user communication with the parent. Use the minimum structure that materially improves coordination, safety, or confidence.

## Pass the runtime gate

1. Read applicable user and project instructions.
2. Inspect only enough context to identify meaningful work boundaries, dependencies, and uncertainty.
3. Confirm that coordinating multiple nodes or evidence-driven waves adds concrete value. Treat three meaningful nodes or two waves as heuristics, not thresholds.
4. If the gate fails, return to ordinary parent behavior without creating a graph artifact or agent set. If the user invoked the skill explicitly, report the stand-down briefly.

Explicit invocation requests an orchestration assessment; it does not force delegation.

## Establish the work graph

Keep the graph in the active plan and conversation state unless the user opts into visualization or export. Track only what helps the current task:

- the objective and acceptance criteria;
- meaningful work nodes and their expected deliverables;
- dependency, evidence, integration, or verification edges;
- waiting, ready, running, completed, blocked, failed, or superseded state;
- settled, parent-owned, locally delegated, or user-reserved decisions;
- read/write authority and integration ownership when mutation is involved.

Give the user a concise initial ledger: why orchestration qualifies, the main work packages and dependencies, the write mode, and completion criteria. Do not invent a complete agent tree up front.

## Execute adaptive waves

1. Prioritize ready work that can invalidate assumptions, unblock downstream nodes, reduce expensive risk, or benefit from independent execution.
2. Delegate only nodes for which context isolation, parallel evidence, or focused ownership is useful. Read [dynamic delegation](references/dynamic-delegation.md) before assigning a node.
3. Create every agent directly from the parent. Keep the topology flat; do not authorize generated agents to spawn descendants or create sibling work.
4. Wait for the evidence required by the current wave. Inspect returned artifacts, diffs, checks, and actual workspace state instead of trusting summaries alone.
5. Integrate accepted results. Add, remove, split, merge, or supersede nodes when evidence changes the plan.
6. Report material outcomes, graph changes, blockers, and why another wave remains useful.
7. Stop when acceptance criteria are satisfied and more delegation would add only marginal value.

Use parent-mediated communication by default. Authorize a specific direct agent exchange only when it materially helps existing nodes; do not transfer ownership through that exchange.

## Control authority and verification

Read [verification and authority](references/verification-and-authority.md) before write work, risky decisions, retries, or independent verification. In a shared checkout, allow only one active writer at a time. Use the isolated-worktree route only when its stricter conditions are met.

Let generated agents make reversible local choices within their assignment. Keep approvals and changes to scope, foundational architecture, public contracts, persistent schemas, security boundaries, core dependencies, destructive behavior, and other expensive-to-reverse commitments with the parent or user as appropriate.

Generate an independent verification node only when independence materially improves confidence. Shape it around a concrete failure mode, not a generic reviewer role.

## Respect the execution boundary

Use native Codex subagents as the executor. Supply task-specific prompts and accept the model, reasoning effort, and permission ceiling provided by the active runtime.

Describe requested capabilities such as demanding reasoning, low-latency exploration, large-context reading, or read-only behavior when useful. Do not claim a child model, effort, sandbox, or mechanically enforced restriction unless the runtime exposes admissible evidence. Keep requested capabilities separate from observed settings.

## Use advanced routes only when needed

Read [advanced routes](references/advanced-routes.md) only for isolated parallel writers or an explicitly requested HTML work graph. Normal use creates no graph files, persistent workflow record, task database, or background service.

## Complete proportionally

Report the integrated outcome, important decisions, meaningful verification, unresolved risks or blocked items, and material deviations from the initial graph. Mention the visualization link when enabled. Do not list every node or agent unless it helps explain the result.
