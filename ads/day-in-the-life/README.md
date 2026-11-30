# "A day in the life" 3D ad

32-second animated ad starring the black & tan wiener dog from the website.

- `dillons-day-in-the-life-vertical.mp4`: 1080×1920, for Reels, Stories, TikTok, YouTube Shorts
- `dillons-day-in-the-life-square.mp4`: 1080×1080, for Facebook/Instagram feed posts
- `thumbnail-vertical.jpg`: a cover frame

Scenes: 7:00 AM rise and shine · 8:00 AM breakfast drop-in · 11:00 AM walk time ·
2:00 PM zoomies in the yard · 5:00 PM ride to the groomer · 9:00 PM cozy night in ·
end card with the badge, services, phone number and website.

Both videos have an original soundtrack (a bouncy ukulele-and-glockenspiel tune with
sound effects timed to each scene), made entirely in code by `soundtrack.py`, so there's
nothing licensed and it's free to use in paid ads. `soundtrack.m4a` is the audio on its own.
Mixed to -18 LUFS (a little under the -14 social platforms aim for, so it plays softly).

To put the sound back on a re-rendered video:

    python3 soundtrack.py soundtrack.wav
    ffmpeg -i video.mp4 -i soundtrack.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-18:TP=-2 -c:a aac -b:a 192k -shortest out.mp4

## Re-rendering
`film.html` draws the video with Three.js using the site's own dog
(`js/services3d.js`); `render.js` captures it frame by frame with Playwright.
Serve the site on port 8765 and this folder on port 8766, then:

    node render.js frames 1080 1920 30
    ffmpeg -framerate 30 -i frames/f%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
