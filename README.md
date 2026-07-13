# Engineering Orchestrator for Codex

An instruction-only Codex skill for routing substantial engineering work to the lowest-cost model and reasoning level that can reliably complete it—while escalating when quality is materially uncertain.

The design uses a Sol High parent as the session governor, delegates bounded work to Luna, Terra, or Sol specialists, and reserves Sol Ultra for consequential missions that genuinely benefit from parallel workstreams and synthesis.

- [Skill instructions](.agents/skills/orchestrating-engineering-work/SKILL.md)
- [Installation notes](docs/orchestrating-engineering-work-install.md)
- [First-pass behavior record](docs/evaluations/2026-07-12-orchestrator-v1-forward-test.md)
- [Lean v1 design](docs/superpowers/specs/2026-07-12-orchestrating-engineering-work-v1-design.md)

## What it does

The skill keeps the parent Codex task responsible for requirements, permissions, protected decisions, user communication, and final acceptance. It then decides whether to work directly or delegate using this routing ladder:

| Route | Intended work |
|---|---|
| Direct parent | Tasks too small to justify a handoff |
| Luna Low | Deterministic, repetitive, precisely specified work |
| Terra Medium | Routine implementation with clear requirements and established architecture |
| Sol High | Difficult debugging, integration, security, state consistency, or cross-module work |
| Sol Max / Extra High | One exceptionally difficult but fundamentally indivisible problem |
| Sol Ultra | A consequential mission with independent workstreams and a substantive synthesis requirement |

The parent leans upward when a lower route presents a material quality risk. That quality bias does not waive the Ultra gate.

## Ultra is not an easy button

Ultra qualifies only when both conditions hold:

1. At least two workstreams have disjoint primary evidence or inputs and can proceed independently.
2. Their results must be reconciled into a consequential architectural, product, multi-system, expensive-to-reverse, or multi-risk decision.

Before invoking Ultra, the parent must explain:

- the consequential mission;
- the material failure mode of High or Max;
- the independent workstreams and their outputs;
- the synthesis those outputs require;
- why ordinary specialists with High synthesis are insufficient; and
- Ultra's bounded deliverable and the implementation that will return to lower tiers.

Large size, vagueness, urgency, importance, or a request for the “best” model does not qualify by itself. An indivisible hard problem routes to Sol Max / Extra High instead.

## Verification without test sprawl

The skill selects verification before editing and raises it when risk increases:

| Tier | Verification approach |
|---|---|
| Tier 0 | Use the smallest relevant existing check when behavior does not change or an existing deterministic check directly covers it |
| Tier 1 | Add or reuse one focused behavioral check for changed branching, validation, state transitions, error handling, or a reproduced bug |
| Tier 2 | Use focused tests plus appropriate integration, end-to-end, migration, security, stress, or manual QA for critical changes |

Tier 0 is prohibited for bug fixes and for authentication, authorization, persistence, migrations, concurrency, money, destructive operations, external contracts, and critical user journeys.

The policy avoids tests for language guarantees, trivial arithmetic, assignments, getters, and type-enforced wiring. “No new automated test” never means “no verification.”

## Included agent profiles

| Agent | Model profile | Responsibility |
|---|---|---|
| `mission-orchestrator` | Sol Ultra | Bounded consequential synthesis across qualified independent workstreams |
| `senior-engineer` | Sol High | Difficult implementation, debugging, and integration |
| `independent-reviewer` | Sol High, read-only | Independent review of complex or high-risk work |
| `repository-explorer` | Terra Medium, read-only | Focused repository inspection and evidence gathering |
| `general-implementer` | Terra Medium | Routine implementation within established architecture |
| `batch-worker` | Luna Low | Deterministic and mechanically verifiable batch work |

Independent read-only work may run in parallel when useful. The v1 policy allows only one workspace-writing agent at a time.

## Install

Clone the repository:

```bash
git clone https://github.com/millZach/orchestrator-skill.git
cd orchestrator-skill
```

Copy the skill to your personal skills directory and the six agent profiles to your personal Codex agent directory.

### PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force ".agents\skills\orchestrating-engineering-work" "$HOME\.agents\skills\"

New-Item -ItemType Directory -Force "$HOME\.codex\agents" | Out-Null
Copy-Item -Force ".codex\agents\*.toml" "$HOME\.codex\agents\"
```

### Bash

```bash
mkdir -p "$HOME/.agents/skills" "$HOME/.codex/agents"
cp -R .agents/skills/orchestrating-engineering-work "$HOME/.agents/skills/"
cp .codex/agents/*.toml "$HOME/.codex/agents/"
```

Merge these settings into `~/.codex/config.toml` without overwriting unrelated personal configuration:

```toml
model = "gpt-5.6-sol"
model_reasoning_effort = "high"

[agents]
max_threads = 6
max_depth = 2
```

Start a new Codex task if the installed skill or agents do not appear immediately.

## Invoke

Open the skill picker with `/skills` and select **Engineering Orchestrator**, or mention the skill directly:

```text
$orchestrating-engineering-work Plan and implement this engineering task proportionally.
```

For a safe first check:

```text
Use $orchestrating-engineering-work. Stay read-only. Analyze this repository and propose the next substantial engineering milestone. Classify the work, state the route and agent roles, and select a verification tier with a one-sentence rationale. If Ultra qualifies, provide the complete justification before delegating.
```

An indivisible concurrency-race prompt should select Sol Max / Extra High rather than Ultra, even when the prompt explicitly requests Ultra.

## Repository layout

```text
.agents/skills/orchestrating-engineering-work/
├── SKILL.md
├── agents/openai.yaml
└── references/
    ├── delegation.md
    ├── routing.md
    └── verification.md

.codex/
├── config.toml
└── agents/
    ├── batch-worker.toml
    ├── general-implementer.toml
    ├── independent-reviewer.toml
    ├── mission-orchestrator.toml
    ├── repository-explorer.toml
    └── senior-engineer.toml
```

## Status and evidence

This repository contains a usable first-pass prototype, not a production-hardened routing platform. Its bounded evaluation records three no-skill baselines, the same three decisions with the skill, and one explicit-invocation smoke.

Those observations show that the first-pass routing behavior works as intended. They do **not** yet prove lower token usage or equivalent quality against statistically evaluated all-High or all-Ultra baselines. The smoke also ran inside a worktree containing a project-local copy identical to the personal installation, so it cannot distinguish which discovery source supplied the skill.

The evaluation is development evidence only; it is not executed every time the skill runs.
