# Video SFX Designer

**Make the motion audible.** Give an agent your video edit and get a timestamped sound-effects cue sheet: what sound to use, where its main transient should land, and a standalone prompt you can paste into an SFX generator.

[Quick start](#quick-start) · [Example cues](skills/video-sfx-designer/references/motion-demo.md) · [Installation](docs/install.md) · [Cue sheet format](docs/cue-sheet-format.md)

| Visual beat | Suggested sound | What to sync |
| --- | --- | --- |
| Dots converge | Airy directional sweep | Crest as the dots meet |
| Bars lock into place | Tight synth rise and dry snap | Snap on the lock frame |
| Selection chip lands | Light tactile click | Click at contact |
| Low-motion hold | Intentional silence | Let the reveal breathe |

## Quick start

```sh
npx skills add AnkitPandit120/video-sfx-designer --skill video-sfx-designer
```

You can also [preview the skill on Skills.sh](https://www.skills.sh/ankitpandit120/video-sfx-designer/video-sfx-designer) before installing.

Attach a clip to a supported agent and ask:

> Use Video SFX Designer to map the strongest visual beats in this cut. Give me cue timecodes, what each sound syncs to, and one copyable prompt per cue. Keep the voice-over clear and leave quiet holds alone.

For audio: “If an SFX generator is available, render isolated WAVs for the hero cues. Keep my source audio unchanged.”

## Choose the entry point

| Entry point | What it gives you | Requirements |
| --- | --- | --- |
| Portable Agent Skill | A motion-led cue sheet and prompts; optional audio when the agent has an SFX generator | A compatible agent; clip, timed frames, or storyboard |
| Codex or Claude Code plugin | Marketplace manifests and the same portable skill; no duplicate prompt logic | A compatible client; see [install guide](docs/install.md) |
| Python CLI | Validate cue timing, then export CSV, TSV, or JSON locally | Python 3.10+, no libraries or account |
| Windows desktop helper | Native WinForms file picker, validation and export; no command typing after launch | Windows PowerShell 5.1 and Python 3.10+; source launcher, not a signed installer |

The skill does not install a video model, audio generator, or video editor. If a host only sees screenshots, cues are untimed or estimated. No private video is uploaded by the CLI or Windows helper. Cloud directory publication is separate from installing the GitHub plugins.

## Try a real cue-sheet workflow

From a clone on macOS or Linux:

```sh
python3 scripts/check.py
PYTHONPATH=src python3 -m video_sfx_designer export examples/motion-demo.json --format csv --output cues.csv
```

On Windows PowerShell, run:

```powershell
powershell.exe -NoProfile -STA -File .\windows\VideoSfxDesigner.ps1
```

Open `examples/motion-demo.json` in the helper, validate it, then export to a new file. See [the original fixture](examples/motion-demo.json) and [three worked prompts](skills/video-sfx-designer/references/motion-demo.md). The fixture is original and synthetic; no third-party video or audio is bundled.

## Repository map

```text
skills/video-sfx-designer/  Agent instructions, UI metadata and worked example
src/video_sfx_designer/     Offline cue-sheet validator and exporter
scripts/                   Repeatable development checks
tests/                     Cue, CLI and packaging regressions
windows/                   Native Windows PowerShell / WinForms helper
examples/                  Original sample cue sheet
docs/                      Install, troubleshooting and cue-sheet specification
.codex-plugin/             Codex plugin metadata
.claude-plugin/            Claude Code plugin and marketplace metadata
.agents/plugins/           Codex marketplace entry
.github/workflows/         Platform matrix and Windows syntax check
```


- [skills/](skills/) — canonical instructions, agent UI metadata, and a worked example.
- [src/](src/) — standard-library Python validator and exporter.
- [windows/](windows/) — native desktop helper source.
- [scripts/](scripts/) and [tests/](tests/) — test runner and timing/validation regressions.
- [examples/](examples/) and [docs/](docs/) — sample output, compatibility notes, installation, and cue format.
- [plugin.json](plugin.json), [.codex-plugin/](.codex-plugin/), and [.claude-plugin/](.claude-plugin/) — plugin metadata. The Codex marketplace entry lives under [.agents/plugins/](.agents/plugins/).

[Troubleshooting](docs/troubleshooting.md) · [Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## Verification and scope

Twelve Python tests pass, covering cue rules, CLI round trips, packaging, and documentation links. The check script also runs the sample validation and export commands. GitHub Actions is configured for Linux, macOS and Windows. The [Windows smoke job](https://github.com/AnkitPandit120/video-sfx-designer/actions/workflows/windows-smoke.yml) opened WinForms, exercised validation, and checked CSV, TSV, and JSON exports. Manual file dialogs and end-to-end plugin installs are not verified. For bugs, share a minimal cue-sheet fixture and what you expected; do not attach private footage.

[MIT License](LICENSE)
