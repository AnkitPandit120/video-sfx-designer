# Contributing

Start with [the repository map](README.md#repository-map) and [cue sheet format](docs/cue-sheet-format.md).

1. Keep the change scoped: skill instructions belong in the canonical skill, output validation in Python, and Windows UI in its launcher.
2. Add an original minimal fixture or test that shows the problem before the fix. Never add customer footage, generated audio without redistribution rights, credentials, or unpublished work.
3. Run `python scripts/check.py` from the checkout before sending a pull request. If changing Windows UI, also test the file picker, validate a good and a bad JSON sheet, then export to a path with spaces. If changing plugin manifests, check discovery and invoke the skill in each host you claim to support.
4. State what you tested in the pull request. In particular, a PowerShell syntax check does not verify the Windows GUI, and a JSON manifest check does not verify a hosted listing.

For a bug report, include OS/client version, exact command, exit status where applicable, a small anonymized cue-sheet sample, and expected versus actual behavior.
