#!/usr/bin/env python3
"""Original holiday soundtrack for the "Home for the holidays" ad, made entirely in
code (no samples, nothing licensed): sleigh bells, glockenspiel and plucked strings in
G, with wind, a crackling fire and a twinkly finish. Writes a 16.4 s 48 kHz stereo WAV.
Scenes: 0 snowy night · 5.4 by the fire · 10.8 end card · 16.4
"""
import numpy as np, wave, sys

SR = 48000
DUR = 16.4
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


# ── an original holiday tune in G, 120 bpm: sleigh bells, glockenspiel, plucked strings
BPM = 120; BEAT = 60/BPM; BAR = 4*BEAT
CH = [('G',['G3','B3','D4','G4']),('Em',['E3','G3','B3','E4']),('C',['C4','E4','G4','C5']),('D',['D4','F#4','A4','D5'])]
RT = {'G':'G2','Em':'E2','C':'C3','D':'D3'}
MEL = [[(0,'B5',1),(1,'D6',.5),(1.5,'B5',.5),(2,'G5',1),(3,'A5',1)],
       [(0,'G5',1),(1,'E5',.5),(1.5,'G5',.5),(2,'B5',1.5),(3.5,'A5',.5)],
       [(0,'G5',.5),(.5,'A5',.5),(1,'B5',1),(2,'C6',1),(3,'E6',1)],
       [(0,'D6',1.5),(1.5,'C6',.5),(2,'B5',1),(3,'A5',1)]]

def sleigh(dur=.12):
    """sleigh bells: a cluster of bright, slightly detuned partials with a noisy shimmer"""
    n = int(SR*dur); t = np.arange(n)/SR
    s = sum(np.sin(2*np.pi*f*t + rng.uniform(0,6)) for f in (5200,6100,7300,8400))
    s = s*.25 + rng.uniform(-1,1,n)*.35
    return s*env(n,.002,.035)

def bar(t0, ci, vol=1.0, bells=True, melody=True, soft=False):
    name, notes = CH[ci%4]
    for b, a in [(0,1.0),(1,.55),(2,.85),(3,.55)]:
        for k, n in enumerate(notes): place(pluck(freq(n), 1.0 if soft else .7, .45), t0+b*BEAT+k*.015, .085*a*vol, pan=-.25)
    place(bass(freq(RT[name]), .5), t0, .3*vol); place(bass(freq(RT[name])*1.5, .4), t0+2*BEAT, .22*vol)
    if bells:
        for b in np.arange(0,4,.5): place(sleigh(), t0+b*BEAT, .05*vol*(1.25 if b%1 else .85), pan=.35)
        for b in [0,2]: place(kick(), t0+b*BEAT, .22*vol)
    if melody:
        for b, n, ln in MEL[ci%4]: place(bell(freq(n), 1.1), t0+b*BEAT, .15*vol, pan=.2)

# scene 1 (0–5.4): soft wind, then the band comes in
w = noise_burst(5.6, lo=180, decay=99)*.0
n_ = int(SR*5.4); tt = np.arange(n_)/SR
wind = np.convolve(rng.uniform(-1,1,n_), np.ones(120)/120, 'same')*(.6+.4*np.sin(2*np.pi*.35*tt))
wind *= np.minimum(1,tt/.8)*np.minimum(1,(5.4-tt)/.6)
place(wind, 0, .5)
for j, n in enumerate(['D6','G6','B6']): place(bell(freq(n), 1.4), .3+j*.15, .13, pan=.3)
t = 0.0; ci = 0
while t < 5.4-1e-6:
    bar(t, ci, vol=.65 if t < BAR else 1.0, bells=t >= BAR*.5, melody=t >= BAR); t += BAR; ci += 1
# scene 2 (5.4–10.8): cozier, crackling fire under the tune
for k in range(70):
    tt = 5.5 + rng.uniform(0, 5.2)
    place(noise_burst(.012 + rng.uniform(0,.02), decay=.006), tt, rng.uniform(.04,.12), pan=rng.uniform(-.4,.1))
place(sweep(500, 260, .7, decay=.5), 8.2, .05)                   # a happy sigh as the pup settles
t = 5.4
while t < 10.8-1e-6:
    bar(t, ci, vol=.85, bells=True, melody=True, soft=True); t += BAR; ci += 1
# end card (10.8–16.4): whoosh, the tune once more, a twinkly finish on G
place(noise_burst(.5, lo=60, decay=.3)*np.linspace(1,.2,int(SR*.5)), 10.75, .22)
t = 10.8
for c in [2,3,0]:
    bar(t, c, vol=1.0); t += BAR*.75
fin = 10.8 + BAR*2.25 + .1
for j, n in enumerate(['G5','B5','D6','G6','B6']): place(bell(freq(n), 2.4), fin + j*.08, .16)
for n in ['G2','G3','B3','D4','G4']: place(pluck(freq(n), 2.2, .5), fin, .11)
place(bass(freq('G2'), 1.6), fin, .32)
for k in range(10): place(sleigh(.2), fin + k*.06, .05*(1-k/10), pan=.35)

mix = np.stack([L, R], 1)
mix[:int(SR*.05)] *= np.linspace(0,1,int(SR*.05))[:,None]
mix[-int(SR*1.0):] *= np.linspace(1,0,int(SR*1.0))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "soundtrack.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
