#!/usr/bin/env python3
"""Render a validated orchestration work graph as deterministic, standalone HTML."""

from __future__ import annotations

import argparse
import html
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


STATUSES = {
    "waiting",
    "ready",
    "running",
    "completed",
    "blocked",
    "failed",
    "superseded",
}
AUTHORITIES = {"read", "write", "external"}
EDGE_TYPES = {"dependency", "evidence", "integration", "verification"}


class GraphError(ValueError):
    """Raised when graph input does not satisfy the renderer contract."""


def _string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise GraphError(f"{field} must be a non-empty string")
    return value


def validate_graph(raw: Any) -> dict[str, Any]:
    """Validate and normalize graph data into a stable order."""
    if not isinstance(raw, dict):
        raise GraphError("graph must be a JSON object")
    if raw.get("version") != 1:
        raise GraphError("version must be 1")

    raw_nodes = raw.get("nodes")
    raw_edges = raw.get("edges", [])
    if not isinstance(raw_nodes, list):
        raise GraphError("nodes must be an array")
    if not isinstance(raw_edges, list):
        raise GraphError("edges must be an array")

    nodes: list[dict[str, Any]] = []
    ids: set[str] = set()
    for index, item in enumerate(raw_nodes):
        if not isinstance(item, dict):
            raise GraphError(f"nodes[{index}] must be an object")
        node_id = _string(item.get("id"), f"nodes[{index}].id")
        if node_id in ids:
            raise GraphError(f"duplicate node id: {node_id}")
        ids.add(node_id)

        label = _string(item.get("label"), f"nodes[{index}].label")
        status = _string(item.get("status"), f"nodes[{index}].status")
        authority = item.get("authority", "read")
        if status not in STATUSES:
            raise GraphError(f"unsupported status for {node_id}: {status}")
        if authority not in AUTHORITIES:
            raise GraphError(f"unsupported authority for {node_id}: {authority}")

        normalized = dict(item)
        normalized.update(
            {"id": node_id, "label": label, "status": status, "authority": authority}
        )
        nodes.append(normalized)

    edges: list[dict[str, Any]] = []
    for index, item in enumerate(raw_edges):
        if not isinstance(item, dict):
            raise GraphError(f"edges[{index}] must be an object")
        source = _string(item.get("from"), f"edges[{index}].from")
        target = _string(item.get("to"), f"edges[{index}].to")
        edge_type = item.get("type", "dependency")
        if source not in ids or target not in ids:
            raise GraphError(f"edge references unknown node: {source} -> {target}")
        if edge_type not in EDGE_TYPES:
            raise GraphError(f"unsupported edge type: {edge_type}")
        normalized = dict(item)
        normalized.update({"from": source, "to": target, "type": edge_type})
        edges.append(normalized)

    graph = dict(raw)
    graph["title"] = str(raw.get("title", "Work graph"))
    graph["objective"] = str(raw.get("objective", ""))
    graph["nodes"] = sorted(nodes, key=lambda node: node["id"])
    graph["edges"] = sorted(
        edges, key=lambda edge: (edge["from"], edge["to"], edge["type"])
    )
    for field in ("decisions", "graph_changes"):
        value = raw.get(field, [])
        if not isinstance(value, list):
            raise GraphError(f"{field} must be an array")
        graph[field] = value
    return graph


