#!/usr/bin/env python3
"""Beaver dam ad: a sad-comedy open, then a trap construction montage with a drop on every step, all timed to the
voiceover lines in beaver_body.html (so re-timing the video re-times the music). Made entirely in code, nothing sampled."""
import numpy as np, wave, sys, re, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "..", "corgi-sea-otter", "soundtrack.py")).read()
helpers = src[:src.index("# ── arrangement on the voiceover timing ──\nplace(waves")]
exec(helpers.replace("DUR = 38.0 - ((CB-CA) if SHORT else 0)", "DUR = 1.0"), globals())

body = open(os.path.join(HERE, "beaver.html")).read()
blk = body[body.index("const LINES = ["):body.index("];", body.index("const LINES = ["))]
LINES = [(float(a), float(b)) for a, b in re.findall(r"\[([\d.]+),([\d.]+),\"", blk)]
K = lambda i: LINES[i][0]; E = lambda i: LINES[i][1]
DUR = E(len(LINES)-1) + 1.6
N = int(SR*DUR); L = np.zeros(N); R = np.zeros(N)
SHORT = False
DAM_DONE = E(23); BOOM = K(10) + .6

def scrape():
    n = int(SR*.18); s = rng.uniform(-1,1,n); s = np.convolve(s, np.ones(3)/3, 'same')
    t = np.arange(n)/SR; return s*np.sin(np.pi*t/.18)*(1 + .5*np.sin(2*np.pi*40*t))
def creak(d=.9):
    t = np.arange(int(SR*d))/SR; f = 140 + 40*np.sin(2*np.pi*1.3*t)
    s = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(1 + .8*np.sin(2*np.pi*23*t))
    return np.convolve(s, np.ones(30)/30, 'same')*np.sin(np.pi*t/d)
def tick(): return bell(D('E7'), .08)*.6
def sadtrombone(t0):
    for k, (n, d) in enumerate([('D#4',.32),('D4',.32),('C#4',.32),('C4',1.0)]):
        f = D(n); tt = np.arange(int(SR*d))/SR; vib = 1 + (.02*np.sin(2*np.pi*6*tt) if k == 3 else 0)
        s = np.tanh(2*np.sin(2*np.pi*np.cumsum(f*vib*np.ones_like(tt))/SR)); s = np.convolve(s, np.ones(10)/10, 'same')
        place(s*np.minimum(1,tt/.02)*np.minimum(1,(d-tt)/.08), t0 + k*.34, .12)
def sadkeys(t0, t1):
    t = t0; k = 0; prog = [['A3','C4','E4'],['F3','A3','C4'],['G3','B3','D4'],['E3','G#3','B3']]
    while t < t1 - .1:
        for n in prog[k % 4]: place(piano(D(n), 1.8), t, .07)
        t += B*2; k += 1

# act 1: home early (sweet), the record scratch, the sad bit
for k, n in enumerate(['C5','E5','G5','C6','G5','E5']): place(bell(D(n), .9), .1 + k*B*.5, .07, pan=-.2 + k*.08)
place(sweep(1800, 200, .35)*.8, K(1)+.22, .22)                       # record scratch
place(impact(), K(1)+.25, .25); place(buzz(), K(1)+.3, .06)
sadkeys(K(1)+.8, K(5)); bars(K(3), K(5), 1, 'A1')
place(waves(K(6)-K(4)+.5)*.6, K(4), .08)                             # the rain cloud
place(noise_burst(.08, lo=2, decay=.02), K(6)+.25, .45); place(bonk(900), K(6)+.27, .15)   # SNAP
bars(K(5), K(8), 1, 'D1'); place(riser(K(8)-K(7)), K(7), .16)
place(bonk(420), K(8)+.25, .3); place(impact(), K(8), .5); place(b808(D('D1'), 1.2, glide=.8), K(8), .45)   # CLONK / concrete.
# the construction montage: full beat from "concrete." to the end of step 5
bars(K(8), DAM_DONE, 3); hook(K(8), K(19), .1); stabs(K(9), K(19))
place(buzz(), K(9)+.2, .07)
place(sweep(200, 600, .3, 'square')*.3, K(10)+.3, .08)                 # plunger
place(impact(), BOOM, .5); place(noise_burst(.4, lo=1, decay=.15), BOOM, .35); place(impact(), BOOM+.08, .3)
place(whoosh(1.2), K(11), .2); place(waves(2.5), K(11)+.2, .12); ding(K(11)+.6)
for k in range(2): place(dun(50, .5), K(12)+1.45 + k*.8, .35); place(splash(.5), K(12)+1.45 + k*.8, .12)
place(sweep(500, 120, 1.4)*np.linspace(1,0,int(SR*1.4)), K(13), .08); shimmer(K(13)+1.3)
for j in range(9): place(scrape(), K(14)+1.3 + j*.45, .14, pan=.2)
for d in (0, .45): place(bell(D('E7'), .5), K(16)+.3+d, .12); place(bonk(1400), K(16)+.3+d, .1)
ding(K(15)+1.4)
blocks = [K(17)+1.2 + (E(18)-.4-K(17)-1.2)*k/12 for k in range(13)]
for tb in blocks: place(dun(62, .3), tb, .18)
place(sizzle(E(20)-K(19)), K(19), .12)                               # heating up
bars(K(20), K(22), 1, 'D#1')
place(sweep(900, 300, .6)*.5, K(20)+.1, .08)
for j in range(14): place(tick(), K(21)+.3 + j*(E(21)-K(21)-.4)/14, .1, pan=.3)
place(impact(), K(22)+.1, .5); place(noise_burst(.25, lo=2, decay=.07), K(22)+.1, .4)
place(riser(.45), K(23)-.45, .14); place(impact(), K(23), .35); hook(K(23), DAM_DONE, .1); stabs(K(23), DAM_DONE)
shimmer(K(23)+.5); place(whoosh(.8), K(23)+.4, .15)
for tb in [K(23)+.5 + (E(23)-.6-K(23)-.5)*k/10 for k in range(11)]: place(dun(66, .25), tb, .12)
# step 5: storm, the spillway, feet up
place(waves(E(26)-K(24)+1.0), K(24), .16, pan=-.2); place(waves(E(26)-K(24)+1.0)[::-1], K(24), .12, pan=.3)
bars(DAM_DONE, K(27)-.4, 2, 'C1'); place(impact(), K(24)+.05, .3)
place(splash(1.6), K(25)+.4, .2); place(waves(E(26)-K(25)+.5), K(25)+.4, .15)
ding(K(26)+.1)
# the reveal: build, then the hook comes back big
place(riser(.9), K(27)-.9, .18)
place(impact(), K(27), .55); bars(K(27), K(28)-.2, 3); hook(K(27), K(28)-.2, .13); stabs(K(27), K(28)-.2, .08); shimmer(K(27)+.6)
# and the ex: the beat drops out
place(sweep(800, 80, .5)*.6, K(28)-.15, .1)
place(creak(1.1), K(29)+.55, .12); place(bonk(300), K(29)+1.35, .15)
sadtrombone(K(29)+.25)

mix = np.stack([L, R], 1)
mix[:int(SR*.01)] *= np.linspace(0,1,int(SR*.01))[:,None]
mix[-int(SR*.6):] *= np.linspace(1,0,int(SR*.6))[:,None]
mix = np.tanh(mix/np.max(np.abs(mix))*1.4)/np.tanh(1.4)*0.89
out = [a for a in sys.argv[1:] if a.endswith('.wav')]; out = out[0] if out else "beaver.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out, DUR)
