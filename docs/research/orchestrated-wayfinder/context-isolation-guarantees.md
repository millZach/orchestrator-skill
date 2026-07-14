# Context-Isolation Guarantees

Research for [Determine measurable context-isolation guarantees](https://github.com/millZach/orchestrator-skill/issues/8).

## Resolution

Orchestrated Wayfinder can honestly promise bounded transcript isolation and bounded information flow. It cannot promise a clean-room environment, exact prompt composition, semantically lossless compaction, complete cross-agent token telemetry, or a quantified token reduction.

Every non-research ticket must be opened in a new Codex root task rather than resumed or forked from the charting task. That task receives a fresh local governor, claims exactly one ticket, and communicates with other ticket sessions only through GitHub.

The charting task may spawn research subagents only. Each research child receives one ticket-scoped contract with the minimum necessary context. When the runtime exposes context-fork controls, use `fork_turns="none"` or the smallest sufficient bounded history rather than the unbounded default.

A research child returns a bounded resolution envelope containing the ticket, conclusion, evidence or artifact links, unresolved uncertainty, and requested state transition. Detailed notes and raw logs remain in the child thread or ticket.

## Evidence boundaries

### Documented

- Separate tasks keep their own transcript, context, messages, results, and goal.
- Subagents perform their own model and tool work in separate agent threads.
- Main tasks collect summaries or results from subagents.
- Supported clients expose subagent activity for inspection and steering.
- Subagents consume more tokens than comparable single-agent work.
- CLI status and JSON output expose some current-task or per-turn usage information.

### Not clean-room isolation

Separate tasks may still share repository files, project instructions, configuration, connected sources, and memories. A fresh task is a separate transcript, not an isolated execution environment. Ticket sessions must still load only the low-resolution map, claimed ticket, and necessary linked decisions.

### Current-session callable behavior

The current collaboration surface supports bounded initial-history inheritance with `fork_turns`, plus messaging, follow-up, interruption, listing, and waiting inside one active agent tree. It does not establish a communication channel between independently opened root tasks.

### Unknown or unproven

- Exact prompt assembly and whether every child event is excluded from every parent prompt.
- Complete parent-plus-child token telemetry across Desktop, CLI, and IDE.
- Failed and aborted full-tree usage.
- Semantic fidelity of manual or automatic compaction.
- Verified child model and reasoning identity in the current spawn interface.
- Equivalent machine-readable context telemetry on all Codex surfaces.

## Normative constraints

- Use a new root task for every non-research ticket.
- Use one minimally seeded child thread per charting-time research ticket.
- Keep raw child work outside the charting transcript.
- Use GitHub as the only bridge between separate ticket sessions.
- Checkpoint material decisions and evidence before compaction or task termination.
- Treat compaction as an optimization, not durable memory or a substitute for a fresh task.
- Keep provisional routes abstract and advisory until runtime-native evidence verifies the active model and effort.
- Never accept model self-report as proof.
- Validate every Codex surface independently; do not copy a CLI pass to Desktop or IDE.

## Validation gaps

Before stronger claims, add surface-specific probes for:

- New-task versus resume/fork transcript topology.
- Exact history supplied by child context-fork controls.
- Root rollouts containing one final envelope but not raw child tool events.
- Parent and child model/reasoning identity.
- Completed, failed, retried, and aborted full-tree usage.
- Desktop and IDE context-capacity telemetry.
- Manual and automatic compaction lifecycle events.

The repository contains a Phase 0 capability plan but no published capability matrix. Until those probes run, surface-specific identity, telemetry, and nested-route claims remain unknown.

## Sources

- [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Projects, chats, and tasks](https://learn.chatgpt.com/docs/projects)
- [Long-running work](https://learn.chatgpt.com/docs/long-running-work)
- [Models](https://learn.chatgpt.com/docs/models)
- [Adaptive Engineering Orchestrator Design](https://github.com/millZach/orchestrator-skill/blob/master/docs/superpowers/specs/2026-07-12-adaptive-engineering-orchestrator-design.md)
- [Phase 0 Capability Proof Plan](https://github.com/millZach/orchestrator-skill/blob/master/docs/superpowers/plans/2026-07-12-phase-0-capability-proof.md)
