#!/usr/bin/env python3
"""Original soundtrack for the 1925 Serum Run video, made entirely in code (no samples, nothing licensed)."""
import numpy as np, wave, sys

SR = 48000
DUR = 61.6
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

# 1 · hook + outbreak (0–12.5): night, a low drone, a music box tune, wind
place(drone(D('D2'), 12.6), 0, .16); place(wind(12.6, .5), 0, .05, pan=-.3)
mt = .3
for n, d in [('A4',1),('D5',1),('F5',1),('E5',1),('D5',2),('A4',1),('C5',1),('A#4',1),('A4',2)]:
    place(bell(D(n), 1.0), mt, .06); mt += d*.55
place(bell(D('D6'), 1.6), 7.3, .05); place(sweep(300,180,.6,'square')*.4, 10.1, .05)      # "run out"
# 2 · the map (12.5–29.4): a ticking clock pulse, the plane sputters, the train chugs, the relay theme starts
for k in range(int((29.4-12.5)/.5)): place(noise_burst(.02, lo=2, decay=.006), 12.5 + k*.5, .06, pan=.3)
place(drone(D('D2'), 17), 12.5, .1)
sputter(16.6)
chug(19.0, 21.0, .09); place(whistle_train(1.0), 19.1, .08); place(whistle_train(.6), 20.2, .06)
for k in range(8): place(bell(D(['D5','F5','A5','C6','A5','F5','A5','D6'][k]), .7), 25.0 + k*.5, .07, pan=-.2 + k*.05)
# 3 · the trail (29.4–55): a driving sled-run groove with sleigh bells
BPM = 104; B = 60/BPM; t = 29.4; k = 0
chords = [['D3','F3','A3'],['A#2','D3','F3'],['C3','E3','G3'],['A2','C#3','E3']]
while t < 50.2:
    if k%4 in (0,2): place(kick(), t, .38)
    if k%4 in (1,3): place(clap(), t, .1)
    place(sleigh(), t + B/2, .09, pan=.4); place(sleigh(.08), t, .05, pan=.4)
    ch = chords[(k//4)%4]
    if k%2==0: place(pluck(D(ch[0])/1, .5, .3), t, .28)
    if k%4==0: place(strings([D(n)*2 for n in ch], B*4), t, .06)
    k += 1; t += B
mel = [('A4',1),('D5',.5),('E5',.5),('F5',1),('E5',.5),('D5',.5),('C5',1),('A4',1),('A#4',1.5),('C5',.5),('D5',2),
       ('F5',1),('G5',.5),('A5',.5),('A5',1),('G5',.5),('F5',.5),('E5',1),('C5',1),('D5',3)]
mt = 33.2
while mt < 44.5:
    for n, d in mel:
        if mt > 44.5: break
        place(bell(D(n), .6), mt, .06, pan=-.15); mt += d*B
for k in range(6): place(bark(560 + 40*k), 29.6 + k*.23, .07, pan=.2)
# the blizzard and the whiteout
place(wind(18, 1.0), 36.8, .14, pan=-.2); place(wind(10, .8), 44.8, .12, pan=.3)
for tc in (41.4, 41.9, 42.5, 43.1): place(crack(), tc, .2, pan=.2)
ding_t = 43.3; place(bell(D('A6'), 1.0), ding_t, .12); place(bell(D('E7'), .8), ding_t + .07, .08)
# 4 · Nome is saved (50.3–55): a big bright chord and a cheer
place(cheer(3.2), 51.9, .5)
for n in ['D4','F#4','A4','D5']: place(strings([D(n)], 4.5), 50.4, .12)
for j, n in enumerate(['D5','F#5','A5','D6']): place(bell(D(n), 1.4), 53.4 + j*.1, .1)
place(kick(), 53.45, .5)
# 5 · the statue and the twist (55–61.6): soft, warm piano
for j, (n, tt) in enumerate([('D4',55.2),('F#4',55.7),('A4',56.2),('D5',56.7),('B3',57.7),('D4',58.2),('G4',58.7),('B4',59.2),('A3',59.9),('E4',60.2),('A4',60.5),('C#5',60.8)]):
    place(piano(D(n), 2.0), tt, .12)
place(strings([D('D4'),D('F#4'),D('A4')], 3.6), 58.0, .08)

mix = np.stack([L, R], 1)
mix[:int(SR*.02)] *= np.linspace(0,1,int(SR*.02))[:,None]
mix[-int(SR*.6):] *= np.linspace(1,0,int(SR*.6))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "serum.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
