# PLAN

1. **Inputs** — read the supplied MP3 and PDF assignment brief.
2. **Audio analysis** — read ID3 lyrics/metadata; run an RMS energy
   scan over the track to locate the verse→chorus boundary, so the
   60s cut and the three scene cut-points land on real musical
   transitions instead of arbitrary timestamps.
3. **Script & JSON** — write `script.fountain` (screenplay) and
   `scenes.json` (structured spec: timings, palette, beats, on-screen
   text) *before* touching any rendering tool — matching the course's
   "script before tools" principle.
4. **Rendering environment** — attempt the course's recommended
   Remotion + Claude Code Skill pipeline; on failure (sandboxed
   network blocks the headless-browser download), fall back to a
   Python/Pillow/ffmpeg pipeline driven by the same JSON spec.
5. **Build scenes** — implement one render function per scene
   (Problem / Discovery / Resolution), each reading its timing and
   text straight out of `scenes.json`.
6. **Encode** — pipe raw frames into `ffmpeg` (H.264, 1080p, 30fps),
   trim the song to 0:00–1:00 with a short fade-out, mux audio+video.
7. **QA** — verify duration, sync, resolution, and that the file
   plays cleanly.
8. **Docs** — write `README.md`, `prompts.md`, token/cost estimate,
   capture scene screenshots.
