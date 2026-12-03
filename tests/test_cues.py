import copy
import csv
import io
import json
import unittest
from pathlib import Path
from video_sfx_designer.__main__ import export, validate

EXAMPLE = json.loads((Path(__file__).resolve().parents[1] / "examples/motion-demo.json").read_text(encoding="utf-8"))

class CueSheetTests(unittest.TestCase):
    def setUp(self):
        self.sheet = copy.deepcopy(EXAMPLE)

    def test_fixture(self):
        self.assertEqual(validate(self.sheet), [])

    def test_untimed_without_invented_anchors(self):
        self.sheet["source_mode"] = "untimed_storyboard"
        self.sheet["clip_duration_ms"] = None
        for cue in self.sheet["cues"]:
            cue.update(precision="unknown", placement_ms=None, anchor_ms=None)
        self.assertEqual(validate(self.sheet), [])
        self.sheet["cues"][0]["anchor_ms"] = 1230
        self.assertTrue(validate(self.sheet))

    def test_bad_sync_and_out_of_bounds(self):
        self.sheet["clip_duration_ms"] = 1000
        self.sheet["cues"][0]["anchor_ms"] += 1
        self.assertIn("cue 1: placement_ms + peak_offset_ms must equal anchor_ms", validate(self.sheet))
        self.assertIn("cue 1: asset extends beyond clip_duration_ms", validate(self.sheet))

    def test_estimates_required_for_sampled_frames(self):
        self.sheet["source_mode"] = "timed_frames"
        self.assertTrue(validate(self.sheet))
        for cue in self.sheet["cues"]:
            cue["precision"] = "estimated"
        self.assertEqual(validate(self.sheet), [])

    def test_export_escapes_spreadsheet_formulas(self):
        self.sheet["cues"][0]["visual"] = " =1+1"
        out = io.StringIO()
        export(self.sheet, "tsv", out)
        item = next(csv.DictReader(io.StringIO(out.getvalue()), delimiter="\t"))
        self.assertEqual(item["visual"], "' =1+1")
        self.assertEqual(item["anchor_ms"], "1230")

    def test_bad_field_types_and_duplicates(self):
        self.sheet["schema_version"] = True
        self.sheet["cues"][1].update(id="S01", placement_ms=True, priority=[])
        errors = validate(self.sheet)
        self.assertTrue(any("version" in error for error in errors))
        self.assertTrue(any("unique" in error for error in errors))
        self.assertTrue(any("priority" in error for error in errors))

if __name__ == "__main__":
    unittest.main()
