# Verification and Authority

Keep final accountability with the parent. Scale verification and decision tracking to the risks that matter in the current workflow.

## Verify integrated evidence

Require each producing agent to check its deliverable proportionally. Then inspect its evidence and the integrated state from the parent.

Create an independent verification node only when independence materially improves confidence, such as for cross-system behavior, ambiguous root causes, security boundaries, persistence, concurrency, migrations, or expensive-to-reverse decisions. Give it a falsifiable target—for example, attempt to bypass authorization, disprove idempotency, exercise rollback, or trace a compatibility boundary.

Do not add an agent merely to perform a generic review. Routine work that is mechanically covered by project checks does not automatically need independent verification. Applicable testing, security, deployment, or other specialist skills remain authoritative.

## Protect workspace mutation

In one shared checkout, allow only one active writing agent at a time. Parallelize independent read-heavy work when useful. Give a writer current workspace context after earlier work is integrated, and inspect actual state before retrying failed writes.

Treat files, generated output, schemas, lockfiles, services, ports, databases, caches, and other shared resources as possible overlap. Use [the isolated-worktree route](advanced-routes.md#isolated-parallel-writers) only when every qualification is satisfied.

## Keep decisions at the right level

Track distinctions only when useful:

- settled decisions that agents may not reopen;
- reversible local decisions delegated to a node;
- coordination and integration decisions owned by the parent;
- approvals and material commitments reserved for the user.

Return to the user before materially changing scope, foundational architecture, public contracts, persistent schemas, security boundaries, core dependencies, destructive behavior, external effects, or another expensive-to-reverse commitment that is not already authorized.

## Recover from evidence and failure

- Treat evidence that disproves the plan as useful input; update the graph.
- Preserve partial user work and inspect the actual workspace before retrying.
- Do not blindly repeat an operation with uncertain external side effects.
- Retry, revise, replace, split, or abandon a node according to current evidence rather than a fixed failure taxonomy.
- Request new authority when recovery exceeds the approved objective or permissions.

Stop when acceptance is achieved. Do not extend the graph for curiosity, test count, maximal parallelism, or documentation volume.
