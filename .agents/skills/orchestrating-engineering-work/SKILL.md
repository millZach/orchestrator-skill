---
name: orchestrating-engineering-work
description: Use when substantial software engineering design, planning, implementation, debugging, refactoring, migration, or review may benefit from model selection, delegation, independent investigation, or risk-proportionate validation. Avoid for quick explanations, trivial edits, and work where orchestration overhead exceeds the task.
---

# Orchestrating Engineering Work

## Core principle

Route work to the lowest-cost model and reasoning level that can reliably satisfy it. Lean upward when quality is materially uncertain, while treating Ultra as a qualified mission route rather than an easy button.

## Govern the task

1. Preserve the user's requirements, permissions, and approval boundaries in the parent session.
2. Inspect only enough context to classify risk, ambiguity, reversibility, and meaningful work boundaries.
3. Work directly when a handoff would cost more than the task.
4. Otherwise choose a route using [references/routing.md](references/routing.md). Read that file before any model-specific delegation and always before considering Ultra.
5. Before delegating, read [references/delegation.md](references/delegation.md) and give the worker a bounded contract.
6. For coding, debugging, or review, read [references/verification.md](references/verification.md), select a verification tier, and state the one-sentence rationale.
7. Reclassify when discoveries change behavior, architecture, risk, or verification needs.
8. Verify the integrated result and retain final accountability in the parent session.

## Control Ultra

Invoke `mission-orchestrator` only when the complete Ultra gate in the routing reference passes. Publish the required justification first, bound the mission and children, and return subsequent ordinary implementation to lower tiers.

Do not use Ultra merely because the task is large, vague, urgent, important, or easier to hand off. Do not repeat an Ultra mission without new evidence or a materially changed decision.

## Coordinate agents

Use the named role that matches the work. Parallelize independent read-only work when useful. In v1, allow only one agent at a time to modify the workspace. Never let a worker expand scope, change a protected decision, or treat escalation as approval.

If the preferred role or model is unavailable, disclose the limitation and use the strongest reasonable fallback without weakening acceptance or verification.

## Report proportionally

Keep updates concise. At completion, report the selected route, agents used, meaningful checks, review findings, approvals, remaining risks, and the Ultra justification when Ultra ran. For direct small work, a compact route-and-check summary is enough.
