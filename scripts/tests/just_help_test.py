"""验证项目帮助和 Godot 参数透传的公开入口。"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class JustHelpTest(unittest.TestCase):
    def run_just(self, *args, godot_bin="/missing-test-godot", cwd=ROOT):
        return subprocess.run(
            ["just", *args],
            cwd=cwd,
            env={**os.environ, "GODOT_BIN": str(godot_bin), "NO_COLOR": "1"},
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_help_flags_match_project_help(self):
        commands = (
            ("help",), ("init",), ("import",), ("play",), ("fmt",),
            *(("check", name) for name in ("fmt", "lint", "unit", "unit-review", "affected", "assets", "punctuation", "scripts", "pre-commit", "all")),
            *(("assets", name) for name in ("sync", "checkout", "verify", "import")),
            ("lab", "playtest"), ("lab", "compare"), ("lab", "window"),
            *(("wt", name) for name in ("add", "list", "path", "remove", "test")),
        )
        for command in commands:
            with self.subTest(command=command):
                expected = self.run_just("help", *command)
                self.assertEqual(expected.returncode, 0, expected.stderr)
                self.assertIn(f"Usage: just {' '.join(command)}", expected.stdout)
                for flag in ("-h", "--help"):
                    actual = self.run_just(*command, flag)
                    self.assertEqual(actual.returncode, 0, actual.stderr)
                    self.assertEqual(actual.stdout, expected.stdout)

    def test_help_shows_metadata_and_group_specific_recovery(self):
        help_result = self.run_just("help", "wt", "add")
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        self.assertIn("Usage: just wt add <name> [branch]", help_result.stdout)
        self.assertLess(help_result.stdout.index("<name>  "), help_result.stdout.index("[branch]  "))
        self.assertIn("Options:", help_result.stdout)
        self.assertNotIn("\x1b", help_result.stdout)

        invalid = self.run_just("help", "wt", "missing")
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("See `just help wt`.", invalid.stderr)

    def prepare_play_project(self, project):
        shutil.copy(ROOT / "justfile", project)
        shutil.copytree(ROOT / "just", project / "just")
        scripts = project / "scripts"
        scripts.mkdir()
        shutil.copy(ROOT / "scripts/ensure_script_class_cache.py", scripts)
        game = project / "game"
        (game / "playtests").mkdir(parents=True)
        (game / "playtests/demo_playtest.tscn").touch()
        (game / "project.godot").touch()
        (game / "actual.gd").write_text("class_name Actual\n", encoding="utf-8")
        godot_bin = project / "fake godot"
        godot_bin.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "from pathlib import Path\n"
            "with Path('calls.jsonl').open('a') as log:\n"
            "    print(json.dumps(sys.argv[1:]), file=log)\n"
            "if '--import' in sys.argv[1:] and Path('imported.cfg').is_file():\n"
            "    cache = Path('game/.godot/global_script_class_cache.cfg')\n"
            "    cache.parent.mkdir(exist_ok=True)\n"
            "    cache.write_bytes(Path('imported.cfg').read_bytes())\n",
            encoding="utf-8",
        )
        godot_bin.chmod(0o755)
        return godot_bin

    def test_play_commands_rebuild_cache_and_forward_arguments(self):
        import_args = ["--headless", "--path", "game", "--import", "--quiet"]
        commands = (
            (("play",), ["--path", "game"]),
            (("lab", "playtest", "demo"), ["--path", "game", "res://playtests/demo_playtest.tscn"]),
        )
        forwarded = ["--", "a b", "", "--import"]
        for command, launch_args in commands:
            with self.subTest(command=command), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                godot_bin = self.prepare_play_project(project)
                entry = {
                    "base": "RefCounted", "class": "Actual", "is_abstract": False,
                    "is_tool": False, "language": "GDScript", "path": "res://actual.gd",
                }
                (project / "imported.cfg").write_text("list=" + json.dumps([entry]), encoding="utf-8")
                for initial, expected in (
                    (None, [import_args]),
                    ("list=[]", [import_args]),
                    ("list=[", [import_args]),
                    ("list=" + json.dumps([entry]), []),
                ):
                    with self.subTest(initial=initial):
                        cache = project / "game/.godot/global_script_class_cache.cfg"
                        cache.parent.mkdir(exist_ok=True)
                        if initial is None:
                            cache.unlink(missing_ok=True)
                        else:
                            cache.write_text(initial, encoding="utf-8")
                        calls = project / "calls.jsonl"
                        calls.unlink(missing_ok=True)
                        result = self.run_just(*command, *forwarded, godot_bin=godot_bin, cwd=project)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(
                            [json.loads(line) for line in calls.read_text().splitlines()],
                            [*expected, launch_args + forwarded],
                        )

    def test_play_aborts_after_import_leaves_cache_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            godot_bin = self.prepare_play_project(project)
            result = self.run_just("play", godot_bin=godot_bin, cwd=project)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Godot import left the script class cache missing or stale", result.stderr)
            calls = (project / "calls.jsonl").read_text().splitlines()
            self.assertEqual(len(calls), 1)
            self.assertIn("--import", json.loads(calls[0]))

    def test_play_passes_explicit_import_through(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            godot_bin = self.prepare_play_project(project)
            result = self.run_just("play", "--import", godot_bin=godot_bin, cwd=project)
            self.assertEqual(result.returncode, 0, result.stderr)
            calls = (project / "calls.jsonl").read_text().splitlines()
            self.assertEqual([json.loads(line) for line in calls], [["--path", "game", "--import"]])
