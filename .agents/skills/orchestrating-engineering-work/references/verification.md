# Proportional Verification

Choose the verification tier before editing and raise it when discoveries increase risk.

Higher-risk tiers take precedence. Tier 0 is prohibited for bug fixes and for changes involving authentication, authorization, persistence, migrations, concurrency, money, destructive operations, external contracts, or critical user journeys.

## Tier 0 — existing verification

Add no new automated test when behavior does not change or an existing deterministic check directly exercises the changed behavior. Run the smallest relevant existing build, typecheck, lint, test, or smoke inspection.

Examples: copy changes, imports, private renames, generated output, trivial wiring, and behavior-preserving mechanical transformations.

## Tier 1 — focused behavior

Use one focused behavioral check for changed branching, validation, state transitions, error handling, or a reproduced bug. An existing deterministic regression test is sufficient when it directly reproduces the issue; do not add a redundant test merely to make it new.

## Tier 2 — critical assurance

Use focused tests plus the appropriate integration, end-to-end, migration, security, or manual QA for authentication, authorization, persistence, concurrency, money, destructive operations, external contracts, and critical user journeys.

## Test-value rules

- Test observable application behavior, not language or framework guarantees.
- Do not write tests for trivial arithmetic, assignments, getters, or type-enforced wiring.
- Extend the nearest useful test before creating another suite.
- Prefer one valuable integration test over many implementation-detail unit tests.
- Do not optimize for line coverage or test count.
- No new automated test never means no verification.

## Review

- Tier 0 mechanical work does not automatically need an independent agent.
- Routine substantial work may receive Sol High review.
- Complex, security-sensitive, or cross-system work receives independent Sol High review.
- Ultra reviews architecture or milestones only when the normal Ultra gate passes; Ultra does not review every feature.
