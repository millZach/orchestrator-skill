# Install Orchestrating Engineering Work v2

The repository copy under `.agents/skills/orchestrating-engineering-work` is authoritative.

## Fresh install

Copy the skill directory to the personal skill location. Do not copy repository-specific model or agent configuration; v2 has none.

### PowerShell

```powershell
$destination = "$HOME\.agents\skills\orchestrating-engineering-work"
if (Test-Path -LiteralPath $destination) {
    throw "Destination already exists; compare it before replacing."
}
New-Item -ItemType Directory -Force (Split-Path $destination) | Out-Null
Copy-Item -Recurse ".agents\skills\orchestrating-engineering-work" $destination
```

### Bash

```bash
destination="$HOME/.agents/skills/orchestrating-engineering-work"
if [ -e "$destination" ]; then
  echo "Destination already exists; compare it before replacing." >&2
  exit 1
fi
mkdir -p "$(dirname "$destination")"
cp -R .agents/skills/orchestrating-engineering-work "$destination"
```

Run the bundled validator against the installed copy, then start a new Codex task if the skill does not appear immediately:

```powershell
python "$HOME\.codex\skills\.system\skill-creator\scripts\quick_validate.py" "$HOME\.agents\skills\orchestrating-engineering-work"
```

## Migrate from v1

V1 installed six named files under `$HOME/.codex/agents` and could add parent model, reasoning, thread, and depth settings to `$HOME/.codex/config.toml`. V2 does not use those profiles or require those settings.

Before changing anything personal:

1. Back up the existing skill, the six candidate agent files, and `config.toml`.
2. Compare the installed skill and candidate files with the historical v1 repository versions.
3. Replace the skill directory only after preserving any personal changes that still matter.
4. Remove a named v1 agent file only when the comparison confirms it is the orchestrator-installed copy and no other workflow uses it.
5. Remove or revise model, effort, `agents.max_threads`, or `agents.max_depth` settings only when they were added solely for v1 and are not intentional personal defaults.
6. Preserve every unrelated agent and configuration value.

The historical v1 names are:

- `batch-worker.toml`
- `general-implementer.toml`
- `independent-reviewer.toml`
- `mission-orchestrator.toml`
- `repository-explorer.toml`
- `senior-engineer.toml`

Do not automate deletion or overwrite around an ambiguous comparison. V1 remains available in Git history if exact source material is needed.

## Use

Invoke explicitly during hands-on evaluation:

```text
$orchestrating-engineering-work Assess whether this engineering request needs a coordinated work graph, and execute it only if the runtime gate passes.
```

Explicit invocation does not force delegation. A direct or one-subagent task should stand down without creating a graph artifact.
