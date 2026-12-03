# Video SFX Designer

**Make the motion audible.** Turn a video edit into a timestamped sound-effects cue sheet, with prompts you can paste into an audio generator. Give it a motion graphic, product demo, UI animation, or short-form edit and ask what should make a sound, when, and why.

| Visual beat | Good starting point | Where to sync it |
| --- | --- | --- |
| Fast lateral move | Light directional sweep | Peak at the end of the move |
| Shapes locking together | Short rise into a dry snap | Snap on the lock frame |
| A UI chip being selected | Soft tactile click | Transient on the selection frame |
| A held shot after a reveal | Leave it quiet | Let the reveal breathe |

[Open the skill](skills/video-sfx-designer/SKILL.md) · [See the worked cue sheet and prompts](skills/video-sfx-designer/references/motion-demo.md)

## Install

Use an agent that supports the Agent Skills format and can inspect your input:

```sh
npx skills add AnkitPandit120/video-sfx-designer --skill video-sfx-designer
```

Or copy the entire `skills/video-sfx-designer` folder (including `references`) to the skills location documented by your agent. The skill itself has no dependencies or API keys.

## Try it

Attach a video and say:

> Use video-sfx-designer to map the strongest visual beats in this cut. Give me timecodes, the event each sound should sync to, and one copyable SFX prompt per cue. Keep it subtle and leave the voice-over clear.

For audio, add: “If an SFX generator is available, generate isolated WAVs for the three hero cues. Keep my source audio unchanged.”

- **Video and audio available:** the skill can account for the original mix.
- **Only frames or a storyboard:** the plan is possible, but timing and audio claims are limited to what the input supports.
- **No SFX generator connected:** use the prompts in your preferred tool. Installing the skill does not add a video model, an SFX generator, or a video editor.

The sample is an original, fictional fixture. No third-party video or audio is bundled.
