#!/usr/bin/env python3
"""Original soundtrack for the 1925 Serum Run video (take 2: darker, more danger), made entirely in code (no samples, nothing licensed)."""
import numpy as np, wave, sys

SR = 48000
DUR = 65.8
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



def marimba(f, dur=.35):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*f*4*t)*np.exp(-t*30)
    return s*env(len(t), .001, .12)
D = lambda n: freq(n)
D = lambda n: freq(n)
def wind(d, amt=1.0):
    n = int(SR*d); s = rng.uniform(-1,1,n)
    for w in (40, 40): s = np.convolve(s, np.ones(w)/w, 'same')
    t = np.arange(n)/SR; s *= (1 + .6*np.sin(2*np.pi*.23*t) + .3*np.sin(2*np.pi*.71*t+1))
    return s/np.max(np.abs(s))*np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)*amt
def sleigh(d=.12):
    t = np.arange(int(SR*d))/SR
    return sum(np.sin(2*np.pi*f*t) for f in (2800,3650,4420,5150))*np.exp(-t*38)*.3 + noise_burst(d, lo=1, decay=.01)[:len(t)]*.3
def drone(f, d):
    t = np.arange(int(SR*d))/SR
    s = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*1.5*t) + .3*np.sin(2*np.pi*f*2.003*t)
    return s*np.minimum(1,t/1.5)*np.minimum(1,(d-t)/1.5)
def strings(fs, d):
    t = np.arange(int(SR*d))/SR; s = np.zeros_like(t)
    for f in fs:
        for det in (1, 1.003, .997): s += sum(a*np.sin(2*np.pi*f*det*h*t) for h,a in [(1,1),(2,.35),(3,.15)])
    return s*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.8)*(1+.03*np.sin(2*np.pi*5*t))/len(fs)
def crack():
    n = int(SR*.35); s = rng.uniform(-1,1,n)*np.exp(-np.arange(n)/SR/.05); s[:200] *= 3
    return np.convolve(s, np.ones(3)/3, 'same')
def cheer(d=2.5):
    n = int(SR*d); s = np.zeros(n)
    for k in range(14):
        f0 = 300 + rng.uniform(0,500); st = int(rng.uniform(0,d*.5)*SR); L = int(SR*rng.uniform(.4,1.0)); L = min(L, n-st)
        tt = np.arange(L)/SR; v = np.sin(2*np.pi*np.cumsum(f0*(1+.15*np.sin(2*np.pi*6*tt)))/SR)
        s[st:st+L] += np.tanh(2*v)*np.sin(np.pi*tt/tt[-1])*.15
    s += np.convolve(rng.uniform(-1,1,n), np.ones(20)/20,'same')*.6
    return s*np.minimum(1,np.arange(n)/SR/.2)*np.minimum(1,(n-np.arange(n))/SR/.8)
def whistle_train(d=1.2):
    t = np.arange(int(SR*d))/SR
    return sum(np.sin(2*np.pi*f*t) for f in (440,554,659))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.2)*.25
def chug(t0, t1, gain):
    t = t0; k = 0
    while t < t1: place(noise_burst(.08, lo=6, decay=.03), t, gain*(1 if k%2==0 else .6)); t += .17; k += 1
def sputter(t0):
    for k in range(8): place(sweep(120, 80, .08, 'square')*.5, t0 + k*.11 + (k%3)*.03, .07)
    place(sweep(400, 90, .9), t0 + .9, .06)

def heart(t0, t1, gap=.9, gain=.5):
    t = t0
    while t < t1:
        place(kick()*.9, t, gain); place(kick()*.6, t + .22, gain*.7); t += gap
def tick(t0, t1, gain=.05):
    t = t0; k = 0
    while t < t1: place(noise_burst(.012, lo=1, decay=.003), t, gain*(1 if k%2 else .7), pan=.35); t += .5; k += 1
def boom(t0, g=.5):
    tt = np.arange(int(SR*1.6))/SR; f = 55*np.exp(-tt*1.2)+28
    place(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2), t0, g)
    place(noise_burst(.5, lo=60, decay=.2), t0, g*.4)
def sting(t0, notes, g=.12, d=1.4):
    boom(t0, .45); place(strings([D(n) for n in notes], d), t0, g)
def tom(f=110):
    tt = np.arange(int(SR*.3))/SR; ff = f*np.exp(-tt*6)+f*.6
    return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-tt*9)
def ostinato(t0, t1, root='D2', gain=.16, step=.3):
    t = t0; k = 0; pat = [0,0,3,0,5,0,3,2]
    while t < t1:
        place(pluck(D(root)*2**(pat[k%8]/12)*2, .35, .2), t, gain); t += step; k += 1