def _layout(
    nodes: list[dict[str, Any]], edges: list[dict[str, Any]]
) -> tuple[dict[str, tuple[int, int]], int, int]:
    """Place nodes in deterministic dependency ranks; tolerate cycles visibly."""
    ids = [node["id"] for node in nodes]
    outgoing: dict[str, list[str]] = defaultdict(list)
    indegree = {node_id: 0 for node_id in ids}
    rank = {node_id: 0 for node_id in ids}
    for edge in edges:
        outgoing[edge["from"]].append(edge["to"])
        indegree[edge["to"]] += 1

    ready = sorted(node_id for node_id, degree in indegree.items() if degree == 0)
    visited: set[str] = set()
    while ready:
        node_id = ready.pop(0)
        visited.add(node_id)
        for target in sorted(outgoing[node_id]):
            rank[target] = max(rank[target], rank[node_id] + 1)
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
                ready.sort()

    cycle_rank = max(rank.values(), default=0) + 1
    for node_id in sorted(set(ids) - visited):
        rank[node_id] = cycle_rank

    groups: dict[int, list[str]] = defaultdict(list)
    for node_id in ids:
        groups[rank[node_id]].append(node_id)

    box_width, box_height = 280, 112
    column_gap, row_gap = 90, 36
    positions: dict[str, tuple[int, int]] = {}
    for column in sorted(groups):
        for row, node_id in enumerate(sorted(groups[column])):
            positions[node_id] = (
                36 + column * (box_width + column_gap),
                68 + row * (box_height + row_gap),
            )

    columns = max(groups, default=0) + 1
    rows = max((len(group) for group in groups.values()), default=1)
    width = max(720, 72 + columns * box_width + (columns - 1) * column_gap)
    height = max(260, 104 + rows * box_height + (rows - 1) * row_gap)
    return positions, width, height


def _escape(value: Any) -> str:
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return html.escape(str(value), quote=True)


def _detail(label: str, value: Any) -> str:
    if value is None or value == "" or value == [] or value == {}:
        return ""
    if isinstance(value, list):
        items = "".join(f"<li>{_escape(item)}</li>" for item in value)
        rendered = f"<ul>{items}</ul>"
    elif isinstance(value, dict):
        rendered = f"<pre>{_escape(value)}</pre>"
    else:
        rendered = f"<p>{_escape(value)}</p>"
    return f"<section><h4>{html.escape(label)}</h4>{rendered}</section>"


