# Skill Composition and Packaging

Research for [Define packaging, dependency discovery, and explicit invocation](https://github.com/millZach/orchestrator-skill/issues/7).

## Resolution

Package `orchestrated-wayfinder` as an instruction-only personal skill. Keep Wayfinder and `orchestrating-engineering-work` authoritative and read their complete live instructions on every invocation. Do not copy their content and do not declare them under `dependencies.tools`: the current metadata schema supports MCP tool dependencies only.

Recommended layout:

```text
$HOME/.agents/skills/orchestrated-wayfinder/
├── SKILL.md
└── agents/
    └── openai.yaml
```

Recommended explicit-only metadata:

```yaml
interface:
  display_name: "Orchestrated Wayfinder"
  short_description: "Route Wayfinder decisions with engineering orchestration"
  default_prompt: "Use $orchestrated-wayfinder to chart or advance this Wayfinder map with proportional engineering routing."

policy:
  allow_implicit_invocation: false
```

## Composition boundary

- Wayfinder owns map and ticket lifecycle, scope, scheduling, claims, dependencies, and tracker mutation semantics.
- The engineering orchestrator owns route selection, delegation, escalation, verification, and model-fallback reporting.
- Higher-priority system, developer, user, and project instructions retain precedence.
- A conflict at the composition seam stops execution rather than being improvised.

Codex documents explicit invocation through `$skill-name`, progressive skill loading, personal skill directories, symlinked skill folders, and duplicate-name behavior. It does not document native skill-to-skill activation, complete installed-skill enumeration, dependency installation, or version negotiation. A wrapper instruction to locate and read other named skills is instruction-level composition, not a native dependency loader.

## Startup algorithm

1. Require explicit `$orchestrated-wayfinder` invocation.
2. Resolve exact names `wayfinder` and `orchestrating-engineering-work` from the session-visible skill catalog.
3. Reject zero matches as missing and multiple matches as ambiguous.
4. Use environment-relative skill locations only for diagnostics; never hard-code a user's absolute path.
5. Read each resolved `SKILL.md` completely and follow required source-owned references.
6. Validate a source-owned compatibility contract.
7. Stop before tracker mutation when a dependency is missing, unreadable, ambiguous, disabled, or incompatible.
8. If only an exact model or named route is unavailable, preserve the orchestrator's disclosed advisory fallback.

## Compatibility contract

Codex provides no native compatibility negotiation. Add a small source-owned relative reference such as `references/orchestrated-wayfinder-contract.md` to each dependency. Give it a role identifier and contract major; the wrapper accepts only known majors.

Agent Skills metadata can carry an author-readable version marker, but Codex does not enforce it as a dependency constraint. Do not claim runtime version negotiation.

## Current prerequisite

The installed `orchestrating-engineering-work` skill is valid and appears in the current CLI model-visible catalog.

The local Wayfinder directory exists and has the documented explicit-only policy, but it did not appear in the current CLI 0.144.0 model-visible skill catalog during the research check. Its extra `disable-model-invocation` frontmatter also fails the current skill-creator validator. The exact cause of catalog omission is not proven.

Therefore implementation must fail closed until Wayfinder is valid and visible on each supported surface. Before implementing the wrapper:

1. Make Wayfinder valid and discoverable.
2. Preserve explicit-only behavior with `policy.allow_implicit_invocation: false`.
3. Prefer the documented personal skill location or an official symlink into it.
4. Add source-owned compatibility contract markers to both dependencies.
5. Restart or reload Codex and verify both exact names appear without ambiguity.

## Sources

- [Build skills](https://learn.chatgpt.com/docs/build-skills)
- [Agent Skills specification](https://agentskills.io/specification)
