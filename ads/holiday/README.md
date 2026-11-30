# "Home for the holidays" 3D ad

16-second holiday ad with the black & tan wiener dog (in a red scarf).

- `dillons-holiday-vertical.mp4`: 1080×1920, for Reels, Stories, TikTok, YouTube Shorts
- `dillons-holiday-square.mp4`: 1080×1080, for Facebook/Instagram feed posts
- `soundtrack.m4a`: the music on its own

Scenes: snowy night at the dog house with string lights and a wreath ("Traveling this
Christmas?") · by the fire with the tree and stockings ("We'll keep them cozy at home") ·
end card: "Book early, holidays fill up first!", services, free meet & greet, phone, website.

The soundtrack (sleigh bells, glockenspiel and plucked strings in G, with wind and a
crackling fire) is made entirely in code by `soundtrack.py`, so it's original and free
to use in paid ads. Mixed to -18 LUFS.

Re-render the same way as `../day-in-the-life/`: serve the site on port 8765 and this
folder on 8766, `node hrender.js frames 1080 1920 30`, then add the sound with ffmpeg.
