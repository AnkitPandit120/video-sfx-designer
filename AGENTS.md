# Repository guidance

- Keep one canonical SKILL.md under skills/video-sfx-designer. Do not duplicate its prompt into plugin packages.
- Keep the Python CLI stdlib-only and offline. Run python scripts/check.py before changing the cue contract or exporter.
- Keep validation, cue timing, and media analysis distinct. Do not claim a host can watch video or render sounds unless its actual capabilities have been checked.
- Test Windows-specific changes separately; parser validation is not proof of GUI behavior. Do not bypass PowerShell policy or change device settings.
- Examples must be original or have an explicit reusable license. Never add customer media, tokens, or credentials to tests.
