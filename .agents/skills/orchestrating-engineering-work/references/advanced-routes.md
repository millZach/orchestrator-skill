# Advanced Routes

Use these routes only when ordinary shared-workspace coordination is insufficient or the user explicitly requests a visualization.

## Isolated parallel writers

Use Git worktrees for parallel writing nodes only when all of these conditions hold:

- the project is a usable Git repository;
- the starting commit and relevant user changes are represented safely;
- the nodes are genuinely independent;
- ownership of files, subsystems, generated output, schemas, lockfiles, and shared resources is clear;
- each agent receives an absolute worktree path and dedicated branch;
- the parent plans integration in dependency order and combined verification.

Create each worktree before assignment. Include its absolute path, branch, ownership boundary, and verification obligations in the node contract. Inspect the resulting commit or diff before integration. Replan a semantic conflict instead of resolving it blindly.

Keep dependent writes wave-based. Do not remove a worktree or branch while it contains unintegrated or uncertain work. Report retained artifacts when they matter.

## Optional HTML work graph

Enable visualization only when the user opts in. Materialize graph data in a Codex-owned ephemeral artifact location unless the user explicitly requests a project export. Keep the data file—not the rendered HTML—as the source of truth.

Use `scripts/render_work_graph.py` to create a self-contained HTML file:

```powershell
python scripts/render_work_graph.py graph.json work-graph.html
```

The renderer accepts this shape:

```json
{
  "version": 1,
  "title": "Work graph",
  "objective": "Integrated outcome",
  "current_wave": 2,
  "nodes": [
    {
      "id": "trace-state",
      "label": "Trace state transitions",
      "status": "completed",
      "authority": "read",
      "assignment": "Find the state boundary.",
      "acceptance": "Boundary supported by file evidence.",
      "evidence": ["src/state.ts:42"],
      "checks": ["Call-path inspection"],
      "requested_capabilities": ["large-context reading"],
      "observed_runtime": {}
    }
  ],
  "edges": [
    {"from": "trace-state", "to": "fix-state", "type": "evidence"}
  ],
  "decisions": [],
  "graph_changes": []
}
```

Allowed node states are `waiting`, `ready`, `running`, `completed`, `blocked`, `failed`, and `superseded`. Allowed authority values are `read`, `write`, and `external`. Edge types may be `dependency`, `evidence`, `integration`, or `verification`.

Node details may also include `wave`, `owner`, `worktree`, `branch`, `result`, and `integration`. Keep requested capabilities separate from `observed_runtime`; omit observations the runtime does not expose.

Update the data and rerender after meaningful parent-observed events such as assignment, completion, blocking, failure, integration, or replanning. Do not promise continuous live state in native mode.

Exclude secrets, raw chain-of-thought, excessive logs, and private content unnecessary for coordination. The bundled renderer validates relationships, escapes inserted content, uses no external network resources, and produces deterministic output for identical input.
