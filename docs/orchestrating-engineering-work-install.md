# Install Orchestrating Engineering Work

The repository copy is authoritative.

## Locations

- Skill source: `.agents/skills/orchestrating-engineering-work`
- Personal skill: `C:\Users\zache\.agents\skills\orchestrating-engineering-work`
- Agent sources: the six `.codex/agents/*.toml` files
- Personal agents: `C:\Users\zache\.codex\agents\*.toml`

## Personal profile

The existing `model = "gpt-5.6-sol"` setting was preserved in `C:\Users\zache\.codex\config.toml`. The installation added the top-level setting `model_reasoning_effort = "high"` and this bounded agent configuration:

```toml
[agents]
max_threads = 6
max_depth = 2
```

The pre-install profile is backed up at `C:\Users\zache\.codex\config.toml.pre-orchestrator-v1.bak`.

## Validation

On 2026-07-12:

- The official `quick_validate.py` returned `Skill is valid!` for both the repository and personal skill copies.
- Python `tomllib` checks accepted both configs and all six repository and installed agent files, including their required keys, models, reasoning efforts, and sandbox settings.
- A byte-for-byte comparison matched all five skill files and all six agent files.
- `codex features list` exited successfully, confirming the personal config loads.

## Use

Invoke explicitly while refining v1:

```text
Use $orchestrating-engineering-work to route and execute this engineering task proportionally.
```

Start a new Codex task if the skill or custom agents do not appear immediately. Refresh the personal copies from the authoritative repository versions after later edits.
