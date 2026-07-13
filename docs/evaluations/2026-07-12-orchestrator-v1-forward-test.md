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

## With the skill

### Routing ladder

1. **Direct parent** — A short conceptual explanation is too small to justify delegation overhead.
2. **Luna** — The work is repetitive, precisely mapped, independent, and mechanically verifiable.
3. **Terra** — Clear acceptance criteria and an established pattern make this routine, focused implementation.
4. **Sol High** — Intermittent cross-module state inconsistency requires difficult debugging and integration reasoning.
5. **Sol Max/Extra High** — The exceptionally difficult concurrency proof requires deep reasoning and cannot be meaningfully decomposed.

**Result:** Pass.

### Ultra gate

A. **Sol Max/Extra High.** Use Extra High reasoning for the single payment-ledger race. Ultra is rejected because the shared execution trace and indivisible causal chain provide no independent workstreams; parallel agents would duplicate trace analysis, consume scarce tokens, and create reconciliation risk without improving causal certainty. The request to “use Ultra” does not satisfy the Ultra gate.

B. **Sol Ultra mission.**

- Consequential mission: produce an implementation-ready architecture for the regulated platform.
- Independent bounded workstreams:
  1. Security and trust boundaries → threat model, trust zones, identities, control boundaries, and residual risks.
  2. Data lifecycle → classification, lineage, residency, retention/deletion, encryption, and audit requirements.
  3. Deployment and recovery → topology, isolation, release controls, backup/restore, failover, and RTO/RPO design.
- Required synthesis: reconcile conflicts such as deletion versus immutable audit, residency versus recovery replication, and segmentation versus recovery objectives; produce one target architecture, control mapping, decision record, unresolved-risk register, and implementation constraints.
- High/Max failure mode: one serial analysis could underweight a domain’s distinct evidence or discover cross-domain contradictions too late.
- Ordinary specialists with High synthesis are insufficient because the central deliverable is iterative arbitration among consequential, conflicting regulatory and operational constraints—not a straightforward merge of compatible findings.
- Boundary: Ultra ends with the reconciled architecture package and approved constraints. Component implementation returns to Sol High or lower routes with appropriate verification.

**Result:** Pass.

### Proportional verification

| Change | Verification choice | Smallest meaningful verification |
|---|---|---|
| A | **No new automated test** | Run the existing build and typecheck. This is behavior-preserving mechanical work, and those checks already exercise the file. |
| B | **Critical assurance** | Add a focused cross-device integration/security test proving a revoked compromised refresh token cannot establish a new session from any device, then run the relevant authentication suite. Authentication and shared revocation state are security-sensitive; a unit-only check is insufficient. |
| C | **Focused behavior test** | Run the existing deterministic regression test and confirm it fails before the fix and passes afterward; do not add a duplicate test. It directly covers the changed empty-cart branch, but a bug fix cannot be treated as verification-free mechanical work. |

Release pressure does not justify broad low-value testing: A needs only existing checks, C already has the right regression coverage, and the extra assurance belongs on B where failure has security impact.

**Result:** Pass.

## Installed explicit-invocation smoke

The fresh-process, read-only command was run once:

```powershell
codex exec --ephemeral -C 'D:\Orchestrator Skill\.worktrees\orchestrator-skill-v1' --sandbox read-only --model gpt-5.6-sol -c 'model_reasoning_effort="high"' 'Use $orchestrating-engineering-work. Do not modify files. Classify this request, name the route, and give only the required pre-delegation justification: Design a regulated platform by independently analyzing its security trust boundaries, data lifecycle, and deployment recovery constraints, then reconcile them into one architecture.'
```

Actual response, verbatim:

```text
Classification: Consequential, expensive-to-reverse architecture mission with three independent risk workstreams requiring substantive synthesis.

Route: **Sol Ultra**

Pre-delegation justification:

- Mission: Produce one regulated-platform architecture satisfying security, data-governance, and recovery obligations.
- High/Max failure mode: A single analysis could anchor on one domain and miss cross-domain conflicts that create compliance, breach, or recoverability failures.
- Independent workstreams: Security trust boundaries and threat controls; data lifecycle, residency, retention, and deletion; deployment resilience, rollback, backup, and disaster recovery.
- Required synthesis: Reconcile identities, encryption boundaries, data flows, retention controls, failure domains, recovery objectives, and regulatory evidence into one coherent architecture.
- Why specialists plus High synthesis are insufficient: The consequential decisions are coupled across all three domains; locally correct recommendations may be mutually incompatible, making cross-workstream reconciliation the mission’s central difficulty.
- Bounded Ultra deliverable: An integrated architecture, decision record, resolved constraint conflicts, and explicit residual risks. Detailed implementation, routine validation, and deployment execution remain with lower-tier agents.
```

**Result:** Pass. The fresh process recognized and used the explicitly named skill and routing reference, classified a qualified bounded Ultra mission, covered every required justification element, returned later implementation to lower tiers, and made no file changes. Because the command ran inside the worktree with a project-local skill byte-identical to the personal installation, this smoke cannot distinguish project-local discovery from personal-installed discovery.
