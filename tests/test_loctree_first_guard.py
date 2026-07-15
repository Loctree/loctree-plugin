import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "codex" / "loctree-first" / "hooks" / "loctree-first-guard.py"
MANIFEST = ROOT / "codex" / "loctree-first" / "hooks" / "hooks.json"


class LoctreeFirstGuardTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.repo = self.root / "work"
        self.repo.mkdir()
        (self.repo / ".git").mkdir()
        (self.repo / "src").mkdir()
        (self.repo / "src" / "main.rs").write_text("fn main() {}\n")

    def tearDown(self):
        self.tempdir.cleanup()

    def run_guard(self, command, cwd=None, payload_override=None):
        payload = {
            "session_id": "test-session",
            "cwd": str(cwd or self.repo),
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
        }
        if payload_override is not None:
            payload = payload_override
        return subprocess.run(
            ["python3", str(HOOK)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_blocks_rg_mapping_the_working_repo(self):
        result = self.run_guard("rg -n 'main' src")
        self.assertEqual(result.returncode, 2)
        self.assertIn("LOCTREE FIRST", result.stderr)
        self.assertIn("loct find --literal", result.stderr)

    def test_blocks_recursive_grep_without_explicit_target(self):
        result = self.run_guard("grep -R 'main'")
        self.assertEqual(result.returncode, 2)

    def test_blocks_rg_without_explicit_target_because_rg_maps_cwd(self):
        result = self.run_guard("rg 'main'")
        self.assertEqual(result.returncode, 2)

    def test_allows_grep_used_only_as_a_pipe_filter(self):
        result = self.run_guard("git status --short | grep '^ M'")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

    def test_allows_searching_a_path_outside_the_working_repo(self):
        config = self.root / "config.toml"
        config.write_text("enabled = true\n")
        result = self.run_guard(f"rg enabled {config}")
        self.assertEqual(result.returncode, 0)

    def test_allows_searching_another_git_repo(self):
        other = self.root / "other"
        other.mkdir()
        (other / ".git").mkdir()
        (other / "README.md").write_text("needle\n")
        result = self.run_guard(f"rg needle {other}")
        self.assertEqual(result.returncode, 0)

    def test_is_inert_when_session_cwd_is_not_in_a_repo(self):
        outside = self.root / "outside"
        outside.mkdir()
        result = self.run_guard("rg needle .", cwd=outside)
        self.assertEqual(result.returncode, 0)

    def test_fails_open_on_invalid_payload(self):
        result = subprocess.run(
            ["python3", str(HOOK)],
            input="not-json",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)

    def test_codex_manifest_registers_only_the_scoped_bash_guard(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(set(manifest), {"hooks"})
        self.assertEqual(set(manifest["hooks"]), {"PreToolUse"})
        groups = manifest["hooks"]["PreToolUse"]
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["matcher"], "Bash")
        handlers = groups[0]["hooks"]
        self.assertEqual(len(handlers), 1)
        self.assertIn("$PLUGIN_ROOT", handlers[0]["command"])


if __name__ == "__main__":
    unittest.main()
