#!/usr/bin/env python3
"""Original soundtrack for the "From badger hunter to belly rubs" history ad, made
entirely in code (no samples, nothing licensed): a hunting-horn call and an oom-pah
polka for 1600s Germany, birds, digging, cartoon woofs, a grumpy badger, a music box,
fire crackles and a cuckoo clock, a grunting boar, rabbit boings, a royal fanfare and minuet, a sea
waltz over the map, waves, gulls and a ship's bell for the voyage, then a polka reprise. Writes a 38.2 s 48 kHz stereo WAV.
"""
import numpy as np, wave, sys

SR = 48000
DUR = 38.2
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


# timeline (s): forest 0 · name 2.6 · burrow 5.2 · bark 7.8 · boar 10.1 · rabbit 12.7 · coats 15.1
#               royal 17.9 · map 20.5 · ship 23.1 · hearth 25.6 · end 28.2  (the original layout;
#  sound effects below are written on that layout and shifted by shift() to the current one, where
#  the scenes with a real-history picture card at the end are a second or so longer)
def accordion(f, dur):
    """Reedy accordion: a few saw-ish harmonics, two voices a hair apart, gentle tremolo."""
    t = np.arange(int(SR*dur))/SR
    s = np.zeros_like(t)
    for det in (1.0, 1.004):
        for h, a in [(1,1),(2,.5),(3,.33),(4,.22),(5,.12)]:
            s += a*np.sin(2*np.pi*f*det*h*t)
    s *= 1 + .12*np.sin(2*np.pi*5.5*t)
    e = np.minimum(1, t/.02)*np.minimum(1, (dur-t)/.04)
    return s*e*.25
def tuba(f, dur=.3):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t) + .2*np.sin(2*np.pi*3*f*t)
    return s*np.minimum(1, t/.015)*np.exp(-t/.18)
def horn(f, dur):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*2*f*t) + .2*np.sin(2*np.pi*3*f*t) + .08*np.sin(2*np.pi*4*f*t)
    return s*np.minimum(1, t/.06)*np.minimum(1, (dur-t)/.08)*(1+.04*np.sin(2*np.pi*5*t))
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

OLD = [0, 2.6, 5.2, 7.8, 10.1, 12.7, 15.1, 17.9, 20.5, 23.1, 25.6, 28.2]
NEW = [0, 2.6, 5.2, 7.8, 11.1, 14.7, 17.1, 20.9, 24.5, 27.1, 30.6, 34.2]
def shift(t):
    i = max(k for k in range(len(OLD)) if OLD[k] <= t + 1e-6)
    return NEW[i] + t - OLD[i]
place_abs = place
def place(sig, t, gain=1.0, pan=0.0): place_abs(sig, shift(t), gain, pan)

# ── 1600s: hunting horn, then an oom-pah polka ─────────────────
for t0, n, d in [(.05,'G4',.28),(.35,'D5',.28),(.65,'G5',.7)]:
    place(horn(freq(n), d), t0, .17, pan=-.15)
