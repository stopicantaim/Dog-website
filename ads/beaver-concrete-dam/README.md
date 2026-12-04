# Beaver → concrete dam (test 8: 60s+ story video)

A paper beaver gets dumped for a guy with a bigger tail, walks out with one stick, and builds a real concrete dam in five steps (diversion tunnels, cofferdams, dig to bedrock, blocks with cooling pipes, spillway). Every step is how the Hoover Dam was built.

- `beaver.html`: the Three.js scene. `renderAt(t)`, `window.TOTAL`. All beats hang off the `LINES` voiceover timings.
- `soundtrack.py`: music and effects in code, timed from the same `LINES`.
- `render.js`: frame renderer.
- `preview-no-voice.mp4`: preview with estimated timing and no voiceover.

**Status:** waiting on the ElevenLabs Roger voiceover. Then re-time `LINES` to it, render 1080×1920 and 1080×1080, and mix at −18 LUFS.