# 1 · the sickroom (0–15): heartbeat, ticking clock, dark drone, a thin high string, a minor music box
heart(.0, 15.0, .9, .42); tick(.25, 15.0, .05)
place(drone(D('D2'), 15.4), 0, .2); place(strings([D('A4')], 15.0), .2, .04)
mt = 1.0
for n, d in [('D5',1),('F5',1),('E5',1),('C#5',2),('D5',1),('A4',1),('A#4',1),('A4',2)]:
    place(bell(D(n), 1.2), mt, .045); mt += d*.7
sting(3.25, ['D3','F3','G#3'])           # "were dying"
sting(8.35, ['D3','F3','A3'], .1)        # diphtheria
sting(13.13, ['C#3','E3','G3'], .1)      # medicine had run out
# 2 · the map (15–27.3): a tense ostinato, stingers on every "But…"
ostinato(15.06, 27.3, 'D2', .15); tick(15.06, 27.3, .04)
place(drone(D('D2'), 12.5), 15.0, .12)
sting(15.63, ['D3','G#3']); sputter(16.4)
chug(18.5, 20.4, .08); place(whistle_train(.9), 18.6, .07)
sting(20.68, ['C3','D#3','F#3'])
for k in range(8): place(bell(D(['D5','F5','A5','D6','A5','F5','A5','D6'][k]), .6), 24.8 + k*.3, .05)
# 3 · the race (27.3–31.9): driving toms and wind
B = .29; t = 27.3; k = 0
while t < 41.7:
    place(tom(95 if k%4==0 else 130), t, .32 if k%2==0 else .18, pan=(-.2 if k%2 else .2)); 
    if k%4==0: place(kick(), t, .3)
    t += B; k += 1
ostinato(27.3, 41.7, 'D2', .17, .145)
place(wind(14.6, .8), 27.2, .09)
# 4 · the sea ice (32–41.7): the storm hits; the ice cracks
sting(32.05, ['D3','F3','G#3','B3'], .14, 2.0); place(wind(10, 1.0), 31.9, .14, pan=-.3)
place(strings([D('D4'),D('D#4')], 7.5), 34.6, .07)
for tc in (39.1, 39.55, 40.1, 40.7, 41.1): place(crack(), tc, .28, pan=.15); 
boom(39.1, .5)
# 5 · the whiteout and the flip (41.7–48.3): roaring wind; a crash; then just a heartbeat
place(wind(7.5, 1.0), 41.6, .2, pan=.2)
place(strings([D('D3'),D('G#3')], 2.2), 41.8, .08)
boom(43.85, .7); place(noise_burst(.7, lo=8, decay=.25), 43.85, .35); place(crack(), 43.9, .3)
heart(45.7, 51.0, .75, .5); place(drone(D('D2'), 5.5), 45.6, .15)
# 6 · the dig (48.3–52): scraping snow, faster heart, then release
for k in range(18): place(noise_burst(.12, lo=5, decay=.05), 48.3 + k*.13, .09, pan=-.1)
place(sweep(200, 900, .5)*np.linspace(0,1,int(SR*.5)), 50.4, .05)
for j, n in enumerate(['D4','F#4','A4','D5']): place(strings([D(n)], 3.0), 50.7 + j*.05, .09)
for j, n in enumerate(['A5','D6','F#6']): place(bell(D(n), 1.2), 50.75 + j*.1, .1)
# 7 · into Nome (52.4–61.4): hope: warm strings in D major, bells, a cheer
for k, ch in enumerate([['D3','F#3','A3'],['G3','B3','D4'],['A3','C#4','E4'],['D3','F#3','A3','D4']]):
    place(strings([D(n) for n in ch], 2.4), 52.4 + k*2.0, .09)
    place(pluck(D(ch[0])/2, 1.0, .3), 52.4 + k*2.0, .2)
mt = 53.0
for n, d in [('A4',1),('D5',1),('F#5',1),('E5',1),('D5',2),('B4',1),('D5',1),('A5',2),('F#5',2)]:
    place(bell(D(n), .9), mt, .07); mt += d*.45
place(cheer(3.0), 56.9, .45); place(kick(), 59.45, .4)
for j, n in enumerate(['D5','F#5','A5','D6']): place(bell(D(n), 1.4), 59.5 + j*.1, .1)
# 8 · the statue and the twist (61.4–65.8): soft piano, a breath of silence, then a warm, bittersweet chord
for n, tt in [('D4',61.4),('F#4',61.8),('A4',62.2)]: place(piano(D(n), 1.6), tt, .11)
for n in ['B3','D4','F#4','A4']: place(piano(D(n), 3.0), 63.15, .1)
place(strings([D('B3'),D('D4'),D('F#4')], 2.6), 63.2, .07)
for n in ['G3','B3','D4','G4']: place(piano(D(n), 2.5), 64.6, .1)

mix = np.stack([L, R], 1)
mix[:int(SR*.02)] *= np.linspace(0,1,int(SR*.02))[:,None]
mix[-int(SR*.5):] *= np.linspace(1,0,int(SR*.5))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "serum2.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
