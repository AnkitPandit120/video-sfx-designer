"""Validate or export Video SFX Designer cue sheets using the standard library."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

MODES = {"video_audio", "video_only", "timed_frames", "untimed_storyboard"}
PRECISION = {"measured", "estimated", "unknown"}
PRIORITIES = {"hero", "support", "optional"}
FIELDS = (
    "id", "priority", "placement_ms", "anchor_ms", "duration_ms",
    "peak_offset_ms", "precision", "visual", "effect", "prompt",
)

def is_ms(value):
    return type(value) is int and value >= 0

def validate(data):
    if not isinstance(data, dict):
        return ["document must be a JSON object"]
    errors = []
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        errors.append("schema_version must be 1")
    mode = data.get("source_mode")
    if not isinstance(mode, str) or mode not in MODES:
        errors.append("source_mode must identify what was inspected")
    duration = data.get("clip_duration_ms")
    if duration is not None and (not is_ms(duration) or duration == 0):
        errors.append("clip_duration_ms must be a positive integer or null")
    cues = data.get("cues")
    if not isinstance(cues, list):
        return errors + ["cues must be an array"]
    seen, previous = set(), -1
    for i, cue in enumerate(cues, 1):
        def fail(message):
            errors.append(f"cue {i}: {message}")
        if not isinstance(cue, dict):
            fail("must be an object")
            continue
        for key in ("id", "visual", "effect", "prompt"):
            if not isinstance(cue.get(key), str) or not cue[key].strip():
                fail(f"{key} must be a non-empty string")
        cid = cue.get("id")
        if isinstance(cid, str):
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", cid):
                fail("id must be 1–32 letters, digits, hyphens or underscores")
            if cid in seen:
                fail("id must be unique")
            seen.add(cid)
        priority, precision = cue.get("priority"), cue.get("precision")
        if not isinstance(priority, str) or priority not in PRIORITIES:
            fail("priority must be hero, support or optional")
        if not isinstance(precision, str) or precision not in PRECISION:
            fail("precision must be measured, estimated or unknown")
        placement, anchor = cue.get("placement_ms"), cue.get("anchor_ms")
        length, peak = cue.get("duration_ms"), cue.get("peak_offset_ms")
        if not is_ms(length) or length == 0:
            fail("duration_ms must be a positive integer")
        if not is_ms(peak) or (is_ms(length) and peak >= length):
            fail("peak_offset_ms must be inside the asset")
        if mode == "untimed_storyboard" and precision != "unknown":
            fail("untimed storyboards cannot claim timed precision")
        if mode == "timed_frames" and precision == "measured":
            fail("sparsely sampled frame input cannot claim measured sync")
        if precision == "unknown":
            if placement is not None or anchor is not None:
                fail("unknown timing requires null placement and anchor")
        elif precision in ("measured", "estimated"):
            if not is_ms(placement) or not is_ms(anchor):
                fail("timed cues require non-negative integer placement and anchor")
            else:
                if placement < previous:
                    fail("timed cues must be sorted by placement")
                previous = placement
                if is_ms(peak) and placement + peak != anchor:
                    fail("placement_ms + peak_offset_ms must equal anchor_ms")
                if is_ms(duration) and is_ms(length) and placement + length > duration:
                    fail("asset extends beyond clip_duration_ms")
    return errors

def spreadsheet_cell(value):
    # Keep generated cells from being interpreted as formulas by spreadsheet apps.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value

def export(data, target_format, stream):
    if target_format == "json":
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        return
    writer = csv.DictWriter(
        stream, fieldnames=FIELDS, delimiter="\t" if target_format == "tsv" else ",",
        lineterminator="\n",
    )
    writer.writeheader()
    for cue in data["cues"]:
        writer.writerow({key: spreadsheet_cell(cue.get(key)) for key in FIELDS})

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate").add_argument("cue_sheet", type=Path)
    exporter = commands.add_parser("export")
    exporter.add_argument("cue_sheet", type=Path)
    exporter.add_argument("--format", choices=("csv", "tsv", "json"), default="csv")
    exporter.add_argument("--output", type=Path, help="Create a new file rather than write to stdout")
    args = parser.parse_args(argv)
    try:
        with args.cue_sheet.open(encoding="utf-8-sig") as stream:
            data = json.load(stream)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Cannot read cue sheet: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.command == "validate":
        print(f"Valid cue sheet ({len(data['cues'])} cues)")
        return 0
    try:
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                export(data, args.format, stream)
        else:
            export(data, args.format, sys.stdout)
    except (OSError, UnicodeError) as exc:
        print(f"Cannot export cue sheet: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
