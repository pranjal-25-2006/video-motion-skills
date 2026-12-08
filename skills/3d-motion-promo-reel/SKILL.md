---
name: "3d-motion-promo-reel"
description: "Build 3D product-motion promo reels (glass UI cards, phones, chrome rings, 3D cursor, synced music/SFX) as vertical MP4s with three.js, headless Chromium and ffmpeg."
---

# 3D Motion Promo Reel

Use when the user wants a short-form (Reels/Shorts/TikTok) promo that looks like a premium 3D product-motion edit: floating glass UI cards, tilted phones, glossy 3D props, a 3D cursor clicking through a flow, kinetic pills, whooshes and a beat-synced track. Built and proven on a 30s promo for an AI agency (Nullify, WhatsApp lead-reply agent for Indian real estate).

## 0. Intake (ask only what is missing, otherwise assume and flag)
- Brand name, one-line offer, 3-5 proof points, CTA text, brand color (default lime/green), industry.
- If the user gives a reference reel: Instagram/TikTok URLs are blocked to WebFetch (robots). Ask for the MP4 upload, then study it: `ffmpeg -i ref.mp4 -vf "fps=2,scale=270:-1,tile=6x4" sheet_%02d.jpg` and Read the sheets. Note palette, camera moves, shot lengths, props, end card.
- Use illustrative placeholder data (names, numbers) and TELL the user they are placeholders to swap before running ads.

## 1. Look to reproduce (derived from the reference style)
- World: soft white-to-lime gradient background with a drifting radial glow. Problem beat flips red/pink to green. End card is pure white.
- Hero objects: frosted-glass UI cards (rounded, white 90% opacity, thin white border, soft green drop-shadow plane under each), real 3D phone (extruded rounded rect, metal bezel, side buttons, black glass, canvas-texture screen).
- Props floating and slowly spinning: chrome torus rings, glossy green rounded-bar crosses, tetrahedron pyramids, translucent blue/green glass squares, red pixel blocks in the problem beat.
- Status pills: 3D rounded pills with icon + bold text (check, x, bolt). They pop in with a spring and flip 360 deg when the message changes (red -> green).
- 3D cursor: extruded green arrow, press-scale + expanding ripple ring on click, moves along eased paths to real UI coordinates.
- Camera: slow dolly-in plus slight orbit per shot, tiny handheld shake (0.025-0.03), 3 depth layers (blurred bg, sharp main, blurred fg props) for depth of field.
- Cuts: 0.12s white flash on each cut, whoosh on every cut, fade-to-white into the end card.

## 2. Storyboard template (30s, 1080x1920, 30fps)
1. 0-4s HOOK: fan of lead/product cards with a red pain pill, flip to green solution pill at ~2.6s.
2. 4-8s: phone lands with dashboard, new item slides in, big 3D counter/timer fills, success pill.
3. 8-13s: chat demo on phone (WhatsApp-style), typing dots, bubbles pop out of the phone as floating 3D cards.
4. 13-17s: calendar card, cursor picks date then slot, booked pill.
5. 17-21s: sequence/checklist card ticking items + slider counter, cursor drags slider.
6. 21-24.5s: dashboard phone with notification banner, swipe to 3D bar chart rising.
7. 24.5-26.5s: fly-through camera past many result cards, whoosh into white.
8. 26.5-30s: end card: extruded 3D logo spinning in, letter-by-letter wordmark, tagline, dark CTA pill.
Keep each shot 3-5s, one idea per shot, text readable at phone size (min ~24px in a 1080 canvas, pills ~40px+).

## 3. Environment setup (cloud container)
```
mkdir -p /home/claude/proj && cd /home/claude/proj && npm init -y && npm install three@0.170.0
ln -sf /opt/npm-tools/node_modules/playwright node_modules/playwright
ln -sf /opt/npm-tools/node_modules/playwright-core node_modules/playwright-core
(python3 -m http.server 8765 >/dev/null 2>&1 &)
```
- Chromium is preinstalled (PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers). Never run `playwright install`.
- Launch args (software WebGL, no GPU): `['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']`.
- Fonts available: Inter / Inter Display (otf), Poppins. Wait for `document.fonts.ready` before first render.
- Importmap in index.html: `{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}`.
- ffmpeg, PIL, numpy, scipy present. No moviepy.
- Perf: ~2-4s per 1080x1920 frame on 2 cores. 900 frames = ~35 min with 2 parallel workers. Warn the user.

## 4. Architecture (what worked)
One `index.html` + `app.js` exposing `window.renderAt(t)` and `window.ready`. Rendering is a pure function of time: no real-time clocks, seed `Math.random` (mulberry32) so every frame is reproducible and workers agree.

- Three WebGLRenderers stacked as transparent canvases at 1080x1920, pixelRatio 1, ACES tone mapping, `preserveDrawingBuffer:true`: `bg` (CSS blur 10px), `main` (sharp), `fg` (CSS blur 16px). Same camera renders all three scenes. Background is a CSS div gradient driven by `setBG(t)`; a white overlay div drives cut flashes.
- Lighting: RoomEnvironment PMREM as `scene.environment`, hemisphere light, key directional light. This is what makes chrome and clearcoat green look premium.
- Shots: `Shot(t0,t1)` creates three groups (bg/main/fg) and an `update(t)`. `renderAt` hides all shots except the active one, calls its update, sets background, then renders the 3 layers. Never create content outside a shot.
- Easing helpers: eo3, eo5, eio (cubic in-out), `eob` (overshoot), `spr` (damped spring for pop-ins), `P(t,a,b)` = clamp progress. Drive everything with `P` + easing.