def render_html(graph: dict[str, Any]) -> str:
    """Render normalized graph data to self-contained HTML."""
    nodes = graph["nodes"]
    edges = graph["edges"]
    positions, width, height = _layout(nodes, edges)
    by_id = {node["id"]: node for node in nodes}

    edge_svg: list[str] = []
    for edge in edges:
        source_x, source_y = positions[edge["from"]]
        target_x, target_y = positions[edge["to"]]
        edge_label = f' · {edge["label"]}' if edge.get("label") else ""
        edge_svg.append(
            f'<path class="edge {_escape(edge["type"])}" '
            f'd="M {source_x + 280} {source_y + 56} L {target_x} {target_y + 56}" '
            f'marker-end="url(#arrow)"><title>{_escape(edge["type"])}: '
            f'{_escape(edge["from"])} to {_escape(edge["to"])}{_escape(edge_label)}</title></path>'
        )

    node_svg: list[str] = []
    for node in nodes:
        x, y = positions[node["id"]]
        node_svg.append(
            f'<g class="node {_escape(node["status"])}" transform="translate({x} {y})">'
            '<rect width="280" height="112" rx="12" />'
            f'<foreignObject x="14" y="10" width="252" height="92"><div xmlns="http://www.w3.org/1999/xhtml">'
            f'<strong>{_escape(node["label"])}</strong>'
            f'<span>{_escape(node["status"])} &middot; {_escape(node["authority"])}</span>'
            f'<small>{_escape(node["id"])}</small></div></foreignObject></g>'
        )

    cards: list[str] = []
    fields = (
        ("Assignment", "assignment"),
        ("Acceptance", "acceptance"),
        ("Result", "result"),
        ("Evidence", "evidence"),
        ("Checks", "checks"),
        ("Integration", "integration"),
        ("Owner", "owner"),
        ("Wave", "wave"),
        ("Worktree", "worktree"),
        ("Branch", "branch"),
        ("Requested capabilities", "requested_capabilities"),
        ("Observed runtime", "observed_runtime"),
    )
    incoming: dict[str, list[str]] = defaultdict(list)
    outgoing: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        label = f' ({edge["label"]})' if edge.get("label") else ""
        incoming[edge["to"]].append(
            f'{edge["type"]} from {edge["from"]}{label}'
        )
        outgoing[edge["from"]].append(f'{edge["type"]} to {edge["to"]}{label}')

    for node_id in sorted(by_id):
        node = by_id[node_id]
        details = "".join(_detail(label, node.get(key)) for label, key in fields)
        details += _detail("Incoming", sorted(incoming[node_id]))
        details += _detail("Outgoing", sorted(outgoing[node_id]))
        cards.append(
            f'<article class="card {node["status"]}"><header><h3>{_escape(node["label"])}</h3>'
            f'<span>{_escape(node["status"])} &middot; {_escape(node["authority"])}</span></header>{details}</article>'
        )

    wave = graph.get("current_wave")
    wave_text = f" &middot; Wave {_escape(wave)}" if wave is not None else ""
    updated = graph.get("updated_at")
    updated_text = f" &middot; Updated {_escape(updated)}" if updated else ""
    decisions = _detail("Decisions", graph["decisions"])
    changes = _detail("Graph changes", graph["graph_changes"])

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_escape(graph['title'])}</title>
<style>
:root {{ color-scheme: dark; font-family: Inter, ui-sans-serif, system-ui, sans-serif; background:#0b1020; color:#e8edf7; }}
body {{ margin:0; padding:32px; }} main {{ max-width:1500px; margin:auto; }}
h1,h2,h3,h4,p {{ margin-top:0; }} .lede {{ color:#aab6ce; max-width:900px; }}
.meta {{ color:#8ea0bf; font-size:.9rem; }} .canvas {{ overflow:auto; background:#111a2e; border:1px solid #2b3853; border-radius:16px; margin:24px 0; }}
svg {{ display:block; }} .edge {{ fill:none; stroke:#66789c; stroke-width:2; }} .edge.evidence {{ stroke:#67c6d4; }} .edge.integration {{ stroke:#c5a3ff; }} .edge.verification {{ stroke:#f5b95d; stroke-dasharray:7 5; }}
.node rect,.card {{ border-left:5px solid #7183a6; }} .node rect {{ fill:#17233a; stroke:#7183a6; stroke-width:2; }}
.node.completed rect,.card.completed {{ stroke:#4bc483; border-color:#4bc483; }} .node.running rect,.card.running {{ stroke:#62a8ff; border-color:#62a8ff; }}
.node.blocked rect,.card.blocked,.node.failed rect,.card.failed {{ stroke:#f06b78; border-color:#f06b78; }} .node.ready rect,.card.ready {{ stroke:#f5b95d; border-color:#f5b95d; }}
.node.superseded rect,.card.superseded {{ stroke:#7b8499; border-color:#7b8499; opacity:.75; }}
.node div {{ color:#e8edf7; font-size:14px; line-height:1.35; }} .node strong,.node span,.node small {{ display:block; }} .node span,.node small {{ color:#aab6ce; margin-top:7px; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; }} .card {{ background:#111a2e; border-radius:12px; padding:18px; }}
.card header {{ display:flex; justify-content:space-between; gap:16px; border-bottom:1px solid #2b3853; margin-bottom:14px; }} .card header span,h4 {{ color:#91a3c3; font-size:.8rem; text-transform:uppercase; letter-spacing:.06em; }}
.card section {{ margin-top:13px; }} .card p,.card ul,.card pre {{ color:#cbd5e8; font-size:.92rem; margin-bottom:0; }} pre {{ white-space:pre-wrap; overflow-wrap:anywhere; }}
.summary {{ background:#111a2e; border:1px solid #2b3853; border-radius:12px; padding:18px; margin:20px 0; }}
</style>
</head>
<body><main>
<h1>{_escape(graph['title'])}</h1>
<p class="lede">{_escape(graph['objective'])}</p>
<p class="meta">{len(nodes)} nodes &middot; {len(edges)} edges{wave_text}{updated_text}</p>
<div class="canvas"><svg width="{width}" height="{height}" role="img" aria-label="Work graph">
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#66789c" /></marker></defs>
{''.join(edge_svg)}{''.join(node_svg)}</svg></div>
<div class="summary">{decisions}{changes}</div>
<h2>Node details</h2><div class="cards">{''.join(cards)}</div>
</main></body></html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="work graph JSON")
    parser.add_argument("output", type=Path, help="self-contained HTML output")
    args = parser.parse_args(argv)
    try:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        rendered = render_html(validate_graph(raw))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8", newline="\n")
    except (OSError, json.JSONDecodeError, GraphError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
