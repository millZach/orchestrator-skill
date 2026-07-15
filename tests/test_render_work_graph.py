import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT
    / ".agents"
    / "skills"
    / "orchestrating-engineering-work"
    / "scripts"
    / "render_work_graph.py"
)
SPEC = importlib.util.spec_from_file_location("render_work_graph", SCRIPT)
assert SPEC and SPEC.loader
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)


def sample_graph():
    return {
        "version": 1,
        "title": "Migration <graph>",
        "objective": "Coordinate without <script>alert('x')</script>",
        "current_wave": 2,
        "nodes": [
            {
                "id": "implement",
                "label": "Implement & integrate",
                "status": "running",
                "authority": "write",
                "assignment": "Change <module>",
                "requested_capabilities": ["demanding reasoning"],
                "observed_runtime": {"permission": "workspace-write"},
            },
            {
                "id": "trace",
                "label": "Trace state",
                "status": "completed",
                "authority": "read",
                "evidence": ["src/state.ts:42"],
            },
        ],
        "edges": [
            {
                "from": "trace",
                "to": "implement",
                "type": "evidence",
                "label": "supports",
            }
        ],
        "decisions": ["Keep public contract"],
        "graph_changes": ["Added implementation after trace"],
    }


class WorkGraphRendererTests(unittest.TestCase):
    def test_render_is_deterministic_and_self_contained(self):
        graph = renderer.validate_graph(sample_graph())
        first = renderer.render_html(graph)
        second = renderer.render_html(graph)

        self.assertEqual(first, second)
        self.assertTrue(first.startswith("<!doctype html>"))
        self.assertNotIn("<script src=", first)
        self.assertNotIn("<link rel=", first)
        self.assertIn("evidence: trace to implement", first)

    def test_escapes_inserted_content(self):
        output = renderer.render_html(renderer.validate_graph(sample_graph()))

        self.assertNotIn("<script>alert('x')</script>", output)
        self.assertNotIn("Change <module>", output)
        self.assertIn("&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;", output)
        self.assertIn("Change &lt;module&gt;", output)

    def test_rejects_duplicate_nodes_and_dangling_edges(self):
        duplicate = sample_graph()
        duplicate["nodes"].append(dict(duplicate["nodes"][0]))
        with self.assertRaisesRegex(renderer.GraphError, "duplicate node id"):
            renderer.validate_graph(duplicate)

        dangling = sample_graph()
        dangling["edges"][0]["to"] = "missing"
        with self.assertRaisesRegex(renderer.GraphError, "unknown node"):
            renderer.validate_graph(dangling)

    def test_cli_writes_html_and_reports_invalid_input(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "graph.json"
            output_path = root / "graph.html"
            input_path.write_text(json.dumps(sample_graph()), encoding="utf-8")

            self.assertEqual(renderer.main([str(input_path), str(output_path)]), 0)
            self.assertIn("Trace state", output_path.read_text(encoding="utf-8"))

            input_path.write_text('{"version": 2}', encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                self.assertEqual(renderer.main([str(input_path), str(output_path)]), 2)


if __name__ == "__main__":
    unittest.main()
