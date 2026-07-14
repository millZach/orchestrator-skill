# GitHub Wayfinder Operations

Research for [Map Wayfinder operations to native GitHub issues](https://github.com/millZach/orchestrator-skill/issues/5).

## Resolution

Use GitHub Issues as the canonical tracker with one `wayfinder:map` issue, native sub-issues for decision tickets, native blocked-by dependencies, and assignee presence as the claim signal.

Use the connected GitHub app first for ordinary issue creation, reads, labels, assignment, comments, body updates, and closure. The connector does not expose native sub-issue or dependency relationships, so use GitHub CLI/API fallback for those operations and for an exact frontier query.

## Repository convention

Each map has:

- Label `wayfinder:map`.
- A canonical body containing Destination, Notes, Decisions so far, Not yet specified, and Out of scope.
- Native GitHub sub-issues as tickets.

Each ticket has exactly:

- One type label: `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling`, or `wayfinder:task`.
- One interaction label: `orchestrator:hitl` or `orchestrator:afk`.
- One provisional route label.
- Zero assignees when unclaimed and exactly one assignee while claimed.

Resolve a ticket by adding one `## Resolution` comment, closing it as `completed`, then appending a linked-title gist to the map. Keep the assignee on a closed ticket as provenance. When abandoning an open claim, remove the assignee.

Rule an issue out of scope by explaining why, closing it as `not_planned`, and adding a linked-title reason under Out of scope—never Decisions so far.

## Native relationship operations

The current connector has no sub-issue or dependency mutation. GitHub's REST endpoints take the related issue's numeric database `id`, not its issue number.

```powershell
$childId = gh api repos/millZach/orchestrator-skill/issues/$child --jq '.id'
gh api --method POST `
  -H 'X-GitHub-Api-Version: 2026-03-10' `
  repos/millZach/orchestrator-skill/issues/$map/sub_issues `
  -F sub_issue_id=$childId
```

```powershell
$blockerId = gh api repos/millZach/orchestrator-skill/issues/$blocker --jq '.id'
gh api --method POST `
  -H 'X-GitHub-Api-Version: 2026-03-10' `
  repos/millZach/orchestrator-skill/issues/$blocked/dependencies/blocked_by `
  -F issue_id=$blockerId
```

Use the corresponding list/delete endpoints to inspect and repair relationships. Newer GitHub CLI manuals document relationship flags, but the installed `gh 2.89.0` does not expose them, so inspect `gh ... --help` and use `gh api` when absent.

## Frontier query

There is no documented Issues-search qualifier that reliably combines a specific native parent, unassigned state, and resolved dependencies. Query the map's native sub-issues and blocked-by relationships:

```graphql
query($owner: String!, $repo: String!, $map: Int!) {
  repository(owner: $owner, name: $repo) {
    issue(number: $map) {
      subIssues(first: 100) {
        nodes {
          number
          title
          url
          state
          assignees(first: 1) { totalCount }
          blockedBy(first: 100) {
            nodes { number title url state }
          }
        }
      }
    }
  }
}
```

The frontier is the returned sub-issue order filtered to tickets that are open, have zero assignees, and have no open blocker.

## Concurrency limitations

GitHub assignment is not an atomic exclusive lock. Re-fetch before assignment, add the assignee, and re-fetch afterward. If a race produces multiple claimants, all but one must release and stop.

Issue-body updates are last-write-wins. For the shared map: fetch latest, merge without deleting unrelated entries, patch, re-fetch, and retry if the intended entry disappeared. Periodically reconcile closed children against Decisions so far and Out of scope.

## Sources

- [Adding sub-issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)
- [REST sub-issue endpoints](https://docs.github.com/en/rest/issues/sub-issues?apiVersion=2026-03-10)
- [Creating issue dependencies](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies)
- [REST dependency endpoints](https://docs.github.com/en/rest/issues/issue-dependencies?apiVersion=2026-03-10)
- [GraphQL Issues schema](https://docs.github.com/en/graphql/reference/issues)
- [Assigning issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/assigning-issues-and-pull-requests-to-other-github-users)
- [REST API best practices](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api)