BPM = 116; BEAT = 60/BPM
POL = [('G',['G3','B3','D4'],'G2','D2'),('D',['F#3','A3','D4'],'D2','A1'),('D',['F#3','A3','D4'],'D2','A1'),('G',['G3','B3','D4'],'G2','D2')]
TUNE = ['B4','D5','G5','D5', 'A4','C5','F#5','D5', 'C5','A4','F#4','A4', 'B4','G4','D5','G4']
t = 1.4; k = 0
while t < 20.8:
    name, ch, r1, r2 = POL[(k//4)%4]
    place_abs(tuba(freq(r1 if k%2==0 else r2), .34), t, .32)                 # oom
    for j, n in enumerate(ch): place_abs(accordion(freq(n), .2), t+BEAT/2, .07, pan=-.2)   # pah
    place_abs(accordion(freq(TUNE[k%16]), BEAT*.9), t, .11, pan=.2)
    if k%2==1: place_abs(shaker(), t+BEAT/2, .03, pan=.4)
    t += BEAT; k += 1
# forest birds
for tt, f0, f1 in [(1.0,3200,4200),(1.12,3300,4400),(1.9,2800,3600),(2.05,2900,3800),(4.4,3400,4600)]:
    place(chirp(f0, f1), tt, .05, pan=.5)
# "Dachs" / "Hund" chips pop in, then a little ta-da
place(bell(freq('E6'), .6), 2.75, .14); place(bell(freq('G6'), .6), 3.4, .14)
for j, n in enumerate(['G5','B5','D6']): place(bell(freq(n), 1.0), 4.05 + j*.07, .12)
# burrow: pitter-patter, then digging and a slide-whistle dive
for k2 in range(6): place(noise_burst(.02, lo=4, decay=.006), 5.25 + k2*.16, .1, pan=-.2)
for k2 in range(9): place(noise_burst(.07, lo=12, decay=.025), 6.2 + k2*.1, .16, pan=.15)
place(sweep(1400, 350, .6), 6.75, .06)
for k2 in range(5): place(noise_burst(.05, lo=20, decay=.03), 7.0 + k2*.13, .1)
# a little 'pop' as the pup wriggles back out of the hole
place(sweep(500, 1100, .09), 8.05, .12)
# bark scene: WOOF x4, and a grumpy badger "hmph"
for tt, f0 in [(8.25,540),(8.65,500),(9.05,560),(9.5,480)]: place(bark(f0), tt, .45, pan=-.1)
place(sweep(220, 150, .35, 'square')*np.exp(-np.arange(int(SR*.35))/SR/.2), 8.8, .05, pan=.3)
# boar: grunts, and the pack barking away
for tt in (10.35, 11.0, 11.7):
    gr = sweep(110, 80, .28, 'square')*np.exp(-np.arange(int(SR*.28))/SR/.12)
    place(np.convolve(gr, np.ones(20)/20, 'same'), tt, .18, pan=.3)
for k2 in range(9): place(bark(470+60*(k2%3)), 10.25 + k2*.27 + (k2%2)*.05, .3, pan=(-.5,0,.5)[k2%3])
# rabbit: boing on every hop, quick paws behind
for k2 in range(6): place(sweep(300, 900, .12, decay=.08), 12.75 + k2*.35, .1, pan=.3)
for k2 in range(14): place(noise_burst(.018, lo=4, decay=.005), 12.8 + k2*.16, .08, pan=-.2)
# coats: a ding for each label
for k2, n in enumerate(['C6','E6','G6']): place(bell(freq(n), .7), 15.55 + k2*.5, .15)
# royal: trumpet fanfare, then a harpsichord minuet
for t0, n, d in [(17.95,'C5',.16),(18.12,'C5',.16),(18.29,'C5',.16),(18.46,'G5',.6)]:
    place(horn(freq(n), d)*1.0, t0, .16)
MIN = ['E5','C5','D5','E5','G5','D5','C5']
for j, n in enumerate(MIN): place(pluck(freq(n), .5 if j<6 else .4, .9), 19.05 + j*.17, .12, pan=.2)
for j, n in enumerate(['C3','G3','C3']): place(pluck(freq(n), .5, .7), 19.05 + j*.34, .1, pan=-.2)
# map: a soft page-turn, then a lilting sea waltz on the accordion that carries on over the ship
place_abs(whoosh(.45), 24.25, .22)
for k2 in range(24): place(noise_burst(.01, lo=2, decay=.003), 20.9 + k2*.08, .05, pan=.3*np.sin(k2))   # the dotted line being drawn
place(bell(freq('E6'), .9), 22.75, .12); place(bell(freq('B5'), 1.2), 22.9, .12)                        # landfall
BW = .49
SEA = [('D5',2),('B4',1),('G4',2),('B4',1),('A4',2),('F#4',1),('G4',3)]
tt = 24.7
for n, d in SEA: place_abs(accordion(freq(n), d*BW*(.8 if n=='G4' and d==3 else .95)), tt, .11, pan=.1); tt += d*BW
for j in range(int((tt-24.7)/(3*BW))):
    t0 = 24.7 + j*3*BW; r, c = [('G2',['G3','B3','D4']),('D2',['F#3','A3','D4']),('C2',['E3','G3','C4']),('G2',['G3','B3','D4'])][j%4]
    place_abs(tuba(freq(r), .45), t0, .22)
    for b in (1,2):
        for n in c: place_abs(accordion(freq(n), BW*.6), t0+b*BW, .04, pan=-.2)
# ship: waves, gulls and a ship's bell
for k2 in range(6):
    n = int(SR*1.1); w = np.convolve(rng.uniform(-1,1,n), np.ones(40)/40, 'same')*np.sin(np.pi*np.arange(n)/n)**2
    place(w, 22.95 + k2*.55, .5, pan=(k2%2-.5)*.8)
for tt in (23.5, 24.6): place(np.concatenate([sweep(1800,2600,.12), sweep(2600,1500,.18)]), tt, .04, pan=.6)
for tt in (23.2, 23.5): place(bell(freq('A5'), 1.0), tt, .14)
# hearth: soft music box, fire crackles, and a cuckoo clock
mb = ['D5','B4','G4','B4','A4','F#4','G4']
for j, n in enumerate(mb): place_abs(bell(freq(n), .8 if j<6 else 1.0), 30.75 + j*.4, .1, pan=.2)
for n in ['G3','B3','D4']: place(pluck(freq(n), 1.8, .3), 25.7, .06)
place(bass(freq('G2'), 1.4), 25.7, .14)
for k2 in range(28): place(noise_burst(.012, decay=.003), 25.65 + rng.uniform(0,3.3), rng.uniform(.04,.1), pan=rng.uniform(-.2,.2))
for tt, n in [(26.9,'E5'),(27.15,'C#5')]:
    tc = np.arange(int(SR*.22))/SR
    place(np.sin(2*np.pi*freq(n)*tc)*np.minimum(1,tc/.01)*np.exp(-tc/.12), tt, .2, pan=.4)
# end card: the polka comes back for a happy finish
BEAT = 60/124; t = 34.2; k = 0
while t < 36.9:
    name, ch, r1, r2 = POL[(k//4)%4]
    place_abs(tuba(freq(r1 if k%2==0 else r2), .34), t, .32)
    for j, n in enumerate(ch): place_abs(accordion(freq(n), .2), t+BEAT/2, .07, pan=-.2)
    place_abs(accordion(freq(TUNE[k%16]), BEAT*.9), t, .11, pan=.2)
    place_abs(shaker(), t+BEAT/2, .03, pan=.4)
    t += BEAT; k += 1
fin = 37.45
for n in ['G3','B3','D4','G4']: place_abs(accordion(freq(n), .7), fin, .1)
place_abs(tuba(freq('G2'), .7), fin, .35)
for j, n in enumerate(['G5','B5','D6']): place_abs(bell(freq(n), .8), fin + j*.05, .12)
place_abs(bark(560), fin+.3, .3)
# a soft paper slide and a camera click each time a real-history picture appears
for tc in (9.6, 13.2, 19.4, 23.0, 29.1, 32.7):
    place_abs(whoosh(.3), tc-.05, .12)
    place_abs(noise_burst(.012, lo=2, decay=.003), tc+.12, .25); place_abs(noise_burst(.02, lo=3, decay=.006), tc+.16, .18)
# the royal scene is longer now: a little harpsichord flourish under the painting
for j, n in enumerate(['C5','E5','G5','C6']): place_abs(pluck(freq(n), .7, .9), 23.25 + j*.12, .1, pan=.2)

mix = np.stack([L, R], 1)
mix[:int(SR*.03)] *= np.linspace(0,1,int(SR*.03))[:,None]
mix[-int(SR*.5):] *= np.linspace(1,0,int(SR*.5))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "soundtrack.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
