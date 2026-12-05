# "The squirrel who built a bank vault": a blue jay hater vs. five real vault steps

An 82 s video in the beaver format: a funny animal drama, then real build steps, ending on the payoff. A paper cut-out squirrel and blue jay in a 3D autumn forest. The blue jay is the hater: his jabs pop up as YouTube-style comment cards with a notification ding. There's no end card and no logo.

- `squirrel-bank-vault-vertical.mp4`: 1080×1920 (Shorts, Reels, TikTok)
- `squirrel-bank-vault-square.mp4`: 1080×1080 (feed posts)

Script: [script.md](script.md). Caption: [caption.md](caption.md). Voice: ElevenLabs Roger (`voiceover.mp3`).

## The story

| Time | Beat | Picture |
|---|---|---|
| 0.0 | 400 acorns | The squirrel hugs his acorn pile (🌰 ACORNS: 400) |
| 3.6 | The theft | The blue jay swoops three times; the counter drops to 0 |
| 7.0 | "Skill issue." | The jay hovers, typing; the comment card drops in |
| 9.7 | He built a bank vault | Hard hat on; the finished vault flashes up (BANK VAULT), then rewinds to an empty lot |
| 17.3 | Step 1: walls | A rebar cage rises, concrete pours, the walls go see-through to show the steel; a drill test goes CLANK! TINK! |
| 26.7 | Step 2: door | Five steel layers stack into a door (3 FEET THICK, 20+ TONS); the squirrel swings it shut with one finger |
| 39.3 | Step 3: bolts | The wheel spins and 12 bolts shoot into the frame |
| 47.2 | Step 4: time lock | Three clocks on the back of the door spin to 8 hours (🔒 OPENS IN 7:59:59); right code, still locked |
| 56.7 | Step 5: relocker | The glass plate, a demo drill, SMASH!, the red relocker bolts slam (🔒 LOCKSMITH ONLY) |
| 68.1 | That night | 2:47 AM, the jay with a headlamp and a drill; BRRRRR, SMASH!, SLAM! SLAM! |
| 75.2 | Beak stuck | The jay's beak is stuck in the hole (✗ STUCK), legs kicking |
| 77.5 | The reply | The squirrel, in sunglasses, replies under the jay's comment: "skill issue 💀" |

## Rebuild

```bash
python3 soundtrack.py music.wav
node render.js frames 1080 1920 30 0 1
```
