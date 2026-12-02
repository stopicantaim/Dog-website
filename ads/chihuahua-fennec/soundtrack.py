#!/usr/bin/env python3
"""Original soundtrack for the Chihuahua -> fennec fox ad, made entirely in code (no samples, nothing licensed)."""
import numpy as np, wave, sys

SR = 48000
DUR = 43.0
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


def bark(f0=520):
    """A cartoon 'woof': a quick falling buzzy tone with a puff of breath."""
    d = .16; t = np.arange(int(SR*d))/SR
    f = f0*np.exp(-t*5.5)
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.sin(ph) + .6*np.sin(2*ph) + .35*np.sin(3*ph) + .2*np.sin(5*ph)
    s = np.tanh(s*1.6)
    s += rng.uniform(-1,1,len(t))*.25
    s = np.convolve(s, np.ones(6)/6, 'same')
    return s*np.minimum(1, t/.006)*np.exp(-t/.06)
def chirp(f0, f1, d=.07):
    return sweep(f0, f1, d)*np.sin(np.pi*np.arange(int(SR*d))/int(SR*d))



# ── music: a bouncy desert groove (D phrygian-dominant flavour), 110 bpm ──
BPM = 110; B = 60/BPM; END = 36.7
def marimba(f, dur=.35):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*f*4*t)*np.exp(-t*30)
    return s*env(len(t), .001, .12)
D = lambda n: freq(n)
riff = ['D4','D#4','F#4','G4','A4','G4','F#4','D#4']
mel  = [('A4',1),('A#4',.5),('A4',.5),('G4',1),('F#4',1),('G4',.5),('A4',.5),('F#4',1),('D#4',.5),('D4',1.5),
        ('D5',1),('C5',.5),('A#4',.5),('A4',1),('G4',1),('F#4',.5),('G4',.5),('A4',2),('D4',1)]
