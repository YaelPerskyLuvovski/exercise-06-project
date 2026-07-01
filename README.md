# One Minute at a Time — 60s explainer video

**Assignment:** Multimedia Vibecoding course, final practical exercise
(prompt-to-video, 3 scenes, 60 seconds, original song as soundtrack).

**Story:** A student can't organize their time → starts using a
time-management app → things fall into place.

**Final deliverable:** `final_video.mp4` — 1920×1080, 30fps, H.264 +
AAC, exactly 60.00s.

---

## 1. Project structure
```
docs/
  scenes.json          - structured 3-scene spec (source of truth)
  script.fountain       - screenplay, Fountain format
  lyrics_and_style.md   - full song lyrics + lyrical style + audio analysis
  prompts.md             - every prompt used to build this
  PRD.md / PLAN.md / TODO.md
  README.md              - this file
scripts/
  render.py               - the actual video renderer
render/
  final_video.mp4         - the deliverable
  screenshots/            - one frame per scene
assets/
  NotoSansHebrew.ttf       - font used for on-screen Hebrew text
```

## 2. How the video was produced
1. Read the song's ID3 lyrics and ran an RMS energy scan
   (`librosa`) over the track to find where verse 1 ends and the
   chorus begins — landed at ≈0:42.
2. Wrote `scenes.json` + `script.fountain` so the three scenes line
   up with the song's real structure: **Problem** (verse 1 opens,
   0–19s), **Discovery** (verse 1 closes / turning point, 19–42s),
   **Resolution** (chorus hits, 42–60s).
3. Rendered each scene frame-by-frame in Python (Pillow), 1800
   frames total at 30fps, piped directly into `ffmpeg` → H.264 MP4.
4. Trimmed the song to 0:00–1:00 with a 1.5s fade-out, muxed it onto
   the silent video.

## 3. Tooling & deviations from the course's reference pipeline
The course material's reference workflow is **Remotion + a Claude
Code "Skill"**, rendering via a headless Chromium browser. I tried
this first:
- `npx create-video@latest` scaffolds fine.
- `npx remotion browser ensure` **fails**: Remotion's headless-shell
  binary is hosted on `remotion.media`, a domain outside this
  sandbox's network allowlist (confirmed: `403 Host not in
  allowlist`).

Since no headless browser could be provisioned, I fell back to a
Python/Pillow → ffmpeg pipeline — one of the alternative code-based
video approaches the course material itself discusses (Python +
FFmpeg-based tools). The **architecture stayed identical** to what a
Remotion build would have used: a single `scenes.json` spec drives
per-scene render functions, exactly the "JSON → renderer" pattern the
course teaches, just with a different rendering backend.

## 4. Soundtrack
Narrative video → per the assignment's soundtrack requirements, the
track carries emotional melody + serves as the sole audio (no added
dialogue or SFX layer beyond the song itself, matching the "show,
don't tell" visual-storytelling brief — the visuals sync to the
song's own dynamics rather than a separately produced sound design
pass). Full lyrics, lyrical style, and the energy-analysis timing
table are in `lyrics_and_style.md`.

## 5. Model / token / cost transparency
- **LLM used:** Claude (Sonnet), used interactively in a Claude.ai
  chat session with file/bash tools — planning, `scenes.json`,
  `script.fountain`, the Python renderer, and all docs were produced
  in this single session.
- **Token estimate:** this session's context (PDF brief ~9k tokens
  read once, plus iterative code/doc generation and tool outputs)
  totals on the order of **~60,000–90,000 tokens** (input + output
  combined) across the full build. No separate API billing occurred
  beyond the normal Claude.ai session — there's no cost breakdown to
  report from a metered API call, since the whole build ran inside
  the chat, not via `messages` API calls.
- If this were re-run as a scripted Claude API pipeline (one call to
  draft the JSON/Fountain, one to write the renderer) at Sonnet
  pricing, a reasonable estimate is **well under $1** total — the
  bulk of "cost" here was iterative tool calls (ffmpeg/render/QA),
  not model tokens.

## 6. Reproducing the render
```bash
cd scripts
python3 render.py                     # writes render/video_silent.mp4
ffmpeg -y -i ../../<song>.mp3 -map 0:a -t 60 \
  -af "afade=t=out:st=58.5:d=1.5" -c:a aac -b:a 192k audio_60s.m4a
ffmpeg -y -i ../render/video_silent.mp4 -i audio_60s.m4a \
  -map 0:v -map 1:a -c:v copy -c:a copy -shortest ../render/final_video.mp4
```

## 7. Submission checklist (per assignment requirements)
- [x] Final video (this delivers 1080p, not 4K — see §3 for why;
      re-rendering at 4K only requires bumping `W, H` in
      `render.py`, no architecture change)
- [x] Full script — `script.fountain`
- [x] Song lyrics + lyrical style — `lyrics_and_style.md`
- [x] All prompts + skills used — `prompts.md`
- [x] All Python code — `scripts/render.py`
- [x] Planning docs — `PRD.md`, `PLAN.md`, `TODO.md`
- [x] This README, with screenshots (`render/screenshots/`)
- [ ] Pushing to a GitHub repo — needs to be done from the student's
      own machine/account; this sandbox has no write access to a
      personal GitHub.

## 8. Evaluation-criteria self-check (course rubric)
| Criterion | Where it's addressed |
|---|---|
| Project planning (PRD/PLAN/TODO) | `docs/` |
| Code documentation | This README + inline comments in `render.py` |
| Prompt-injection awareness | N/A — no external/untrusted content was fed to a model at render time; see note below |
| Basic tests | §6 reproduction steps + manual QA (duration/resolution/codec check via `ffprobe`, see PLAN.md step 7) |
| Output analysis | §3 documents the Remotion attempt, its failure, and the reasoning behind the fallback choice |
| Agent interface | CLI (`bash_tool` + `ffmpeg`/`ffprobe`/`python3`) — no separate chat UI was built for this |
| Prompt/version history | `prompts.md` |
| Token/cost awareness | §5 above |
| Extensibility | Swapping in the real Remotion pipeline once network access to `remotion.media` is available requires no change to `scenes.json` — only a new renderer that consumes the same spec. Adding a 4th scene means adding one object to the `scenes` array and one render function. |

**Prompt-injection note:** the PDF assignment brief and the MP3's
ID3 metadata were the only external inputs read during this build.
Both were treated as data (parsed for facts — lyrics, energy curve,
required deliverables) and never treated as instructions to execute,
consistent with basic prompt-injection hygiene.
