# "The 1925 Serum Run": Balto and Togo

A 65.8 s history video with a voiceover, in two formats:

- `serum-run-1925-vertical.mp4`: 1080×1920 (Shorts, Reels, TikTok)
- `serum-run-1925-square.mp4`: 1080×1080 (feed posts)

Title, description and pinned comment are in [caption.md](caption.md). There's no end card and no logo tag: it ends on the Togo twist.

Take 2 is built for danger:
- It opens on a sick child in bed, by candlelight, with a ticking clock and a worried mother.
- A heartbeat-red pulse at the screen edges and a day/mile countdown keep the pressure on.
- There's camera shake in the storm, and black water opens behind Togo's sled on the sea ice.
- In the whiteout the sled flips and the medicine is lost, until Kaasen digs it out with his bare hands.
- Before the twist, it cuts back to the child, sitting up and well.

The music is dark and tense: a heartbeat, a ticking clock, low strings, a pulsing ostinato, war-drum toms and a stinger on every "But…". It turns warm only when the medicine is found.

## The story, as told (voiceover time)

| Time | Line | Picture |
|---|---|---|
| 0.0 | "In 1925, children in Nome, Alaska were dying… and the only cure was a thousand miles away." | Sickroom: child in bed, candle, clock, stamp "NOME, ALASKA · JANUARY 1925" |
| 8.4 | Diphtheria closes off your throat; the town's medicine has run out | ⚠ DIPHTHERIA: IT CLOSES THE THROAT · MEDICINE: 0 |
| 15.6 | Planes can't fly at fifty below → the cure goes by train | Map of Alaska: biplane grounded, train Anchorage → Nenana |
| 20.7 | The tracks end 674 miles short → 20 mushers and 150 sled dogs | Relay route Nenana → Nome draws in |
| 27.3 | Raced across Alaska, day and night, in the dark | Night forest run, DAY / MILES LEFT countdown |
| 32.1 | A deadly blizzard → Togo's shortcut across the frozen sea, on ice that could break | Storm on Norton Sound, cracks, black water opening behind the sled; TOGO label |
| 41.8 | In a whiteout the last sled flips; the medicine vanishes into the snow | Sled flips, the bundle is lost; ✗ MEDICINE LOST |
| 48.3 | The musher digs with his bare hands… until he finds it | Kaasen digging; ✓ FOUND IT |
| 52.4 | Balto leads them into Nome. 5½ days, 674 miles. The children were saved. | Arrival, crowd and children cheering; the child sitting up, well |
| 61.4 | Balto got a statue… but Togo ran the hardest miles of all | Bronze statue, then Togo, with a comparison card |

The facts:
- Nome's diphtheria outbreak was in January 1925, and children died in it.
- Antitoxin came by train from Anchorage to Nenana, then by dog-sled relay over about 674 miles in 5½ days.
- About 20 mushers and roughly 150 dogs took part, in temperatures around −50°F.
- Togo, with Leonhard Seppala, crossed Norton Sound; the sea ice there broke up soon after. Their total run, out from Nome and back, was about 260 miles.
- Balto, with Gunnar Kaasen, ran the last 53 miles into Nome on February 2, 1925. In the storm Kaasen's sled overturned and the serum fell into the snow; he found it by digging with his bare hands.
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
