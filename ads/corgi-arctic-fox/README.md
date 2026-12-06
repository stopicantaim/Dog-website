# "What if a Corgi got dropped in the Arctic?": Corgi → Arctic fox

A 36 s video in the short fox format: a dog gets dropped somewhere harsh, and solves one problem at a time until it has become the real animal that lives there. A paper cut-out Corgi in a 3D snowy Arctic. It ends on the reveal (ARCTIC FOX); there's no end card and no logo.

- `corgi-arctic-fox-vertical.mp4`: 1080×1920 (Shorts, Reels, TikTok)
- `corgi-arctic-fox-square.mp4`: 1080×1080 (feed posts)

Script: [script.md](script.md). Caption: [caption.md](caption.md). Voice: ElevenLabs Liam (`voiceover.mp3`). Music and sound effects are made in code (`soundtrack.py`), mixed at −18 LUFS.

## The story

| Time | Beat | Picture |
|---|---|---|
| 0.0 | The drop | A cargo plane drops the Corgi; it slams into the snow (🌡 ICE: −50°) |
| 3.1 | Fifty below | Heat wisps rise off it, the BODY HEAT meter drains (⚠ BODY HEAT ESCAPING) |
| 7.1 | Fur | Its coat puffs up and pales (✓ WARMEST FUR IN THE ARCTIC), fur sprouts on its paw pads |
| 12.0 | Sleep | It curls up, zzz; wind streaks hit its red nose (⚠ NOSE: FREEZING) |
| 15.1 | The tail | The stub tail grows big and bushy and wraps over its face (✓ BUILT-IN BLANKET) |
| 19.7 | Hungry | ⚠ FOOD: 0, grrrumble… |
| 21.6 | The polar bear | It tiptoes after a polar bear, which tosses two fish over its shoulder; NOM! |
| 25.0 | Tomorrow | 📅 TOMORROW: ??? It eyes the spare fish |
| 27.2 | The freezer | It digs a hole, drops the fish in, plop, covers it (🧊 FROZEN GROUND = FREEZER) |
| 31.2 | The reveal | Now white all over: ARCTIC FOX. A crate drops in with its "Arctic starter kit": a pink beanie |

## Rebuild

```bash
python3 soundtrack.py music.wav
node render.js frames 1080 1920 30 0 1
```

`render.js` takes `outdir width height fps part parts`, loads `corgi.html` in headless Chromium and writes one JPEG per frame. Mix the music under `voiceover.mp3` with sidechain ducking, normalise to −18 LUFS, then encode with ffmpeg.
