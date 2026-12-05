# "What if a Dachshund got dropped in the Kalahari?": a meerkat build

A roughly 45 s video in the same style as the fennec and Arctic fox videos: a paper cut-out dog in a 3D world, dropped from a toy cargo plane, that turns into a meerkat one fix at a time. There's no end card and no logo.

- `preview-no-voice.mp4`: a 540×960 timing preview with music only, using estimated line timings.
- The final 1080×1920 and 1080×1080 renders come once the Roger voiceover is recorded, with `LINES` retimed to it.

Script: [script.md](script.md). Caption: [caption.md](caption.md).

## The story

| Line | Picture |
|---|---|
| "What if a little Dachshund got dropped in the Kalahari Desert?" | Cargo plane, the Dachshund drops onto red sand (SAND: 150°F) with the junk and a "?" crate |
| Legs too short to see danger | Low camera through the grass, ⚠ CAN'T SEE OVER THE GRASS; the plane crashes behind the dunes |
| → stands up, leans on its tail like a tripod | The body tilts upright and the tail plants on the sand, ✓ LOOKOUT MODE |
| The sun is blinding | ⚠ BLINDING GLARE, squinting |
| → dark patches around its eyes | Eye patches grow in, ✓ BUILT-IN SUNGLASSES |
| An eagle overhead | The eagle sweeps across with its shadow, ⚠ EAGLE! |
| → long curved claws, underground in seconds | Claws grow, it dives head-first into a burrow in a spray of sand while the eagle circles back over the empty hole |
| Only scorpions to eat | A scorpion scuttles in, ⚠ DINNER: SCORPION |
| → shrugs off the venom, bites the stinger off first | The sting bounces off (✓ VENOM-PROOF), chomp, the stinger goes flying |
| "And just like that… your Dachshund became a MEERKAT." | The MEERKAT stamp; the crate parachutes in with pink sunglasses (DESERT STARTER KIT); ✓ SURVIVED |

## Rebuild

```bash
python3 soundtrack.py music.wav
node render.js frames 1080 1920 30 0 1
```
