# PRD — "One Minute at a Time" (60s explainer video)

## Background
Final practical assignment for the *Multimedia Vibecoding* course
("Vibe Coding for Management Students"). The exercise asks for a
60-second, code-generated explainer video with three scenes and a
background song, produced end-to-end via prompt-to-video workflow.

## Story
A student can't organize their time. They start using a
time-management app. Things fall into place.

## Goals
- 60-second MP4 video, three clearly distinguishable scenes.
- Background song ("One Minute at a Time", supplied MP3) drives the
  pacing and emotional arc.
- Scenes map onto the song's own structure (verse = problem, verse
  close = discovery, chorus = resolution) rather than being cut
  arbitrarily.
- Deliver the full production chain, not just the MP4: script (JSON +
  Fountain), prompts, code, planning docs, and a cost/token report.

## Non-goals
- No real people, no copyrighted characters/brands.
- No dialogue — story is told visually + through the song's lyrics,
  per the course's "show, don't tell" principle.

## Success criteria
- Video is exactly 60s, audio and video in sync, no clipping.
- Each scene is visually distinct (palette, mood, animation) and
  matches its `on_screen_text` beat from `scenes.json`.
- Full asset trail (JSON, Fountain, prompts, code, docs) present in
  the delivered project.

## Constraints discovered during build
- The course's reference pipeline (Remotion + Claude Code Skill,
  rendered via headless Chromium) could not run in this sandbox: the
  headless-browser binary Remotion needs is hosted on
  `remotion.media`, which is outside the environment's network
  allowlist (confirmed via a direct `npx remotion browser ensure`
  attempt — 403 / host not in allowlist).
- **Substitution made:** the video was produced with a Python
  (Pillow + NumPy) frame renderer piped directly into `ffmpeg`, one
  of the alternative code-based pipelines the course material itself
  lists (Section 5.1) as valid when a full DOM/React renderer isn't
  available. The JSON-driven, scene-by-scene architecture is kept
  identical to what the Remotion pipeline would have used — only the
  rendering backend changed.
- This substitution and its reasoning are logged in `README.md`
  under "Tooling & deviations" for full transparency.
