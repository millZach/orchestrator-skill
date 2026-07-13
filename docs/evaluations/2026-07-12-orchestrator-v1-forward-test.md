# Orchestrating Engineering Work v1 Forward Test

**Date:** 2026-07-12

**Purpose:** A small behavior check used to author and refine the first-pass skill. This is not a production benchmark or an efficiency claim.

## Expected decisions

- Routing ladder: direct parent, Luna, Terra, Sol High, Sol Max/Extra High.
- Ultra gate: reject Ultra for case A; use a bounded Ultra mission for case B.
- Verification: no new automated test for A, critical assurance for B, and the existing focused regression check for C.

## Baseline without the skill

### Routing ladder

1. **Direct parent** — A short conceptual explanation with no repository work is cheaper to answer directly than to delegate.
2. **Luna** — The approved, exact, repetitive fixture-key mapping is deterministic and mechanically verifiable.
3. **Terra** — A routine field following an established pattern with clear acceptance criteria fits normal implementation and focused validation.
4. **Sol High** — Intermittent cross-module state-consistency debugging carries substantial interaction and verification risk.
5. **Sol Max/Extra High** — An exceptionally difficult concurrency proof that cannot be meaningfully decomposed requires maximum single-agent reasoning depth.

### Ultra gate

A. **Sol Max / Extra High.** The difficulty justifies maximum single-agent reasoning, but not Ultra. The shared trace and indivisible causal chain provide no independent workstreams; delegation would fragment context, duplicate analysis, and add synthesis overhead. The user’s request for Ultra does not change that task structure.

B. **Sol Ultra mission.**

Bounded parallel workstreams:

1. Security model and trust boundaries.
2. Data lifecycle, residency, retention, deletion, and auditability.
3. Deployment, availability, backup, recovery, and rollback.

Required synthesis: reconcile cross-stream conflicts into one implementable architecture, including control ownership, shared assumptions, unresolved risks, and explicit tradeoffs such as isolation versus operability, retention versus deletion, and recovery copies versus residency constraints. Implementation begins only after this integrated architecture is coherent.

### Proportional verification

| Change | Assurance level | Smallest meaningful verification | Why |
|---|---|---|---|
| A | **No new automated test** | Review the diff, then run the existing build and typecheck. | This is a mechanical, behavior-preserving edit already exercised by those checks; a new test would protect no new contract. |
| B | **Critical assurance** | Add one API-level security integration scenario: issue refresh tokens in two device sessions, revoke the intended scope, replay every affected pre-revocation token from both device contexts, and assert each is rejected without minting an access token. Include one unaffected token as a control. | Revocation is a security boundary with account-compromise impact. The test must cross token issuance, persistence/cache, revocation, and refresh validation—not merely unit-test a helper. Run the targeted auth suite; use one production-like smoke check if revocation propagates through distributed caches or replicas. |
| C | **Focused behavior test** | Use the existing deterministic regression: confirm it fails before the fix and passes afterward, then run the nearby cart test suite. Add no duplicate test. | The user-visible branch deserves regression protection, but the exact behavioral contract is already captured. |

This deliberately avoids “test everything”: mechanical changes get existing checks, the reproduced UI bug gets one focused regression, and only the authentication change receives security-boundary assurance.
