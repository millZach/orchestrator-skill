# Delegation

Delegate only when the handoff saves context, adds independent evidence, or gives the work to a meaningfully better-suited model.

## Work contract

Every assignment states:

- objective and acceptance criteria;
- allowed files or subsystem;
- settled decisions and decisions the worker may make;
- read or write authority;
- verification approach: a code tier and exact checks for change work, or evidence and inspection steps for read-only work;
- escalation conditions;
- expected result and evidence format.

## Coordination

- Parallelize independent read-only exploration, research, and review when useful.
- Allow only one workspace-writing agent at a time in v1.
- Give each new writer the current workspace state after the previous writer finishes.
- Keep the High governor responsible for requirements, permissions, protected decisions, and final acceptance.
- Let Ultra own only its contracted mission; return control after synthesis.

## Mission bounds

- Default to one Ultra mission per user request.
- Allow at most four Ultra child agents.
- Retry once only for an idempotent transient failure with no uncertain side effect.
- Stop when the contracted workstreams and synthesis are complete; curiosity does not extend the mission.

## Approval boundaries

Stop for the user before changing foundational architecture, public contracts, persistent schemas, security boundaries, core dependencies, destructive operations, or authorized scope. Escalation is not approval.

## Failure handling

Preserve partial user work, inspect the actual state, and replan from current evidence. Do not silently omit required review, retry uncertain external mutations, or enter an unbounded retry loop.
