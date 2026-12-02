# "If a Chihuahua got dropped in the Sahara…": a fennec fox build ad

A 36.4 s "build an animal" ad in two formats:

- `dillons-chihuahua-fennec-vertical.mp4`: 1080×1920 (Reels, TikTok, Shorts, Stories)
- `dillons-chihuahua-fennec-square.mp4`: 1080×1080 (feed posts)

Copy for posting (caption, pinned comment, description) is in [caption.md](caption.md).

## The format

The ad follows the viral "you built a ___" template:
- The hook is spoken in the first second.
- A chain of problem → "So…" → "But…" beats follows, each with an everyday comparison.
- It ends on a reveal and a comment question.

Captions light up word by word, so the ad works with the sound off. Red labels mark a problem and cyan labels mark the fix. The paper dog changes shape on screen at each "So…".

| Time | Beat | Labels |
|---|---|---|
| 0.0 | "What if a tiny Chihuahua got dropped in the Sahara?" (it falls in and lands) | SAND: 140°F |
| 3.5 | Paws burn → fur grows under its feet, like snow boots | ✗ PAWS BURNING → ✓ HEATPROOF PAWS |
| 8.9 | Overheating → ears grow huge, like two radiators | BODY TEMP: 106°F → ✓ BUILT-IN RADIATORS |
| 13.7 | Sticks out → coat turns sand-coloured, like camouflage | ⚠ EASY TO SPOT → ✓ SAND CAMO |
| 18.3 | No water → kidneys save every drop, for days (x-ray cutaway) | WATER: 0 → ✓ DAYS WITHOUT A DRINK |
| 23.1 | A jackal smells lunch → digs a burrow and vanishes | ⚠ JACKAL! → ✓ GONE IN SECONDS |
| 28.7 | Pops back up: "Congratulations… you built a FENNEC FOX." | FENNEC FOX stamp |
| 32.6 | End card: "Which dog should I drop somewhere next?" plus booking info | |

The dog is a single 2D paper cut-out card, redrawn every frame from shape parameters so it can morph:
- fur soles
- ear size
- coat colour
- muzzle and tail shape (chihuahua → fennec)
- an x-ray cutaway

It stands in a 3D desert set and casts a real shadow. Everything is in `fennec.html`.
Music and sound effects are synthesized by `soundtrack.py` (nothing sampled or licensed).

## Rebuilding

1. Serve the repo on port 8765 (for `js/three.min.js` and the logo art).
2. Serve this folder on 8766.
3. Run `node render.js frames 1080 1920` to render the frames for ffmpeg.
4. Run `python3 soundtrack.py soundtrack.wav` to write the audio. It was mixed to −18 LUFS with ffmpeg's `loudnorm`.
