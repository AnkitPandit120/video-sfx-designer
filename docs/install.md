# Installation and verification

## Portable skill
```sh
npx skills add AnkitPandit120/video-sfx-designer --skill video-sfx-designer
```
In a supported host, start a new conversation, provide a clip or timed storyboard, and ask for a Video SFX Designer cue sheet. Confirm that a screenshot-only input does not produce invented timecodes.

## Codex plugin
Run `codex plugin marketplace add AnkitPandit120/video-sfx-designer`, then select **Ankit Pandit Tools** in the Codex Plugins directory. For a local-source test, run `codex plugin marketplace add "$(pwd)"` from the cloned repository. No MCP service is required. See [OpenAI's plugin guide](https://developers.openai.com/plugins/build/plugins).

## Claude Code plugin
Run `/plugin marketplace add AnkitPandit120/video-sfx-designer`, then `/plugin install video-sfx-designer@ankitpandit120-tools` and `/reload-plugins`. Invoke `/video-sfx-designer:video-sfx-designer`. From a clone, use `claude plugin validate .` to validate packaging. See the [marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference).

## Cloud directory status
Repository manifests make the skill portable. They do not make it listed in a hosted plugin directory. The OpenAI plugin directory separately requires a verified publisher, a platform project, a submission ZIP, review, and a publish step. No hosted listing is claimed. [Submission requirements](https://developers.openai.com/plugins/deploy/submission)

## Windows desktop helper
Clone the full repository, install Python 3.10+, and run from the repository root in Windows PowerShell:
```powershell
powershell.exe -NoProfile -STA -File .\windows\VideoSfxDesigner.ps1
```
Open `examples/motion-demo.json`, choose **Validate**, then choose **Export as...**. The native WinForms helper edits no source file and creates a new CSV, TSV, or JSON file. It is a source launcher, not a signed installer, model, or audio editor. Interactive GUI behavior is not verified here.

## Python CLI
From the repository root:
```sh
PYTHONPATH=src python3 -m video_sfx_designer validate examples/motion-demo.json
PYTHONPATH=src python3 -m video_sfx_designer export examples/motion-demo.json --format csv --output cues.csv
python3 scripts/check.py
```
Equivalent Windows PowerShell commands:
```powershell
$env:PYTHONPATH = (Join-Path $PWD 'src')
py -3 -m video_sfx_designer validate examples/motion-demo.json
py -3 scripts/check.py
```
