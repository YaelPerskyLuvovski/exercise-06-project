# Prompts used in this production

## Model
Claude (Sonnet), used directly in a Claude.ai chat session with
bash/file-creation tools — not the standalone Claude Code CLI, and
not the `remotion-dev/skills` Skill (see "Tooling & deviations" in
README.md for why).

## 1. Script + JSON generation prompt (self-directed, Step 1 of PLAN.md)
```
Given the uploaded song's lyrics/ID3 metadata and the assignment's
required structure, design a 3-scene JSON spec (Problem / Discovery /
Resolution) for a 60-second video about a student who can't manage
their time, starts using a time-management app, and gets it together.
Anchor scene cut-points to the song's actual verse/chorus boundary
(found via RMS energy analysis), not to arbitrary timestamps. Output:
scenes.json + script.fountain.
```

## 2. The "decisive prompt" (per course terminology, Section 7.1.1) —
the instruction that determined the render's look and motion, given
to the frame-rendering code itself:
```
Three scenes, Pillow + ffmpeg pipeline, 1920x1080, 30fps.
Scene 1 (Problem, 0-19s): coral/red palette, spinning clock,
colliding red calendar blocks, sticky notes piling up, a simple
round-headed avatar shaking with rising stress. Text fades in once,
short.
Scene 2 (Discovery, 19-42s): palette crossfades red -> blue. A phone
appears, avatar taps an app icon, a task list slides in item by item,
red sticky notes morph into color-coded calendar blocks snapping into
place. Avatar posture straightens.
Scene 3 (Resolution, 42-60s): bright blue/gold palette, fully
organized calendar, checkmarks pop in on the beat, avatar stands tall
and smiles, soft confetti drifts, fade to brand color at the very
end.
No real people, no logos, no copyrighted characters — flat geometric
illustration only.
```

## 3. Audio prompt (ffmpeg)
```
Trim One_Minute_at_a_Time.mp3 to 0:00-1:00, apply a 1.5s fade-out at
the very end, mux against the rendered silent video track, output
H.264 + AAC MP4.
```

## Skills / tools actually invoked
- `bash_tool` — audio inspection (`ffprobe`), ID3 read (`mutagen`),
  RMS energy scan (`librosa`), frame rendering (`Pillow`/`numpy`),
  encoding/muxing (`ffmpeg`).
- Attempted: `npx create-video@latest`, `npx remotion browser ensure`
  — both part of the course's intended Remotion pipeline; the second
  failed with a network-allowlist error (documented in README.md and
  PRD.md) and triggered the fallback to the Python pipeline described
  above.