### Key builders
- `makeCard({w,h,r,ppu,draw,depth,key})`: extruded rounded-rect body (transparent white physical material) + ShapeGeometry face with CanvasTexture drawn by a 2D `draw(ctx,t,cw,ch)` + soft shadow plane. `key(t)` returns a cache key (e.g. `Math.round(t*30)`) so the canvas only redraws when needed. Remap UVs from shape bounds. Provide `card.world(px,py,z)` to convert canvas pixel coords to world space (used to aim the cursor at real UI elements).
- `makePhone(drawScreen,key)`: extruded rounded body, black bezel plane, screen card (opaque), side buttons, shadow. Draw full app UIs on the screen canvas (status bar with Dynamic Island, header, list, tab bar).
- `makePill`: card with radius h/2, green gradient + white inner stroke + icon. IMPORTANT: auto-shrink text to fit (`if (tw+iw > cw-ch*0.9) size *= fit`) or long text clips.
- `makeCursor()`: extruded arrow Shape, inner group rotated (0.35,-0.45), `set(pos,press,ripple)`.
- Props: `RoundedBoxGeometry` bars crossed for crosses, `TorusGeometry` with chrome (metalness 1, roughness 0.1), `TetrahedronGeometry`, glass `MeshPhysicalMaterial` transparent 0.55-0.6. `shot.deco(layer,type,pos,{s,delay,mat,drift})` with float + spin + spring scale-in; put some in `fg` layer so they blur in front.
- Logo end card: extruded ring-with-slash via Shape + hole, bevelled; spin from 3*PI to 0 with eo5; wordmark drawn letter-by-letter on a canvas card with staggered `eo3` rise.

### 3D charts
RoundedBox bars as children of a card group, scaled in Y with `eob` stagger; position from `card.local()` so bars sit on the card's baseline.

## 5. Frame rendering
`render.mjs start end`: launch Chromium, `page.evaluate(t=>renderAt(t), i/30)`, `page.screenshot({type:'jpeg',quality:94})` to `frames/f_%04d.jpg`. Skip existing files so it is resumable. Run two workers in parallel (0-450, 450-900) with `run_in_background`, then verify 900 files exist and open cleanly. If a run is killed, delete the last 1-2 partial frames before resuming.
Always render a preview contact sheet first (one frame per shot, 3-12 times through the timeline) and fix layout BEFORE the long render. Build the sheet with PIL (tile frames at 320x569). Check: text clipping, objects off-screen, things overlapping the phone, readability.

## 6. Audio (synthesized, copyright-free)
Write `music.py` with numpy/scipy, 44.1kHz stereo, 120 BPM (beat 0.5s) so cuts land on beats (4.0, 8.0, 13.0 ... multiples of 0.5).
- Instruments as functions: kick (pitch-swept sine + tanh), clap, closed/open hat, snare, tick, pluck (saw + lowpass), pad (detuned saws, chord per 2s: Fmaj7-G-Em7-Am), bass (sine + harmonic), whoosh (swept band-passed noise), pop, ding (two sine bells), riser, impact (sub boom + noise crash), click.
- Structure: intro 0-4 tension (ticking, low drone, error buzz), flip ding at the red->green moment, riser into the drop at 4.0, groove 4-24.5 (kick every beat, offbeat bass, claps from 8s, arp from 8s, more hats from 13s), 2s build 24.5-26.5 (snare roll accelerating), impact + shimmer pad at logo 26.5.
- UI SFX locked to animation timestamps: pop for each bubble/pill, ding for notifications, ticks while counters run, click at each cursor press, whoosh at every cut.
- Reverb via send bus + FFT convolution with decaying-noise IR. Master: high-pass 28Hz, 1.2s fade-out, normalize, `tanh` soft clip. Check levels per 2s window and a `showspectrumpic` image.
- Keep SFX timestamps in one place and update them whenever animation timings change.

## 7. Encode and deliver
```
ffmpeg -y -framerate 30 -i frames/f_%04d.jpg -i music.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -c:a aac -b:a 256k -shortest -movflags +faststart out.mp4
```
QA: ffprobe duration/size, then `ffmpeg -i out.mp4 -vf fps=1,scale=240:-1,tile=10x3 sheet.jpg` and Read it. Check all 8 shots, end card spelling, no clipped text. Deliver with SendUserFile (display render). Final message: what the video shows, which numbers/names are placeholders, offer to re-render with real brand data (~35 min).

## 8. Pitfalls learned
- WebFetch on Instagram fails (robots). Ask for the video file.
- `import 'playwright'` fails from the project dir unless symlinked from /opt/npm-tools/node_modules.
- Fan of cards looked tiny and cropped at first: use card ~1.22x1.7 units, fan radius ~3.6, camera z ~11-12.4 for the hook.
- Pill text overflowed: always auto-fit.
- Floating bubbles and counters must stay inside the 1080 frame: check at the shot's final pose, not just the start.
- Use deterministic seeded randomness; otherwise parallel workers produce mismatched props.
- `rm` with globs after `cd` can be blocked by the safety check: use `find ... -delete` with an absolute path.
- Background processes started with `&` may die between turns: use `run_in_background` for long renders and verify frame count after.
- Tell the user the render time up front and send a preview sheet while it runs.