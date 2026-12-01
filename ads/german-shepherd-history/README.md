# From Sheep Herder to Hero: German Shepherd history ad

A 42.4 s storybook-style ad about the German Shepherd's history, in two formats:

- `dillons-german-shepherd-history-vertical.mp4`: 1080×1920 (Reels, TikTok, Shorts, Stories)
- `dillons-german-shepherd-history-square.mp4`: 1080×1080 (feed posts)

Copy for posting is in [caption.md](caption.md).

## Shots

| Time | Scene | Caption |
|---|---|---|
| 0.0 | A German farm, sheep grazing | GERMANY · 1800s: every farm needed a good sheepdog |
| 3.0 | The 1899 dog show; the captain points | 1899: a cavalry captain spots the perfect dog |
| 7.0 | Close-up with a prize rosette | Hektor Linksrhein → Horand von Grafrath, the very first German Shepherd |
| 10.8 | Herding the flock | bred for brains, loyalty & hard work |
| 13.6 | Walking the beat with a police officer | 1900s: police dogs! |
| 18.0 | Running a message across the front in a Red Cross coat | 1914–1918: messages & finding the wounded |
| 22.6 | Old map, France → America | 1918: an American soldier rescued a puppy in France… |
| 25.4 | A 1920s film set, snowy backdrop, hand-cranked camera | 1920s: …Rin Tin Tin, a Hollywood star |
| 30.2 | A New York street with a guide-dog harness | 1928: Buddy, America's first guide dog |
| 34.8 | Today, in full colour, on the rug | today: police, rescue & service dogs… and still the best friend |
| 38.4 | End card | 125+ years of loyal hard work… They've earned a great sitter. |

The picture is sepia at the start and slowly gets its colour back, reaching full colour "today".

The dog is a 2D paper cut-out puppet (layered paper, white cut edges, paper grain and brass split-pin
joints) standing in the 3D sets. It turns its paper face to the camera, flips to face the way it is
going, and casts real shadows. It is drawn in code in `history.html` (`buildPaperShepherd`).

## Real pictures from history

All public domain, from Wikimedia Commons, shown as taped-in cards for the last 1.5 s of a scene:

| File | What | Source |
|---|---|---|
| gsd/stephanitz.jpg | Max von Stephanitz | [Commons](https://commons.wikimedia.org/wiki/File:Max_von_Stephanitz.png) |
| gsd/horand-1899.jpg | Horand von Grafrath, 1899 | [Commons](https://commons.wikimedia.org/wiki/File:Horand_von_Grafrath_SZ1_aka_Hektor_Linksrheim.jpg) |
| gsd/police-dog-poster-1914.jpg | Police dog demonstration poster, Baden, 1914 | [Commons](https://commons.wikimedia.org/wiki/File:Polizeihunde-Vorf%C3%BChrung_in_Baden_1914.jpg) |
| gsd/red-cross-dogs-1914.jpg | German Red Cross dogs, Bain News Service, 1914 (Library of Congress) | [Commons](https://commons.wikimedia.org/wiki/File:German_Red_Cross_dogs_LCCN2014698333.jpg) |
| gsd/rin-tin-tin-1923.jpg | Where the North Begins, Warner Bros., 1923 | [Commons](https://commons.wikimedia.org/wiki/File:Where_the_North_Begins_(1923)_-_3.jpg) |
| gsd/rin-tin-tin-1929.jpg | Rin Tin Tin in Frozen River, 1929 | [Commons](https://commons.wikimedia.org/wiki/File:Rin_Tin_Tin_1929.JPG) |
| gsd/buddy-1928.jpg | Morris Frank and Buddy, New York, 1928 | [Commons](https://commons.wikimedia.org/wiki/File:Mfrankbuddy2.jpg) |

The map uses Natural Earth country outlines (public domain), made with `map/mkmap.py`.
Music and sound are synthesized by `soundtrack.py` (nothing sampled or licensed).

## Rebuilding

Serve the repo on port 8765 (for `js/three.min.js` and the logo art) and this folder on 8766, then
`node render.js frames 1080 1920` renders the frames for ffmpeg. `python3 soundtrack.py soundtrack.wav`
writes the audio; it was mixed to −18 LUFS with ffmpeg's `loudnorm`.