bassline = ['D2','D2','A#1','A#1','C2','C2','A1','A1']
k = 0; t = 0.0
while t < END - .05:
    beat = k % 4
    if beat in (0,2): place(kick(), t, .42)
    if beat in (1,3): place(clap(), t, .17, pan=.1)
    place(shaker(), t + B/2, .07, pan=-.3); place(shaker(.04), t, .045, pan=-.3)
    if k % 2 == 0: place(pluck(D(bassline[(k//2) % 8])*2, .5, .3), t, .32)
    place(marimba(D(riff[k % 8])*2, .3), t + B/2, .1, pan=.35)
    k += 1; t += B
# the melody comes in once the dog has landed
mt = 3.4
while mt < END - .3:
    for n, d in mel:
        if mt > END - .3: break
        place(bell(D(n), .55), mt, .075, pan=-.15); mt += d*B
# ── sound effects ── (written on the 36.4 s picture timing, mapped onto the voiceover timing)
WARP = [(0,0),(3.30,3.5),(5.91,5.5),(7.91,7.2),(9.12,8.9),(11.03,10.5),(13.05,12.0),(15.15,13.7),(16.93,15.1),(19.18,16.7),(20.61,18.3),
  (23.10,20.0),(26.02,21.8),(27.45,23.1),(29.66,24.9),(31.92,26.8),(32.95,28.6),(33.37,29.0),(34.61,30.2),(36.44,32.4),(36.7,32.6),(43.0,36.4)]
def W(o):
    for (n0,o0),(n1,o1) in zip(WARP, WARP[1:]):
        if o <= o1: return n0 + (n1-n0)*(o-o0)/(o1-o0)
    return 43.0
_place = place
def place(sig, t, gain=1.0, pan=0.0): _place(sig, W(t), gain, pan)
def sizzle(d):
    n = int(SR*d); s = rng.uniform(-1,1,n); s = s - np.roll(s,1)
    crack = (rng.uniform(0,1,n) > .997)*rng.uniform(-3,3,n)
    return (s*.5 + crack)*np.minimum(1,np.arange(n)/SR/.1)*np.minimum(1,(n-np.arange(n))/SR/.2)
def buzz():
    return np.concatenate([sweep(220,210,.14,'square'), np.zeros(int(SR*.04)), sweep(180,170,.22,'square')])*.6
def shimmer(t0):
    for j, n in enumerate(['D5','F#5','A5','D6','F#6','A6']): place(bell(D(n), .7), t0 + j*.06, .09, pan=-.4 + j*.16)
    place(sweep(300, 2400, .6)*np.linspace(.0,1,int(SR*.6)), t0, .05)
def ding(t0):
    place(bell(D('A6'), 1.0), t0, .16, pan=.2); place(bell(D('E7'), .8), t0 + .07, .1, pan=.2)
def growl(d=.9):
    t = np.arange(int(SR*d))/SR; f = 70 + 8*np.sin(2*np.pi*6*t)
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.tanh(2*sum(np.sin(h*ph)/h for h in range(1,8))) + rng.uniform(-1,1,len(t))*.35
    s = np.convolve(s, np.ones(12)/12, 'same')
    return s*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.2)*(1+.5*np.sin(2*np.pi*13*t))
place(whoosh(.7), 0.0, .35)                         # falling from the sky
place(kick(), .74, .7); place(noise_burst(.3, lo=40, decay=.09), .74, .4)   # thump into the sand
place(sweep(500, 1400, .25), 1.05, .05)             # the thermometer climbs
place(buzz(), 3.5, .1); place(sizzle(2.2), 3.6, .07, pan=-.2)
for j in range(9): place(chirp(900, 1300, .05), 3.7 + j*.24, .04, pan=(-1)**j*.3)   # hot-foot hops
shimmer(5.6); ding(6.35)
place(buzz(), 8.9, .1)
for j in range(8): place(noise_burst(.09, lo=8, decay=.05), 9.0 + j*.42, .06)        # panting
shimmer(10.7); place(sweep(400, 160, .7), 11.6, .05); ding(12.0)
place(buzz(), 13.7, .1)
shimmer(15.2); ding(16.5)
place(buzz(), 18.3, .1)
place(sweep(150, 90, .5), 20.0, .12); shimmer(20.1)
for j in range(3): place(bell(D('E6'), .3), 20.6 + j*.55, .07)                   # little water drips
ding(21.7)
place(growl(), 23.2, .3, pan=.4); place(buzz(), 23.1, .07)
for j in range(22): place(noise_burst(.05, lo=4, decay=.02), 24.95 + j*.085, .11, pan=-.2)   # digging
place(sweep(700, 120, .6), 26.1, .08)               # down the hole
ding(26.9)
place(sweep(300, 1200, .18), 28.7, .14); place(noise_burst(.2, lo=30, decay=.06), 28.7, .25)   # pop!
for j, n in enumerate(['D5','F#5','A5','D6']): place(bell(D(n), 1.2), 29.0 + j*.12, .13)
for j, n in enumerate(['D4','F#4','A4','D5']): place(pluck(D(n), .9, .5), 30.4 + j*.02, .1)
place(bark(620), 31.4, .22)
# end card: a bright happy cadence in D major
tt = 32.7
for j, n in enumerate(['A4','D5','F#5','A5','D6']): place(bell(D(n), .9), tt + j*.13, .1)
for j, ch in enumerate([['D3','F#3','A3'],['G3','B3','D4'],['A3','C#4','E4'],['D3','F#3','A3','D4']]):
    for n in ch: place(pluck(D(n), 1.0, .5), tt + .6 + j*.75, .08)
    place(pluck(D(ch[0])/2, 1.0, .3), tt + .6 + j*.75, .25)
place(bark(560), 35.2, .2)

mix = np.stack([L, R], 1)
mix[:int(SR*.02)] *= np.linspace(0,1,int(SR*.02))[:,None]
mix[-int(SR*.5):] *= np.linspace(1,0,int(SR*.5))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "fennec.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
