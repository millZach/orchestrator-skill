# Dynamic Delegation

Generate an agent for a concrete work node, never to fill a permanent role or workflow phase.

## Shape useful nodes

Prefer a node with one coherent deliverable, bounded primary evidence or subsystem scope, independently assessable acceptance, enough substance to justify context transfer, and limited reliance on unfinished reasoning elsewhere.

Split work when parts use disjoint evidence, can proceed independently, or require different authority or verification. Merge work when assignments repeatedly inspect the same context or cannot return useful results alone. Avoid both broad prompts such as `review the backend` and one-agent-per-file fragmentation.

Delegate only when the handoff saves parent context, obtains useful independent evidence, enables safe parallelism, or gives a meaningful deliverable focused ownership.

## Construct the assignment

Supply proportional context. Include what is necessary for reliable execution, such as:

- the objective and expected deliverable;
- relevant known facts, settled decisions, and dependencies;
- permitted files, subsystem, evidence, or worktree;
- reversible local choices the agent may make;
- read, write, or external-action authority;
- acceptance and verification expectations;
- conditions that must return control to the parent;
- the useful result shape.

Allow the agent to inspect its permitted project area instead of preloading every file. A straightforward assignment may be two sentences; a risky cross-system assignment may need a detailed contract.

Use a task-derived label when useful, such as `reconcile-policy-evidence` or `test-migration-rollback`. Do not label agents as generic explorers, implementers, architects, or reviewers.

## Preserve a flat topology

Create every agent from the parent and tell it not to spawn descendants, redefine the objective, create sibling work, reopen settled decisions, or expand its authority. Let it recommend graph changes; decide those changes in the parent.

Treat behavioral limits as policy unless the runtime mechanically enforces them. Do not describe a requested restriction as an observed sandbox or permission mode.

## Ask for evidence, not ceremony

Require every result to communicate the deliverable and supporting evidence. Suggest only the fields that help the node, for example:

```text
Status
Deliverable
Claims and evidence
Files changed
Verification performed
Unresolved risks or decisions
Suggested graph changes
```

For a writing node, inspect the actual diff and rerun or evaluate relevant checks. Final text does not prove filesystem changes.

## Schedule in waves

Prefer nodes that test plan-invalidating assumptions, unblock the most downstream work, reduce high-impact risk, benefit from independent execution, or complete routine cleanup—in that order when it improves the current task.

Integrate required results before generating dependent assignments. Replan from evidence rather than completing an obsolete graph. Pause only when graph expansion materially changes authorized scope, risk, expected commitment, external effects, or the user-visible deliverable.
