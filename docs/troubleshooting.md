# Troubleshooting

| Symptom | What to check |
| --- | --- |
| Agent cannot open a video link | Supply the actual file or timestamped frames to the host. Do not make up visual events or sync frames. |
| No WAV output | Check that the host has an authorized SFX generator. The skill produces cues and prompts without one. Neither the Python CLI nor the Windows helper renders sound. |
| Cue fails validation | Check that placement plus the asset's peak offset equals the target anchor, and that the asset fits within the clip. See [the cue sheet format](cue-sheet-format.md). |
| Export refuses an existing filename | Choose a new path. The CLI and Windows helper do not overwrite existing files. |
| Plugin not visible after installing | Check the exact marketplace and host commands in [installation](install.md), then reload the client. A GitHub marketplace is not a hosted cloud listing. |
| Windows cannot launch the helper | Use Windows PowerShell 5.1 in STA mode and Python 3.10+. Keep the launcher in the full source tree. If organizational execution policy blocks the script, follow your organization’s policy or use the Python CLI; do not bypass the policy. |

Report bugs with a small anonymized example following [the contribution guide](../CONTRIBUTING.md).
