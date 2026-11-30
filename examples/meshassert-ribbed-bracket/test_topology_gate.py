"""Exercise the pinned topology CLI; controlled findings must fail closed."""

import json
from pathlib import Path
import struct
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET


EXAMPLE = Path(__file__).resolve().parent
CLI = Path(sys.argv.pop(1)).resolve() / "topology_cli.py"
OUTPUT = Path(sys.argv.pop(1)).resolve()
OUTPUT.mkdir()


class TopologyGate(unittest.TestCase):
    def check_case(self, label, stl, code, status, cli=CLI):
        svg = OUTPUT / (label + ".svg")
        result = subprocess.run(
            [sys.executable, "-B", str(cli), "--stl", str(stl),
             "--stl-unit", "mm", "--svg", str(svg)],
            capture_output=True, text=True, timeout=30,
        )
        (OUTPUT / (label + ".json")).write_text(result.stdout, encoding="utf-8")
        (OUTPUT / (label + ".stderr.txt")).write_text(result.stderr, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertTrue(result.stdout.lstrip().startswith("{"), result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], status)
        self.assertEqual(ET.parse(svg).getroot().tag, "{http://www.w3.org/2000/svg}svg")
        return report

    def test_complete_and_open_face(self):
        closed = self.check_case("complete", EXAMPLE / "ribbed_bracket.stl",
                                 0, "edge_closed_candidate")
        opened = self.check_case("open-face", EXAMPLE / "ribbed_bracket_open.stl",
                                 1, "findings")
        self.assertEqual(closed["summary"]["edges_boundary"], 0)
        self.assertEqual(opened["summary"]["edges_boundary"], 3)
        self.assertEqual(opened["diagnostics"]["boundary_edges"]["total"], 3)
        self.assertEqual(opened["summary"]["faces_total"], closed["summary"]["faces_total"] - 1)
        self.assertEqual(opened["summary"]["spans_mm"], [57, 29, 35])
        self.assertEqual(opened["summary"]["spans_mm"], closed["summary"]["spans_mm"])
        source = (EXAMPLE / "ribbed_bracket.stl").read_bytes()
        count = struct.unpack_from("<I", source, 80)[0]
        expected = source[:80] + struct.pack("<I", count - 1) + source[134:]
        self.assertEqual((EXAMPLE / "ribbed_bracket_open.stl").read_bytes(), expected)

    def test_invalid_input_is_not_an_expected_finding(self):
        invalid = OUTPUT / "invalid.stl"
        invalid.write_text("invalid STL", encoding="ascii")
        with self.assertRaises(AssertionError):
            self.check_case("invalid", invalid, 1, "findings")
        self.assertEqual(json.loads((OUTPUT / "invalid.json").read_text())["status"], "invalid")
        self.assertFalse((OUTPUT / "invalid.svg").exists())

    def test_missing_tool_is_not_an_expected_finding(self):
        with self.assertRaises(AssertionError):
            self.check_case("missing-tool", EXAMPLE / "ribbed_bracket_open.stl",
                            1, "findings", cli=OUTPUT / "missing_cli.py")

    def test_crash_is_not_an_expected_finding(self):
        crash = OUTPUT / "crash.py"
        crash.write_text("raise RuntimeError('controlled tool crash')\n", encoding="ascii")
        with self.assertRaises(AssertionError):
            self.check_case("crash", EXAMPLE / "ribbed_bracket_open.stl",
                            1, "findings", cli=crash)


if __name__ == "__main__":
    unittest.main(verbosity=2)
