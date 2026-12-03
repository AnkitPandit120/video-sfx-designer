# Cue sheet format v1

The JSON handoff is independent of any SFX generator. See [the fixture](../examples/motion-demo.json).

- Top level: `schema_version: 1`, `source_mode` (one of `video_audio`, `video_only`, `timed_frames`, `untimed_storyboard`), `clip_duration_ms` (positive integer or null), and `cues` (array). Optional notes may describe limitations.
- Cue: `id` (unique), `priority` (`hero`, `support`, or `optional`), `precision` (`measured`, `estimated`, or `unknown`), and nonempty `visual`, `effect` and `prompt` strings.
- Timing: `duration_ms` is the asset's target length; `peak_offset_ms` is the location of its transient inside the asset. Both are integer milliseconds, and the peak must land inside the asset. For timed cues, `placement_ms + peak_offset_ms = anchor_ms`. Sort timed cues by placement. All timecodes are relative to clip start. Untimed storyboards must use `precision: "unknown"` and null for both `placement_ms` and `anchor_ms`.
- `timed_frames` approximates timing; it cannot claim measured sync. The CLI checks structural and arithmetic consistency, not whether the suggested sound is creatively right or the source was really inspected.
- CSV and TSV exports have headers, preserve ordering and safely neutralize formula-shaped text for spreadsheet tools. They are interchange tables, not native timeline project files.
- CLI exits: 0 success; 1 invalid cue data; 2 unreadable input, invalid invocation, or export error. `--output` creates a new file and refuses to overwrite an existing one.
