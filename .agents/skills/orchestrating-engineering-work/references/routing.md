# Routing

Choose the lowest sufficient route, but escalate when a lower route creates a material quality risk.

## Routes

| Route | Use when |
|---|---|
| Direct parent | The task is too small to justify a handoff. |
| Luna Low | Work is deterministic, repetitive, precisely specified, and mechanically verifiable. |
| Terra Medium | Requirements are clear, architecture is established, and focused checks can verify routine work. |
| Sol High | Work crosses modules, carries substantial edge cases, or involves difficult debugging, integration, security, or state consistency. |
| Sol Max/Extra High | One exceptionally difficult problem needs deeper reasoning but is fundamentally indivisible. |
| Sol Ultra | A consequential mission has genuinely independent workstreams and requires substantive synthesis across them. |

Large size, vagueness, urgency, or a request for the "best" model does not by itself justify Ultra.

## Ultra eligibility

Use Ultra only when both are true:

1. At least two workstreams have disjoint primary evidence or inputs and can proceed independently.
2. Their outputs must be reconciled into a consequential architectural, product, multi-system, expensive-to-reverse, or multi-risk decision.

Before Ultra, consider whether High or Max alone, or bounded Terra/High investigation with High synthesis, is sufficient. When eligibility is ambiguous, do not use Ultra.

## Ultra justification

Before invoking Ultra, tell the user:

- the consequential mission;
- the material failure mode of High or Max;
- the independent workstreams and their outputs;
- what synthesis is required;
- why ordinary specialists with High synthesis are insufficient;
- Ultra's bounded deliverable and which later implementation remains with lower tiers.

If any item is missing, keep the route below Ultra.

## Fallbacks

If a preferred model or named agent is unavailable, use the strongest reasonable available alternative, disclose the fallback, and preserve the same scope, authority, and verification requirements. Never claim a model identity that the active surface does not expose.
