# "The 1925 Serum Run": Balto and Togo

A 61.6 s history video with a voiceover, in two formats:

- `serum-run-1925-vertical.mp4`: 1080×1920 (Shorts, Reels, TikTok)
- `serum-run-1925-square.mp4`: 1080×1080 (feed posts)

Title, description and pinned comment are in [caption.md](caption.md). As with the fennec fox video, there's no end card and no logo tag: it ends on the Togo twist.

## The story, as told (voiceover time)

The format follows a problem → "So…" → "But…" chain. Captions follow the voice word by word, with red labels for each problem and cyan labels for each fix.

| Time | Line | Picture |
|---|---|---|
| 0.0 | "In 1925, a town in Alaska was running out of time… and only dogs could save it." | Nome at night, northern lights, stamp "NOME, ALASKA · JANUARY 1925" |
| 7.3 | Children catching diphtheria; the town's medicine runs out | ⚠ DIPHTHERIA OUTBREAK, MEDICINE: 0 |
| 12.5 | Doctors find more, a thousand miles away | Map of Alaska, Nome ↔ Anchorage arc |
| 16.3 | Planes can't fly in the deep freeze → the medicine goes by train | Paper biplane grounded (−50°F), paper train Anchorage → Nenana |
| 21.1 | The tracks end 674 miles short → 20 mushers and about 150 dogs form a relay | Relay route Nenana → Nome draws in stop by stop |
| 29.5 | Fifty below, dark most of the day → wrapped in fur, run day and night | Sled team in a night forest, bundle wrapped in fur |
| 37.0 | A blizzard coming → Togo crosses the frozen sea ice, saving a day | Norton Sound sea ice, cracks, storm; TOGO label |
| 45.0 | In a whiteout, Balto leads the final run into Nome | Whiteout; BALTO label |
| 50.4 | Five and a half days later, the medicine arrives. Nome is saved. | Arrival in Nome, townspeople cheering |
| 55.2 | Balto got a statue in Central Park… but Togo ran the longest, most dangerous stretch | Bronze paper statue, then Togo, with a comparison card (Balto: final 53 miles · Togo: about 260 miles) |

The facts:
- Nome's diphtheria outbreak was in January 1925.
- Antitoxin came by train from Anchorage to Nenana, then by dog-sled relay over about 674 miles in 5½ days.
- About 20 mushers and roughly 150 dogs took part, in temperatures around −50°F.
- Togo, with Leonhard Seppala, crossed Norton Sound. Their total run, out from Nome and back, was about 260 miles.
- Balto, with Gunnar Kaasen, ran the last 53 miles into Nome on February 2, 1925.
- Balto's statue in Central Park was unveiled in December 1925.

## How it's made

Everything is paper cut-outs standing in 3D sets: the huskies, the sled and musher, the houses, the townspeople, the plane, the train and the statue. The sets are a snowy spruce forest under a redrawn aurora sky, the sea ice and Central Park. The scene is `serum.html`.

The map of Alaska uses Natural Earth country outlines (public domain, via the `world-atlas` 50m file), converted by `mkalaska.py`.

The voiceover is ElevenLabs ("Roger"), in `voiceover.mp3`. The picture was laid out on its own clock, and `WARP` in `serum.html` maps voiceover time onto it so each scene lands on its line. The music and effects are synthesized by `soundtrack.py`, with nothing sampled or licensed:
- a night drone and music box
- a clock pulse, plane sputter, train chug and whistle
- a sleigh-bell sled groove
- blizzard wind and cracking ice
- a cheer and a warm piano ending

The voice is mixed on top with the music ducked under it, normalised to −18 LUFS.

## Rebuilding

Serve the repo on port 8765 (for `js/three.min.js`) and this folder on 8766, then `node render.js frames 1080 1920` renders the frames for ffmpeg.
