"""Tests for the agent-launcher extension.

Run from the repository root:

    python -m unittest discover -s tests
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bin"))

import launcher  # noqa: E402

INSTALLED = {"claude": "/opt/claude", "codex": "/opt/codex", "cursor": "/usr/bin/cursor"}


class LauncherTest(unittest.TestCase):
    def setUp(self) -> None:
        patch = mock.patch.object(
            launcher.shutil, "which", side_effect=lambda name, path=None: INSTALLED.get(name)
        )
        patch.start()
        self.addCleanup(patch.stop)

    def test_lists_installed_agents_and_not_the_cursor_editor(self) -> None:
        self.assertEqual([row["id"] for row in launcher.rows({})], ["claude", "codex"])

    def test_settings_choose_order_and_add_custom_entries(self) -> None:
        config = {"agents": ["codex", "claude", "nope"], "custom": ["Review=make a=b", "broken"]}
        self.assertEqual(
            [(row["id"], row["label"]) for row in launcher.rows(config)],
            [("codex", "Codex"), ("claude", "Claude Code"), ("custom:0", "Review")],
        )
        self.assertEqual(launcher.split_command("custom:0", config, "")[-2:], ["--", "make a=b"])

    def test_opens_beside_the_clicked_pane_with_its_arguments(self) -> None:
        command = launcher.split_command("claude", {"args": ["claude=--model 'a b'"]}, "7")
        self.assertIn("--target", command)
        self.assertEqual(command[command.index("--target") + 1], "7")
        self.assertEqual(command[-4:], ["--argv", "/opt/claude", "--model", "a b"])
        self.assertNotIn("--target", launcher.split_command("claude", {}, ""))

    def test_an_entry_that_names_no_known_agent_runs_nothing(self) -> None:
        for entry in ("", "gemini", "/bin/sh", "custom:0", "--argv"):
            self.assertIsNone(launcher.split_command(entry, {}, "7"), entry)


    def run_main(self, *argv: str, reply: str = '{"data": {"id": 4}}', code: int = 0, config=None):
        calls = []

        def run(command, **_):
            calls.append(command)
            return launcher.subprocess.CompletedProcess(command, code, reply, "no such session")

        environment = {"ROZI_BIN": "rozi", "ROZI_EXTENSION_CONFIG": json.dumps(config or {})}
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(launcher.os.environ, environment, clear=True),
            mock.patch.object(launcher.subprocess, "run", side_effect=run),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            return launcher.main(list(argv)), out.getvalue(), err.getvalue(), calls

    def test_another_program_lists_what_the_menu_lists(self) -> None:
        code, out, _, _ = self.run_main("agents", config={"agents": ["codex"]})
        self.assertEqual((code, json.loads(out)), (0, {"agents": [{"id": "codex", "label": "Codex"}]}))

    def test_another_program_opens_an_agent_without_taking_the_focus(self) -> None:
        code, out, _, calls = self.run_main(
            "launch", "--session", "work", "--agent", "claude", "--target", "7", "--cwd", "/src",
            config={"args": ["claude=--model x"], "place": "floating"},
        )
        self.assertEqual((code, json.loads(out)["data"]["id"]), (0, 4))
        self.assertEqual(calls[0], ["rozi", "--session", "work", "split", "--format", "json", "--target", "7",
                                    "--cwd", "/src", "--argv", "/opt/claude", "--model", "x"])
        self.assertEqual(calls[1][3:], ["pane", "set", "--target", "4", "--floating", "true"])

    @unittest.skipIf(sys.version_info < (3, 11), "needs tomllib")
    def test_settings_come_from_the_config_when_rozi_did_not_start_this(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            path = Path(home, "rozi/config.toml")
            path.parent.mkdir()
            with (
                mock.patch.dict(launcher.os.environ, {"XDG_CONFIG_HOME": home}, clear=True),
                contextlib.redirect_stderr(io.StringIO()) as err,
            ):
                self.assertEqual((launcher.settings_of_user(), err.getvalue()), ({}, ""))
                path.write_text('[extensions.agent-launcher]\nagents = ["codex"]\n')
                self.assertEqual(launcher.settings_of_user(), {"agents": ["codex"]})
                path.write_text("[extensions")
                self.assertEqual(launcher.settings_of_user(), {})
                self.assertIn("not valid", err.getvalue())

    def test_another_program_hears_why_nothing_opened(self) -> None:
        asked = ("launch", "--session", "work", "--agent")
        code, out, err, calls = self.run_main(*asked, "/bin/sh")
        self.assertEqual((code, out, calls), (1, "", []))
        self.assertIn("not installed", err)
        code, out, err, _ = self.run_main(*asked, "claude", code=1)
        self.assertEqual((code, out, err.strip()), (1, "", "no such session"))


if __name__ == "__main__":
    unittest.main()
