#!/usr/bin/env python3
"""Original soundtrack for the "day in the life" ad, made entirely in code
(no samples, nothing licensed): a bouncy ukulele-and-glockenspiel tune with
sound effects timed to each scene. Writes soundtrack.wav (48 kHz stereo).

Scene times (seconds), matching film.html:
  0.0 morning · 4.8 breakfast · 9.0 walk · 13.8 yard · 18.2 car · 22.4 night · 26.8 end · 32.0
"""
import numpy as np, wave, sys

SR = 48000
DUR = 32.0
N = int(SR*DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def place(sig, t, gain=1.0, pan=0.0):
    i = int(t*SR); j = min(N, i+len(sig))
    if i >= N or j <= i: return
    s = sig[:j-i]*gain
    L[i:j] += s*np.cos((pan+1)*np.pi/4)*1.41
    R[i:j] += s*np.sin((pan+1)*np.pi/4)*1.41

def env(n, a=.005, r=.3):
    t = np.arange(n)/SR
    e = np.minimum(1, t/max(a,1e-4)) * np.exp(-t/max(r,1e-4))
    return e

def freq(note):
    names = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2**((names[n] + 12*(o+1) - 69)/12)

def pluck(f, dur=.6, bright=.5):
    """Karplus-Strong string: a soft ukulele."""
    n = int(SR*dur); p = max(2, int(SR/f))
    buf = rng.uniform(-1,1,p)
    # soften the attack a little
    for _ in range(2): buf = .5*(buf + np.roll(buf,1))
    out = np.empty(n); idx = 0
    decay = .996 - (1-bright)*.004
    for k in range(n):
        v = buf[idx]; nxt = buf[(idx+1)%p]
        out[k] = v; buf[idx] = decay*.5*(v+nxt); idx = (idx+1)%p
    return out*env(n, .002, dur*.9)

def bell(f, dur=1.2):
    """Glockenspiel: a sine with a couple of bright partials."""
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6) + .18*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12)
    return s*env(len(t), .001, .45)

def bass(f, dur=.45):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2*f*t)
    return s*env(len(t), .01, .22)

def kick():
    t = np.arange(int(SR*.25))/SR
    f = 120*np.exp(-t*18)+45
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)

def shaker(dur=.06):
    n = int(SR*dur); s = rng.uniform(-1,1,n)
    s = s - np.concatenate([[0], s[:-1]])          # brighter
    s = np.convolve(s, np.ones(3)/3, 'same')       # ...but not harsh
    return s*env(n, .004, .02)

def noise_burst(dur, lo=.0, decay=.04):
    n = int(SR*dur); s = rng.uniform(-1,1,n)
    if lo: s = np.convolve(s, np.ones(int(lo))/lo, 'same')
    return s*env(n, .002, decay)

def sweep(f0, f1, dur, shape='sine', decay=None):
    t = np.arange(int(SR*dur))/SR
    f = f0*(f1/f0)**(t/dur)
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.sin(ph) if shape=='sine' else np.sign(np.sin(ph))*.5
    e = np.minimum(1, t/.01)*np.minimum(1, (dur-t)/.03)
    if decay: e *= np.exp(-t/decay)
    return s*e

# ── the tune ─────────────────────────────────────────────────────
BPM = 112; BEAT = 60/BPM; BAR = 4*BEAT
CHORDS = [('C',['C4','E4','G4','C5']), ('G',['G3','D4','G4','B4']), ('Am',['A3','E4','A4','C5']), ('F',['F3','C4','F4','A4'])]
ROOT = {'C':'C2','G':'G2','Am':'A2','F':'F2'}
MEL = [  # (beat offset in the bar, note, length in beats), one pattern per chord
  [(0,'E5',1),(1,'G5',.5),(1.5,'E5',.5),(2,'C5',1),(3,'D5',1)],
  [(0,'D5',1),(1,'B4',.5),(1.5,'D5',.5),(2,'G5',1.5),(3.5,'F5',.5)],
  [(0,'E5',1),(1,'C5',.5),(1.5,'E5',.5),(2,'A5',1),(3,'G5',1)],
  [(0,'F5',.5),(.5,'E5',.5),(1,'D5',1),(2,'C5',1),(3,'E5',1)],
]

def bar_at(t0, ci, vol=1.0, drums=True, melody=True, strum=True, soft=False):
    name, notes = CHORDS[ci%4]
    if strum:
        for b, a in [(0,1.0),(1,.6),(1.5,.5),(2,.85),(3,.6),(3.5,.5)]:
            for k, n in enumerate(notes):                     # strummed: notes a hair apart
                place(pluck(freq(n), .7 if not soft else 1.2, .45), t0+b*BEAT+k*.012, .10*a*vol, pan=-.25)
    place(bass(freq(ROOT[name]), .5), t0, .32*vol); place(bass(freq(ROOT[name]), .4), t0+2*BEAT, .26*vol)
    if drums:
        for b in [0,2]: place(kick(), t0+b*BEAT, .35*vol)
        for b in np.arange(0,4,.5): place(shaker(), t0+b*BEAT, .03*vol*(1.3 if b%1 else .8), pan=.4)
    if melody:
        for b, n, ln in MEL[ci%4]:
            place(bell(freq(n), 1.0), t0+b*BEAT, .16*vol, pan=.2)

