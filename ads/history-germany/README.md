# "From badger hunter to belly rubs" 3D history ad

38-second storybook ad telling the real history of the dachshund (Dillon's mascot), in an
old sepia storybook look that warms up as the centuries pass.

- `dillons-badger-dog-history-vertical.mp4`: 1080×1920, for Reels, Stories, TikTok, YouTube Shorts
- `dillons-badger-dog-history-square.mp4`: 1080×1080, for Facebook/Instagram feed posts
- `soundtrack.m4a`: the audio on its own

Shots: "GERMANY · 1600s" / "a tiny dog with a BIG job" (pine forest, half-timbered cottage) ·
"Dachs = badger, Hund = dog → Dachshund = 'badger dog'" · "long & low… built to fit down
burrows" (digs, dirt flying, then dives head-first into a hole) · "that LOUD bark? so hunters
could find them 🔊" (wriggles back out; a badger pops up out of the hole) · "bigger ones
hunted in packs… even wild boar! 🐗" · "a smaller size was bred to chase rabbits 🐇" ·
"three coats": smooth, long-haired, wire-haired · "1800s" / "a royal favorite 👑 Queen Victoria
adored them" (crown, velvet cushion) · "1880s" / "then they set sail for America 🇺🇸" (an old map: a dotted route draws itself from
Germany across the Atlantic, with the pup riding a little sailboat) · "all the way across the
Atlantic 🌊" (the pup at the bow of a sailing ship) ·
"from badger hunter… to best friend ❤️" (asleep by the fire, cuckoo clock) · end card: "400
years of being a very good dog… They've earned a great sitter."

The facts: the breed was developed in Germany to hunt badgers (Dachs = badger, Hund = dog),
with roots usually dated to the 1600s; the long, low body let them follow badgers underground
and the big bark let hunters find them. Packs of standard dachshunds were used on wild boar,
and the smaller size was bred for rabbits. There are three coats (smooth, long-haired,
wire-haired). Queen Victoria kept dachshunds, which made them popular in the 1800s, and they
reached America in the 1870s–80s (the American Kennel Club recognised the breed in 1885).

The soundtrack (hunting horn, oom-pah polka, birds, digging, cartoon woofs, a grunting boar,
rabbit boings, a royal fanfare and minuet, a sea waltz over the map, waves, gulls and a ship's bell, a music box, fire
crackle and a cuckoo clock, then a polka reprise) is made
entirely in code by `soundtrack.py`: original and free to use in paid ads. Mixed to -18 LUFS.

Re-render like `../home-alone/`: serve the site on 8765 and this folder on 8766,
`node render.js frames 1080 1920 30`, then add the sound with ffmpeg.

From the 1800s on, scenes fade through old-paper colour like turning a storybook page,
instead of hard cuts.

The map uses real coastlines from Natural Earth (public domain), turned into SVG by
`map/mkmap.py` (`npm pack world-atlas@2.0.2`, then `python3 map/mkmap.py package/countries-50m.json mapdata.js`).
The route runs from Hamburg, where many emigrant ships left from, to New York.

## Real pictures from history

Six scenes end with a real historical picture, taped in like a photo card ("THE REAL THING")
while the 3D scene dims behind it. All are public domain (or CC0) on Wikimedia Commons and
free to use in ads; the files are in `hp/`.

| Scene | Picture | Source |
|---|---|---|
| bark | "Dachs und Dachshund" (badger & dachshund), chromolithograph, Carl Friedrich Deiker, c. 1875 | [Commons](https://commons.wikimedia.org/wiki/File:Deiker_Jagdbare_Tiere_1093210.jpg) |
| boar | A pack of dachshunds, engraving by F. Specht, 1800s | [Commons](https://commons.wikimedia.org/wiki/File:Specht_Dachshunde_1772.png) (Commons doubts its "1772" label; Specht lived 1839–1909) |
| coats | Smooth & long-haired, and wire-haired dachshund plates from Jean Bungartz, *Illustrirtes Muster-Hunde-Buch*, Hamburg, c. 1890 | [p. 94](https://commons.wikimedia.org/wiki/File:Illustrirtes_Muster_Hunde-Buch,_page_94.jpg), [p. 95](https://commons.wikimedia.org/wiki/File:Illustrirtes_Muster_Hunde-Buch,_page_95.jpg) |
| royal | "Däckel", Sir Edwin Landseer, 1849, Royal Collection (RCIN 403059) | [Commons](https://commons.wikimedia.org/wiki/File:Sir_Edwin_Landseer_(1803-73)_-_D%C3%A4ckel_-_RCIN_403059_-_Royal_Collection.jpg) |
| ship | Dachshund card, "Dogs of the World" series for Old Judge Cigarettes, Goodwin & Co., 1890 (The Met, CC0) | [Commons](https://commons.wikimedia.org/wiki/File:Dachshund,_from_the_Dogs_of_the_World_series_for_Old_Judge_Cigarettes_MET_DP821791.jpg) |
| hearth | Photo of two dachshunds, c. 1900–1910, Rijksmuseum RP-F-F01010-AU (CC0) | [Commons](https://commons.wikimedia.org/wiki/File:Twee_takshonden_zittend_voor_een_wit_laken,_RP-F-F01010-AU.jpg) |
