#!/usr/bin/env python3
"""Original soundtrack for the "home alone vs. with Dillon" ad, made entirely in code
(no samples, nothing licensed). Sad piano, door slam, clock ticks, rain and a
"womp womp" for the gloomy part; record scratch, doorbell and an upbeat 128 bpm beat
drop for the happy part, with whooshes on every cut, a ball catch, a squeaky toy and a
phone ding. Writes a 17.95 s 48 kHz stereo WAV.
"""
import numpy as np, wave, sys

SR = 48000
DUR = 17.95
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


# timeline (s): hook 0 · stare 1.3 · clock 2.8 · cloud 4.3 · unless 5.9 (door opens 6.35)
#               zoom 7.1 · fetch 8.35 · walk 9.65 · belly 10.85 · photo 12.15 · end 13.95
def piano(f, dur=1.6):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2*f*t)*np.exp(-t*3) + .15*np.sin(2*np.pi*3*f*t)*np.exp(-t*5)
    return s*env(len(t), .004, .7)
def clap():
    n = int(SR*.12); s = rng.uniform(-1,1,n)
    e = np.zeros(n)
    for o in (0, int(SR*.008), int(SR*.017)): e[o:] += np.exp(-np.arange(n-o)/SR/.012)
    return np.convolve(s, np.ones(4)/4, 'same')*e*.6
def whoosh(dur=.3):
    n = int(SR*dur); s = np.convolve(rng.uniform(-1,1,n), np.ones(30)/30, 'same')
    return s*np.sin(np.pi*np.arange(n)/n)**2

# ── the sad part ───────────────────────────────────────────────
# door slam as it shuts
place(kick()*1.2 + noise_burst(.25, lo=8, decay=.05), .55, .55)
# slow sad piano in A minor
sad = [(.8,['A3','C4','E4'],'A2'), (2.3,['F3','A3','C4'],'F2'), (3.8,['C4','E4','G4'],'C3'), (5.1,['E3','G#3','B3'],'E2')]
for t0, ch, rt in sad:
    for j, n in enumerate(ch): place(piano(freq(n), 1.8), t0 + j*.05, .1)
    place(piano(freq(rt), 2.0), t0, .12)
for t0, n in [(1.05,'E5'),(1.55,'D5'),(2.05,'C5'),(2.55,'B4'),(3.05,'C5'),(3.55,'A4'),(4.05,'G4'),(4.6,'E4')]:
    place(piano(freq(n), 1.2), t0, .12, pan=.2)
# the clock ticks, faster and faster as the day spins by
tt = 2.85; gap = .32
while tt < 4.3:
    place(sweep(2600, 2400, .025, decay=.006), tt, .12, pan=.45); tt += gap; gap = max(.06, gap*.8)
# a sigh as the pup flops down
place(sweep(380, 170, .8, decay=.5)*np.linspace(1,.3,int(SR*.8)), 3.0, .05)
# rain on the little cloud
for k in range(60): place(noise_burst(.015, decay=.004), 4.45 + rng.uniform(0,1.45), rng.uniform(.03,.07), pan=rng.uniform(-.3,.3))
# "womp womp womp wommmp"
for k, (f, d) in enumerate([(311,.22),(294,.22),(277,.22),(262,.55)]):
    tp = sweep(f, f*(.94 if k==3 else .99), d, 'square')*np.convolve(np.ones(int(SR*d)), [1], 'same')[:int(SR*d)]
    tp = np.convolve(tp, np.ones(8)/8, 'same')
    if k==3: tp *= 1 + .25*np.sin(2*np.pi*6*np.arange(len(tp))/SR)
    place(tp, 4.75 + k*.25, .1)

# ── the twist ──────────────────────────────────────────────────
# record scratch
place(sweep(900, 200, .13)*.8, 5.9, .22)
place(noise_burst(.18, lo=3, decay=.06), 5.9, .12)
# doorbell: ding-dong
place(bell(freq('E6'), 1.0), 6.05, .2); place(bell(freq('C6'), 1.4), 6.35, .2)

# ── the happy part: beat drop at 6.35 ──────────────────────────
BPM = 128; BEAT = 60/BPM; BAR = 4*BEAT
CH = [('C',['C4','E4','G4'],'C2'),('G',['G3','B3','D4'],'G2'),('Am',['A3','C4','E4'],'A2'),('F',['F3','A3','C4'],'F2')]
MEL = [['G5','E5','G5','C6'],['B5','G5','D6','B5'],['C6','A5','E5','A5'],['A5','C6','F5','A5']]
t = 6.35; ci = 0
while t < 16.6:
    name, notes, rt = CH[ci%4]
    for b in range(4):
        place(kick(), t+b*BEAT, .4)
        if b%2: place(clap(), t+b*BEAT, .22, pan=-.1)
        for h in (0,.5): place(shaker(), t+(b+h)*BEAT, .035, pan=.4)
        place(bass(freq(rt)*(1.5 if b==3 else 1), .3), t+b*BEAT+.5*BEAT, .26)
        for j, n in enumerate(notes): place(pluck(freq(n), .35, .6), t+(b+.5)*BEAT+j*.01, .06, pan=-.3)
        place(bell(freq(MEL[ci%4][b]), .7), t+b*BEAT, .13, pan=.25)
    t += BAR; ci += 1
# a whoosh on every cut
for c in (7.1, 8.35, 9.65, 10.85, 12.15, 13.95): place(whoosh(.32), c-.12, .3)
# zoomies: little paw pitter-patter
for k in range(16): place(noise_burst(.02, lo=4, decay=.006), 7.15 + k*.075, .1, pan=np.sin(k)*.5)
# fetch: throw, bounce and a happy catch
place(sweep(800, 300, .25, decay=.15), 8.5, .12)
place(sweep(900, 1600, .07), 8.95, .2); place(sweep(400, 800, .15, decay=.1), 9.05, .12)
# walk: tag jingle
for k in range(5):
    tag = (bell(freq('E7'), .18)*.6 + bell(freq('A6'), .18)*.4)*np.exp(-np.arange(int(SR*.18))/SR/.05)
    place(tag, 9.7 + k*.24, .06)
# belly rubs: squeaky toy
for tt in (11.1, 11.45):
    sq = np.concatenate([sweep(1100,1700,.1), sweep(1700,1150,.12)])
    place(sq, tt, .07)
# phone notification: ding-ding
place(bell(freq('A6'), .6), 12.45, .16); place(bell(freq('E7'), .8), 12.58, .16)
# finish: a bright chord on C
fin = 16.6
for j, n in enumerate(['C5','E5','G5','C6']): place(bell(freq(n), 1.6), fin + j*.06, .16)
for n in ['C3','C4','E4','G4']: place(pluck(freq(n), 1.4, .5), fin, .1)
place(kick(), fin, .4); place(bass(freq('C2'), 1.2), fin, .3)

mix = np.stack([L, R], 1)
mix[:int(SR*.03)] *= np.linspace(0,1,int(SR*.03))[:,None]
mix[-int(SR*.6):] *= np.linspace(1,0,int(SR*.6))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "soundtrack.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
