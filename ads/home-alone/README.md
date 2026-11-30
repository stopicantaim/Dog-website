# "Home alone vs. with Dillon" 3D ad

18-second ad built to stop the scroll: a relatable hook, a funny sad half, a twist,
then fast cuts of everything the pup gets with Dillon.

- `dillons-home-alone-vertical.mp4`: 1080×1920, for Reels, Stories, TikTok, YouTube Shorts
- `dillons-home-alone-square.mp4`: 1080×1080, for Facebook/Instagram feed posts
- `soundtrack.m4a`: the audio on its own

Shots: "POV: you leave for work 👋" (door shuts) · "staring at the door…" · "…for 8 hours"
(clock spins) · "every. single. day. 😢" (rain cloud) · "Unless… 👀" (doorbell, door opens,
colour floods back) · ZOOMIES ✔ · FETCH ✔ · WALKS ✔ · BELLY RUBS ✔ (a sitter in a green Dillon's shirt and cap rubs the pup's belly) · "and you get photos
all day 📸" (phone notification with a real photo) · end card: "Don't leave them home alone."

The soundtrack (sad piano, door slam, ticking clock, rain, "womp womp", record scratch,
doorbell, then a 128 bpm beat drop with whooshes, a ball catch, a squeaky toy and a phone
ding) is made entirely in code by `soundtrack.py`: original and free to use in paid ads.
Mixed to -18 LUFS.

Re-render like `../day-in-the-life/`: serve the site on 8765 and this folder on 8766,
`node arender.js frames 1080 1920 30`, then add the sound with ffmpeg.