# intro: the tune starts with the sunrise, gently
t = 0.0; ci = 0
while t < 22.4 - 1e-6:
    soft_intro = t < BAR
    bar_at(t, ci, vol=.75 if soft_intro else 1.0, drums=not soft_intro, melody=t >= BAR*.5)
    t += BAR; ci += 1
# night: slower, music-box lullaby, no drums
t = 22.4; NB = BAR*1.35
lull = [('C',['C4','E4','G4']),('Am',['A3','C4','E4']),('F',['F3','A3','C4']),('G',['G3','B3','D4'])]
lmel = ['E5','C5','D5','G4','A4','C5','B4','G4','C5','E5','G5','E5']
k = 0
while t < 26.6:
    name, notes = lull[k%4]
    for j, n in enumerate(notes): place(pluck(freq(n), 1.6, .3), t+j*.05, .07, pan=-.3)
    place(bass(freq(ROOT[name]), .9), t, .16)
    for j in range(3):
        place(bell(freq(lmel[(k*3+j)%len(lmel)]), 1.4), t + j*NB/3, .10, pan=.25)
    t += NB; k += 1
# end card: the tune comes back for a happy finish, landing on C
t = 26.8
for ci2 in [0,1,3]:
    bar_at(t, ci2, vol=1.0); t += BAR*.62 if ci2!=3 else 0
for j, n in enumerate(['C5','E5','G5','C6']): place(bell(freq(n), 2.2), 30.2 + j*.09, .2)
for n in ['C3','C4','E4','G4','C5']: place(pluck(freq(n), 2.0, .5), 30.2, .12)
place(bass(freq('C2'), 1.6), 30.2, .35)

# ── sound effects ─────────────────────────────────────────────────
# morning: a little "good morning" chime, then a stretch "boing"
for j, n in enumerate(['G5','C6','E6']): place(bell(freq(n), 1.2), .35 + j*.12, .16, pan=.3)
place(sweep(220, 520, .45, decay=.4), 3.0, .12)
# breakfast: kibble crunches while eating
for k in range(14):
    place(noise_burst(.05, lo=3, decay=.012), 6.4 + k*.19 + rng.uniform(0,.05), .22, pan=-.1)
place(bell(freq('A6'), .6), 5.9, .07)                          # bowl clink
# walk: dog-tag jingle on each step
for k in range(17):
    tt = 9.05 + k*.27
    tag = bell(freq('E7'), .18)*.6 + bell(freq('A6'), .18)*.4
    tag *= np.exp(-np.arange(len(tag))/SR/.05)            # a short "tink", not a ring
    place(tag, tt, .06, pan=.15)
# yard: throw whoosh, bounce, catch pop, happy hops
place(noise_burst(.45, lo=40, decay=.25)*np.linspace(.2,1,int(SR*.45)), 13.85, .35)
place(sweep(500, 180, .3, decay=.15), 15.2, .2)
place(sweep(450, 200, .22, decay=.1), 15.45, .12)
place(sweep(900, 1500, .08), 15.72, .2)                        # pop
for k in range(3): place(sweep(300, 700, .18, decay=.12), 15.95 + k*.45, .14)
# car: engine hum under the whole ride, two friendly toots
t_car = np.arange(int(SR*4.0))/SR
hum = (np.sin(2*np.pi*55*t_car) + .5*np.sin(2*np.pi*110*t_car))*(1+.3*np.sin(2*np.pi*9*t_car))
hum *= np.minimum(1, t_car/.4)*np.minimum(1, (4.0-t_car)/.5)
place(hum, 18.3, .07)
for tt in (19.6, 19.9):
    toot = sweep(440, 440, .18, 'square') + sweep(554, 554, .18, 'square')
    place(toot, tt, .07)
# night: crickets and a yawn-y slide
for k in range(22):
    tt = 22.6 + k*.19
    if (k % 4) == 3: continue
    t_ = np.arange(int(SR*.05))/SR
    place(np.sin(2*np.pi*4300*t_)*(np.sin(np.pi*t_/.05))*(.5+.5*np.sin(2*np.pi*90*t_)), tt, .035, pan=.6 if k%2 else -.6)
place(sweep(400, 180, .9, decay=.6), 23.0, .06)
# end card: whoosh in
place(noise_burst(.5, lo=60, decay=.3)*np.linspace(1,.2,int(SR*.5)), 26.75, .25)

# ── mix ───────────────────────────────────────────────────────────
mix = np.stack([L, R], 1)
mix[:int(SR*.05)] *= np.linspace(0,1,int(SR*.05))[:,None]
mix[-int(SR*1.2):] *= np.linspace(1,0,int(SR*1.2))[:,None]
peak = np.max(np.abs(mix)); mix = mix/peak*0.89                 # leave headroom
out = sys.argv[1] if len(sys.argv) > 1 else "soundtrack.wav"
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out, f"{DUR:.1f}s")
