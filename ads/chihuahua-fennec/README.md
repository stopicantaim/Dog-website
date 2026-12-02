# "If a Chihuahua got dropped in the Sahara…": a fennec fox build ad

A 36.7 s "build an animal" ad with a voiceover, in two formats:

- `dillons-chihuahua-fennec-vertical.mp4`: 1080×1920 (Reels, TikTok, Shorts, Stories)
- `dillons-chihuahua-fennec-square.mp4`: 1080×1080 (feed posts)

The captions-and-music-only cut (no voice, 32.6 s) is kept as `…-no-voice.mp4`. It's the "B" side of test 3 in the Hook Test Tracker, which pits the voiceover against text-only.

Copy for posting (caption, pinned comment, description) is in [caption.md](caption.md).

## The format

The ad follows the viral "you built a ___" template:
- The hook is spoken in the first second.
- A chain of problem → "So…" → "But…" beats follows, each with an everyday comparison.
- It ends on a reveal and a comment question.

The voiceover is ElevenLabs ("Roger"), in `voiceover.mp3`. The picture was first timed for a 36.4 s cut, so `fennec.html` maps voiceover time onto picture time (`WARP`) so each change lands on its line. Captions follow the voice word by word, so the ad also works with the sound off. Red labels mark a problem and cyan labels mark the fix. The paper dog changes shape on screen at each "So…".

The times below are from the original 36.4 s cut; with the voiceover everything runs about 18% slower (43 s).

| Time | Beat | Labels |
|---|---|---|
| 0.0 | "What if a tiny Chihuahua got dropped in the Sahara?" (it falls in and lands) | SAND: 140°F |
| 3.5 | Paws burn → fur grows under its feet, like snow boots | ✗ PAWS BURNING → ✓ HEATPROOF PAWS |
| 8.9 | Overheating → ears grow huge, like two radiators | BODY TEMP: 106°F → ✓ BUILT-IN RADIATORS |
| 13.7 | Sticks out → coat turns sand-coloured, like camouflage | ⚠ EASY TO SPOT → ✓ SAND CAMO |
| 18.3 | No water → kidneys save every drop, for days (x-ray cutaway) | WATER: 0 → ✓ DAYS WITHOUT A DRINK |
| 23.1 | A jackal smells lunch → digs a burrow and vanishes | ⚠ JACKAL! → ✓ GONE IN SECONDS |
| 28.7 | Pops back up: "Congratulations… you built a FENNEC FOX." | FENNEC FOX stamp |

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
4. Run `python3 soundtrack.py soundtrack.wav` to write the music and effects. The voice was mixed on top with the music ducked under it (ffmpeg `sidechaincompress`), and the result was normalised to −18 LUFS with `loudnorm`.

Both cuts end on the fennec fox reveal, with no end card and no logo tag in the picture. The comment question and the booking details go in the post caption ([caption.md](caption.md)).

## Version C (tight cut)

`dillons-chihuahua-fennec-vertical-C.mp4` and `…-square-C.mp4` are a 23.6 s cut, made after version A held only 51% of YouTube viewers past the swipe, with an average watch of about 11 s.

- It opens with a plane drop: a toy cargo plane flies over the desert, a hatch opens, and the Chihuahua tumbles out. The camera follows it down until it slams into the sand at 1.45 s, on "got dropped" (boom, beat drop, sand burst, camera shake, "SAND: 140°F"). Then its paws turn red and steam, and it yelps and leaps off the hot sand.
- A survival timer counts down from 0:20 at the top and flips to "✓ SURVIVED" at the reveal.
- The plane has its own story in the background:
  - It sputters and trails smoke, then nosedives with a "MAYDAY!" tag.
  - It crashes behind the dunes, and the wreck smokes for the rest of the video. In the paper version the crash comes at 8.3 s, between "like snow boots" and "But now it's overheating". In the 3D version it comes at 13.4 s, just before the cut to the jackal; the 3D music and effects are in `soundtrack-c-3d.py`.
  - At the reveal, the pilot floats down under a parachute.
- Junk falls out of the plane after the dog, and the dog flinches at each landing:
  - a suitcase that bursts open ("BONK!")
  - a rubber chicken ("SQUEAK!")
  - a toaster that pops its toast ("DING!")
  - a bowling ball that thuds and rolls ("THUD!")
- A "?" mystery crate lands at 2 s, sits in the background, and bursts open at the reveal with giant fake fennec ears and a "FENNEC STARTER KIT" tag.
- When the plane explodes, the dog spins round to look at it, with an "UH OH…" bubble.

These extras are in the paper version only.
- It keeps the paws, ears, camouflage and jackal beats and the reveal, and drops the water beat. The paper cut is 28.7 s; the 3D cut has no camouflage beat and is 23.6 s.
- It re-uses lines of the same voiceover, re-timed. The scene is `fennec-c.html`. Its music is a punchier trap-style track in `soundtrack-c.py`: 808 bass, hi-hat rolls, a desert lead hook, and drops on each "So…" fix. The music is mixed about 7 dB under the voice and swells in the gaps.

It's logged as test 3-C in the Hook Test Tracker.

### Version C in 3D (style test)

`…-vertical-C-3d.mp4` and `…-square-C-3d.mp4` are version C with a rounded, toy-like 3D Chihuahua in place of the paper cut-out. Everything else is identical: cut, intro, timer, voice, music and labels. The dog is built from three.js spheres, cones and cylinders and morphs with the same controls. The scene is `fennec-c-3d.html`.
