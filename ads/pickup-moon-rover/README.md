# "What if a pickup truck got dropped on the Moon?": a Moon rover build

A 39.7 s video in the same style as the fennec fox and Arctic fox videos, but with a paper cut-out pickup truck in a 3D Moon scene, dropped from a toy cargo rocket. Two formats:

- `pickup-moon-rover-vertical.mp4`: 1080×1920 (Shorts, Reels, TikTok)
- `pickup-moon-rover-square.mp4`: 1080×1080 (feed posts)

## Version B: result-first cold open (41.4 s)

An A/B test of the opener. Version A (above) opens on the question and the rocket drop. Version B opens on the finished Moon rover with "THIS WAS A PICKUP TRUCK… 40 SECONDS AGO", then rewinds through the whole story in 0.65 s and plays version A unchanged. The voice starts at 1.7 s. This follows the fennec fox test, where the result-first cut (version C) beat the question opener (46% vs 31% watched).

- `pickup-moon-rover-vertical-B.mp4` and `pickup-moon-rover-square-B.mp4`
- Scene: `rover-B.html` (wraps `rover.html`'s frame function); render with `render-B.js`. The cold-open sting is `cold-open-sting-B.py`; the rest of the audio is the version A mix.
- Use the same title and description; post A and B a few days apart at the same time of day and log both in the Hook Test Tracker.

Title, description and hashtags are in [caption.md](caption.md). As with the other videos, there's no end card and no logo tag.

## The story (voiceover time)

| Time | Line | Picture |
|---|---|---|
| 0.0 | "What if a pickup truck got dropped on the Moon?" | Cargo rocket, hatch, the truck slams into the dust at 1.45 s and bounces way too high (low gravity); a cooler, fuzzy dice, a spare tire, a garden gnome and a "?" crate float down after it and boing around (MOON NIGHT: −250°F) |
| 3.2 | Tires crack in the cold → springy wire mesh, like woven baskets | Frosted blue truck, cracks spread over the tires ✗ → wire-mesh wheels ✓ |
| 6.9–9.0 | | The rocket sputters (MAYDAY!) and crashes behind the hills; the truck's "UH OH…" double-take |
| 10.9 | No air, gas engine can't run → batteries, solar panels that fold out like wings | Exhaust coughs and dies ✗ → a battery pack charges ✓, solar wings unfold ✓ |
| 19.4 | Moon dust so soft the wheels sink → metal treads, like snowshoes | Wheels spin, dust sprays, it sinks ✗ → chevron treads, climbs out and drives ✓ |
| 27.4 | Earth is 240,000 miles away → a dish antenna pops up to call home | A dotted line to Earth, NO SIGNAL ✗ → dish, signal rings, "hello, Earth?" ✓ |
| 35.0 | "And just like that… your pickup truck became a MOON ROVER." | ✓ SURVIVED; the truck flattens into a silver rover with seats and gold fenders; the crate bursts open with a tiny dog-sized space helmet (MOON STARTER KIT); MOON ROVER stamp |

Based on the real Apollo Lunar Roving Vehicle (first driven on the Moon on Apollo 15, 1971): woven steel-wire mesh wheels with metal chevron treads, battery power, and a dish antenna to talk to Earth. Solar panels come from robot rovers like the ones on Mars.

## Files

- The scene is `rover.html`, rendered with `render.js`.
- The voiceover is ElevenLabs ("Roger"), in `voiceover.mp3`.
- Music and effects are synthesized by `soundtrack.py`, with nothing sampled or licensed: the trap groove, the rocket, the crash, low-gravity boings, engine coughs, wheel spin, radio static and signal pings.
- The mix is −18 LUFS, with the music ducked under the voice.
