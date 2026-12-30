"""Regression cases for warmup."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import patiencepathkit as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="warmup"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class WarmupTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("warmup.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "warmup.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_warmup_cannot_win(self):
        result = check(stopped_at=None, selected_checkpoint="c3")
        self.assertTrue(result["ok"])
        self.assertEqual(result["details"]["warmup_steps"], [0, 1])
        self.assertEqual([r["wait"] for r in result["details"]["trace"]], [0, 0])

    def test_sparse_steps_and_min_direction(self):
        records = [
            dict(step=s, metric=m, checkpoint=str(s))
            for s, m in [(1, 0), (5, 8), (100, 7), (120, 7)]
        ]
        result = check(
            records=records, selected_checkpoint="5", direction="min", min_delta=1, stopped_at=120
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["summary"]["evaluations"], 3)

    def test_validate_skipped_events(self):
        records = load()["records"]
        records[0]["checkpoint"] = "c3"
        with self.assertRaises(ValueError):
            check(records=records)

    def test_missing_monitored_event_and_bad_step(self):
        for start in (4, True, -1, 1.5, 10**12 + 1):
            with self.subTest(start=start), self.assertRaises(ValueError):
                check(monitor_from_step=start)
