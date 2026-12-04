# "What if a Corgi got dropped in the ocean?": a sea otter build, and a length test (test 7)

Same style as the fennec fox, Arctic fox and Moon rover videos: a paper cut-out dog in a 3D world, dropped from a toy cargo plane, no end card, no logo tag. Title, description and hashtags are in [caption.md](caption.md).

## The test: full vs short

Only the length changes. The opener, voice, music, captions and ending are identical.

| Version | Files | Length | Beats |
|---|---|---|---|
| A (full) | `corgi-sea-otter-vertical.mp4`, `corgi-sea-otter-square.mp4` | 38.0 s | flippers, fur, rock + shells, seaweed |
| B (short) | `corgi-sea-otter-vertical-B.mp4`, `corgi-sea-otter-square-B.mp4` | 22.5 s | flippers, fur, then straight to "And just like that…" |

The short cut jumps from the end of "like a wetsuit." (17.8 s) to just before "And just like that…" (33.3 s). In B the otter rolls onto its back at the reveal instead of earlier, and the survival timer runs over the shorter length.

## The story (version A, voiceover time)

| Time | Line | Picture |
|---|---|---|
| 0.0 | "What if a Corgi got dropped in the ocean?" | Cargo plane, hatch, SPLASH at 1.45 s, the Corgi bobs up spluttering (NO LAND IN SIGHT); a suitcase, beach ball, toaster (sinks), rubber duck and a "?" crate splash down after it |
| 2.9 | Short legs can barely paddle → back feet grow webbed, like flippers | Frantic paddling, sinking to its nose, a shark fin circles closer ✗ → flipper feet, a dolphin leap, the shark says "nope!" ✓ |
| 7.85–9.85 | | The plane sputters (MAYDAY!) and crashes into the sea far away; the Corgi's "UH OH…" double-take |
| 10.4 | Freezing water → the thickest fur of any animal, like a wetsuit | Blue, shivering, WATER: 40°F ✗ → thick dark-brown fluffy coat, "1 MILLION HAIRS PER SQ INCH" ✓ |
| 18.1 | Dinner locked in shells → a rock, like a nutcracker | Floats on its back with a clam ✗ → SMASH! SMASH! CRACK! nom nom ✓ |
| 25.9 | Drifts away while asleep → wraps itself in seaweed, like a seatbelt | Zzz, drifting off ✗ → kelp wrapped round it ✓ |
| 33.5 | "And just like that… your Corgi became a SEA OTTER." | ✓ SURVIVED; it becomes a sea otter (small round ears, whiskers, long tail); the crate bursts open with a tiny snorkel mask (OCEAN STARTER KIT); the pilot parachutes down; SEA OTTER stamp |

All real sea otter traits:
- webbed hind feet
- the densest fur of any animal, up to about a million hairs per square inch, instead of blubber
- using rocks as tools to crack shellfish
- wrapping in kelp so they don't drift while sleeping

## Files

- The scene is `otter.html`. Add `?cut=1` for the short version. Render with `render.js` (`node render.js <dir> <w> <h> 30 <part> <parts> a=0|cut=1`).
- The voiceover is ElevenLabs ("Roger"), in `voiceover.mp3`.
- Music and effects are synthesized by `soundtrack.py`, with nothing sampled or licensed; `python3 soundtrack.py short` builds the short cut.
- Both mixes are −18 LUFS, with the music ducked under the voice.
