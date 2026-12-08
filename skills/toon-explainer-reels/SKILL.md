---
name: toon-explainer-reels
description: Make a voiced 2D cartoon-presenter explainer reel (1080x1920, 35-65 s) fully locally and free - a drawn anime host who lip-syncs, changes expression and moves around the frame, a word-by-word headline with coloured keywords, and drawn UI mock-ups acting out each line. Kokoro voice, SVG/HTML drawing, HyperFrames render. Use for "make a reel about X", "explainer reel", "faceless reel with a cartoon host".
---

# toon-explainer-reels

One topic, one reel. A drawn presenter explains it in ~11-13 short lines; each line is a scene whose mock-up acts out exactly what is being said. Everything is free and local: no camera, no editing app, no paid APIs.

Worked example in this repo: `videos/free-google-ai-tools/` (script + sources) and `tools/reels/free_google_ai_tools.py` (the generator). Copy it for a new reel; don't start from scratch.

## Stack (all free)
- **Voice:** Kokoro-82M (Apache-2.0) through the HyperFrames CLI `tts` command. `tools/reels/voice.py` needs Python with `numpy`, `soundfile`, `faster-whisper` (word timings) and ffmpeg.
- **Render:** HyperFrames (Apache-2.0, `npx hyperframes@0.8.188`): every scene is an HTML file animated with GSAP; `hyperframes render` writes the MP4.
- **Presenter:** `tools/reels/duet_anime.py`, an SVG anime bust drawn in code (rig below). Review it with `python tools/reels/presenter_sheet.py sheet.png` (needs Playwright).

## Pipeline
1. **Topic + sources.** Pick a topic people are already sharing. Every fact gets a row in `videos/<slug>/sources.md` with a URL. Made-up UI data on screen carries an `example` tag. Never invent numbers.
2. **Script.** `videos/<slug>/script.json`: one cast entry and ~11-13 lines (~120-170 words). Voice that works: `"voice": "am_puck", "speed": 1.2, "pitch": 1.04, "lang": "en-us", "loud": true`. Write numbers the way they are spoken; the generator's `MERGE` turns them back into digits on screen.
   Structures that work: hook -> promise -> 4-6 items/steps (one per line, a counter ticking up) -> twist -> pay-off -> CTA ("Comment WORD and I'll send it to you").
3. **Voice.** `python tools/reels/voice.py <slug>` writes `assets/voice/*.wav` and `voice.json` (word timings + a per-frame mouth envelope). `"loud": true` adds compression + per-line loudnorm to -14 LUFS.
4. **Project folder.** `videos/<slug>/` with `compositions/`, `assets/voice`, `assets/sfx`, plus `hyperframes.json`, `meta.json`, `package.json` (copy from any HyperFrames project or `npx hyperframes init`).
5. **Generator.** Copy `free_google_ai_tools.py`, change `SLUG`, then rewrite only the per-reel parts: `GAP_AFTER`, `MERGE`, `KEYS` (keyword phrases per line), `META`, the counter table, `POSE_CUES`, `EXPR_CUES`, `PLACE`, `MOVE_CUES`, the scene functions `s01()...` and `sfx_list()`. Run it; change the generator, never the generated HTML.
6. **Check.** `npx hyperframes check --json --no-contrast` until 0 errors.
7. **Look.** `npx hyperframes snapshot --at <t,...>` at the end of every scene, read the contact sheet, fix, repeat.
8. **Render.** `npx hyperframes render --quality delivery --output <slug>_raw.mp4`.
9. **Loudness.** Two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` (measure with `print_format=json`, then apply with the measured values and `linear=true`), `-movflags +faststart`.

## Layout (1080x1920)
- Meta bar (`// 03 - topic` + counter) at top 176; headline at top 236 (Inter 700 72px, keywords Playfair Display italic in the accent colour), built word by word at the spoken time.
- Mock-ups in y 520-1150. The presenter's hair starts around y 1250; keep text above ~1150 (above ~1120 when he punches in).
- Backgrounds: cream paper `#FBF8F2 -> #EFE9DF`; one black scene for the twist; one full red scene for the shock moment.

## Presenter rig (`duet_anime.py`)
- 640x760 bust; groups `#<p>-head`/`#<p>-hairback` (nod), `#<p>-eyes` (blink), `#<p>-look` (pupils), `#<p>-brows`, `#<p>-mc`/`#<p>-mo` (closed/open mouth for lip-sync), `#<p>-body` (breathing), `#<p>-arm-<pose>` for `POSES` = point, aim, palm, thumb, count, shrug, cover.
- Expressions `EXPR`: neutral, happy, wink, shocked, worried (sweat drop), smirk, facepalm, deadpan. `expr_js(p, name, t)` switches them; drive with `EXPR_CUES = [(line, word, name)]`.
- Moves (in the generator's `host_comp`): `PLACE` per scene (left / centre / right, mirrored on the left), `MOVE_CUES` = hop, punch (scale), shake (with motion-blur ghost hands), lean.

## Lessons (each cost a re-render)
- Visuals must finish before the cut: start a mock-up on the word that names it.
- Repeated `fromTo` on one element needs `immediateRender:false` (the `Scene.tw` helper adds it).
- No `tl.call` for text swaps (the renderer seeks); use stacked elements + opacity, or one `onUpdate` tween.
- Never tween `fontSize`; never `repeat: -1`; give every SFX clip its own free track.
- SVG groups placed with `transform="translate()"`: tween an inner group, or GSAP `y` wipes the position.
- Don't scale-pop parts inside `#<p>-look` with `svgOrigin`; plain opacity switches are enough.
- Headline numbers must match the screen exactly.
- If an MP4 host won't feed a scheduler, re-encode with `-movflags +faststart` and try another host.
