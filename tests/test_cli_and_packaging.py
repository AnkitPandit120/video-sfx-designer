"""End-to-end CLI and repository packaging regressions."""
import csv
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "motion-demo.json"

def cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "video_sfx_designer", *map(str, args)],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"},
        capture_output=True, encoding="utf-8", check=False, timeout=15,
    )

class CliEndToEndTests(unittest.TestCase):
    def test_validate_and_export_example(self):
        result = cli("validate", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 cues", result.stdout)
        result = cli("export", EXAMPLE, "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        self.assertEqual([row["id"] for row in rows], ["S01", "S02", "S03"])
        self.assertEqual(rows[1]["anchor_ms"], "2400")

    def test_distinguishes_bad_json_from_invalid_cue_data(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "bad.json"
            bad.write_text("{oops", encoding="utf-8")
            result = cli("validate", bad)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Cannot read cue sheet", result.stderr)
            bad.write_text('{"schema_version": 1, "cues": []}', encoding="utf-8")
            result = cli("validate", bad)
            self.assertEqual(result.returncode, 1)
            self.assertIn("source_mode", result.stderr)

    def test_no_overwrite_and_unicode_export(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory) / "folder with spaces"
            work.mkdir()
            sample = work / "source.json"
            destination = work / "sound cues.tsv"
            original = json.loads(EXAMPLE.read_text(encoding="utf-8"))
            original["cues"][0]["visual"] = "नीली रोशनी"
            sample.write_text(json.dumps(original, ensure_ascii=False), encoding="utf-8-sig")
            destination.write_text("keep this", encoding="utf-8")
            result = cli("export", sample, "--format", "tsv", "--output", destination)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(destination.read_text(encoding="utf-8"), "keep this")
            destination.unlink()
            result = cli("export", sample, "--format", "tsv", "--output", destination)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("नीली रोशनी", destination.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(sample.read_text(encoding="utf-8-sig")), original)

class PackageLayoutTests(unittest.TestCase):
    def test_manifests_share_canonical_skill_and_version(self):
        manifests = [json.loads((ROOT / name).read_text(encoding="utf-8")) for name in (
            "plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"
        )]
        names = {manifest["name"] for manifest in manifests}
        self.assertEqual(names, {"video-sfx-designer"})
        self.assertEqual(len({manifest["version"] for manifest in manifests}), 1)
        self.assertEqual({manifest["license"] for manifest in manifests}, {"MIT"})
        skill = ROOT / manifests[1]["skills"] / "video-sfx-designer" / "SKILL.md"
        content = skill.read_text(encoding="utf-8")
        self.assertRegex(content, r"\A---\nname: video-sfx-designer\ndescription: [^\n]+\n---\n")
        self.assertTrue((skill.parent / "references/motion-demo.md").is_file())
        self.assertTrue((skill.parent / "agents/openai.yaml").is_file())
        for meta in [manifests[0]["extensions"]["com.openai"]["interface"], manifests[1]["interface"]]:
            self.assertTrue((ROOT / meta["logo"]).is_file())
            self.assertTrue((ROOT / meta["composerIcon"]).is_file())

    def test_marketplace_entries_resolve_to_current_plugin(self):
        for path in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
            with self.subTest(path=path):
                manifest = json.loads((ROOT / path).read_text(encoding="utf-8"))
                plugin = manifest["plugins"][0]
                self.assertEqual(plugin["name"], "video-sfx-designer")
                source = plugin["source"]
                self.assertEqual(source if isinstance(source, str) else source["path"], "./")

    def test_main_doc_links_resolve(self):
        for name in ("README.md", "CONTRIBUTING.md", "docs/install.md", "docs/troubleshooting.md"):
            doc = ROOT / name
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if target.startswith(("#", "https://", "http://")):
                    continue
                with self.subTest(document=name, href=target):
                    self.assertTrue((doc.parent / target.partition("#")[0]).exists())
