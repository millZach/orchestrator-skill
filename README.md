# Engineering Orchestrator for Codex

A lightweight Codex skill for coordinating substantial engineering work as a parent-owned, evolving graph of project-specific tasks.

V2 replaces the fixed v1 roster and model-tier router with dynamic assignments. The parent identifies useful work nodes, delegates dependency-aware waves through native Codex subagents, integrates actual evidence and workspace changes, replans when discoveries invalidate the graph, and retains final accountability.

- [Skill instructions](.agents/skills/orchestrating-engineering-work/SKILL.md)
- [V2 design](docs/superpowers/specs/2026-07-14-orchestrating-engineering-work-v2-design.md)
- [Implementation plan](docs/superpowers/plans/2026-07-14-orchestrating-engineering-work-v2.md)
- [Interactive v2 usage and configuration guide](docs/orchestrating-engineering-work-v2-guide.html)
- [Installation and migration](docs/orchestrating-engineering-work-install.md)
- [Comparative evaluation protocol](docs/evaluations/2026-07-14-orchestrator-v2-evaluation.md)

## Start here

Open the [v2 field guide](docs/orchestrating-engineering-work-v2-guide.html) for a self-contained walkthrough of activation, installation, configuration, prompt recipes, adaptive waves, safe writers, optional visualization, and troubleshooting.

The shortest useful invocation is:

```text
$orchestrating-engineering-work Assess whether this substantial engineering request needs a coordinated work graph, and use the smallest structure that materially improves the outcome.
```

Naming the skill requests an assessment; it may correctly stand down and continue with ordinary Codex behavior.

## What v2 does

The skill activates only when a request benefits from coordinating multiple meaningful work packages, dependencies, parallel evidence branches, or successive evidence-driven waves. It then helps the parent:

- keep an evolving work graph in plan and conversation state;
- generate agents around concrete deliverables instead of permanent roles;
- schedule uncertainty-reducing and dependency-unblocking work first;
- keep a flat topology in which the parent creates every agent;
- inspect returned evidence, diffs, checks, and actual workspace state;
- serialize shared-checkout writers and bound advanced worktree isolation;
- add independent verification only for a concrete failure mode;
- report material outcomes and graph changes without workflow noise.

Direct tasks, one useful subagent, one explorer followed by parent work, an implementation plus ordinary review, small flat checks, and repetitive batch operations should stand down to ordinary Codex behavior.

## Execution boundary

Native v2 supplies task-specific prompts but does not claim deterministic per-spawn model, reasoning, or sandbox control. The active runtime supplies the actual execution configuration and permission ceiling.

Assignments may request model-neutral capabilities such as demanding reasoning, low-latency exploration, large-context reading, or read-only behavior. Requested capabilities must remain distinct from runtime settings that Codex can actually observe.

## Configuration at a glance

| Choice | V2 default | Configuration |
|---|---|---|
| Invocation | Explicit or narrow implicit discovery | Mention `$orchestrating-engineering-work`; set `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for explicit-only use |
| Model and effort | Supplied by the active Codex runtime | Configure Codex itself; native v2 does not claim deterministic per-node selection |
| Shared-checkout writes | One active writer | Use isolated worktrees only for qualified independent nodes with parent-owned integration |
| HTML work graph | Off | Ask Codex to enable the optional visualization |
| Persistent workflow state | None | Normal graphs live in plan and conversation state |

## Optional visualization

Normal use creates no graph files. When a user opts in, the parent may materialize ephemeral graph JSON and render a safe, self-contained HTML view:

```powershell
python .agents/skills/orchestrating-engineering-work/scripts/render_work_graph.py graph.json work-graph.html
```

The deterministic standard-library renderer validates node states and relationships, escapes inserted content, uses no external network dependencies, and displays dependencies, authority, evidence, verification, integration, graph changes, and requested versus observed runtime information.

## Install

Copy only the skill package:

### PowerShell

```powershell
$destination = "$HOME\.agents\skills\orchestrating-engineering-work"
if (Test-Path -LiteralPath $destination) { throw "Compare the existing skill before replacing it." }
New-Item -ItemType Directory -Force (Split-Path $destination) | Out-Null
Copy-Item -Recurse ".agents\skills\orchestrating-engineering-work" $destination
```

### Bash

```bash
destination="$HOME/.agents/skills/orchestrating-engineering-work"
[ ! -e "$destination" ] || { echo "Compare the existing skill before replacing it." >&2; exit 1; }
mkdir -p "$(dirname "$destination")"
cp -R .agents/skills/orchestrating-engineering-work "$destination"
```

V2 does not require project or personal model settings, a fixed thread count, depth-two delegation, or named custom-agent profiles. If v1 was installed, follow the [compare-before-change migration](docs/orchestrating-engineering-work-install.md) rather than deleting personal files blindly.

Invoke explicitly while evaluating:

```text
$orchestrating-engineering-work Coordinate this substantial engineering request using the smallest useful work graph.
```

Explicit invocation requests an assessment; the skill may correctly decide that orchestration is unnecessary.

## Repository layout

```text
.agents/skills/orchestrating-engineering-work/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── advanced-routes.md
│   ├── dynamic-delegation.md
│   └── verification-and-authority.md
└── scripts/render_work_graph.py

tests/test_render_work_graph.py
```

The v1 specification, plan, and forward-test remain in `docs/` as historical evidence. The named v1 agent profiles and active routing path are intentionally absent from v2.

## Status

This repository is a small, instruction-first prototype for hands-on comparative evaluation. It is not a task database, background orchestration service, custom spawning daemon, App Server adapter, Wayfinder wrapper, or proof of statistical cost or quality improvement.
