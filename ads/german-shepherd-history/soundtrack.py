#!/usr/bin/env python3
"""Original soundtrack for the German Shepherd history ad, made entirely in code (no samples,
nothing licensed): a folk polka for the farm and the 1899 dog show, a police march, a soft
WWI drum, a ship horn over the map, silent-movie ragtime for Rin Tin Tin, a 1920s street,
a happy ukulele for today, then the polka again. Writes a 42.4 s 48 kHz stereo WAV.
"""
import numpy as np, wave, sys

SR = 48000
DUR = 42.4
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


# ── extra sounds for this one ─────────────────────────────────────
def baa(f=300, d=.6):
    t = np.arange(int(SR*d))/SR
    fv = f*(1 + .035*np.sin(2*np.pi*7*t))*(1 - .08*t/d)
    ph = 2*np.pi*np.cumsum(fv)/SR
    s = sum(a*np.sin(h*ph) for h, a in [(1,1),(2,.7),(3,.5),(4,.35),(5,.2),(6,.12)])
    s *= 1 + .5*np.sin(2*np.pi*22*t)            # the bleat's flutter
    return np.tanh(s*.6)*np.minimum(1, t/.04)*np.minimum(1, (d-t)/.12)
def whistle(d=.8):
    t = np.arange(int(SR*d))/SR
    f = 2500 + 160*np.sign(np.sin(2*np.pi*17*t))
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1, t/.02)*np.minimum(1, (d-t)/.05)
def boom(d=1.1):
    t = np.arange(int(SR*d))/SR
    f = 55*np.exp(-t*2) + 32
    s = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6)
    n = np.convolve(rng.uniform(-1,1,len(t)), np.ones(80)/80, 'same')*np.exp(-t*5)*3
    return (s + n)*np.minimum(1, t/.01)
def snare(g=1.0):
    t = np.arange(int(SR*.14))/SR
    return (noise_burst(.14, lo=2, decay=.045)*.75 + np.sin(2*np.pi*190*t)*np.exp(-t*30)*.35)*g
def klaxon():
    seg = [(260, 470, .32), (470, 470, .22), (470, 300, .22)]
    out = []
    for f0, f1, d in seg:
        t = np.arange(int(SR*d))/SR; f = f0*(f1/f0)**(t/d)
        out.append(np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR + (out[-1][-1] if False else 0))))
    s = np.concatenate(out); s = np.convolve(s, np.ones(10)/10, 'same')
    n = len(s); e = np.minimum(1, np.arange(n)/SR/.02)*np.minimum(1, (n-np.arange(n))/SR/.06)
    return s*e
def howl(d=1.0):
    t = np.arange(int(SR*d))/SR
    f = np.interp(t, [0, .3, .65, d], [470, 720, 660, 520])*(1 + .02*np.sin(2*np.pi*6*t))
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.sin(ph) + .3*np.sin(2*ph) + .1*np.sin(3*ph) + rng.uniform(-1,1,len(t))*.04
    return s*np.minimum(1, t/.12)*np.minimum(1, (d-t)/.25)
def ship_horn(f, d=.7):
    t = np.arange(int(SR*d))/SR
    s = sum(a*np.sin(2*np.pi*f*h*t*(1+.002*k)) for k, (h, a) in enumerate([(1,1),(2,.6),(3,.45),(4,.25),(5,.15)]))
    return np.convolve(s, np.ones(6)/6, 'same')*np.minimum(1, t/.06)*np.minimum(1, (d-t)/.12)
def squeak():
    return np.concatenate([sweep(1200, 1900, .1), sweep(1900, 1150, .09)])
def murmur(d):
    n = int(SR*d); s = np.convolve(rng.uniform(-1,1,n), np.ones(90)/90, 'same')
    t = np.arange(n)/SR
    return s*(1 + .5*np.sin(2*np.pi*1.3*t) + .3*np.sin(2*np.pi*2.9*t))*np.minimum(1, t/.3)*np.minimum(1, (d-t)/.3)*3
def applause(t0, d, gain):
    for _ in range(int(d*45)):
        place(clap(), t0 + rng.uniform(0, d)*(1 - rng.uniform(0,.3)), gain*rng.uniform(.4,1), pan=rng.uniform(-.7,.7))
def paws(t0, t1, step, gain=.08, pan=0):
    tt = t0
    while tt < t1: place(noise_burst(.02, lo=4, decay=.006), tt, gain, pan); tt += step
def strum(notes, t0, gain=.06, gap=.018):
    for j, n in enumerate(notes): place(pluck(freq(n), .9, .6), t0 + j*gap, gain, pan=.15)

# ── the theme: a little folk march in F ──────────────────────────
THEME = [('C5',1),('A4',.5),('C5',.5),('F5',1),('E5',.5),('D5',.5), ('C5',1),('A4',1),('G4',2),
         ('A4',1),('A#4',.5),('C5',.5),('D5',1),('C5',.5),('A#4',.5), ('A4',1),('G4',1),('F4',2)]
CH = {'F':(['F3','A3','C4'],'F2','C2'), 'C':(['E3','G3','C4'],'C2','G1'), 'Bb':(['F3','A#3','D4'],'A#1','F2')}
HALVES = ['F','F','F','C','Bb','F','C','F']          # a chord for every half bar
def polka(t0, t1, bpm, lead='acc', mgain=.11, snare_on=False, fill=True):
    B = 60/bpm; t = t0; beat = 0; mi = 0; mt = t0
    # melody
    seq = THEME*4
    for n, d in seq:
        if mt >= t1 - .05: break
        dd = min(d*B, t1-mt)
        if lead == 'acc': place(accordion(freq(n), dd*.92), mt, mgain, pan=.2)
        elif lead == 'horn': place(horn(freq(n), dd*.9), mt, mgain, pan=.15)
        elif lead == 'bell': place(bell(freq(n), max(.4, dd)), mt, mgain, pan=.2)
        mt += d*B
    # oom-pah underneath
    while t < t1 - .05:
        ch, r1, r2 = CH[HALVES[(beat//2) % 8]]
        if beat % 2 == 0: place(tuba(freq(r1 if (beat//2) % 2 == 0 else r2), .34), t, .3)
        else:
            if fill:
                for n in ch: place(accordion(freq(n), .2), t, .06, pan=-.2)
            if snare_on: place(snare(), t, .09, pan=.25)
        if not snare_on and beat % 2: place(shaker(), t, .03, pan=.4)
        t += B; beat += 1

# ── timeline (s): pasture 0 · show 3.0 · horand 7.0 · herd 10.8 · police 13.6 · war 18.0
#                map 22.6 · hollywood 25.4 · guide 30.2 · today 34.8 · end 38.4
# farm: a shepherd's horn call, birds, sheep, then the polka
for t0, n, d in [(.05,'C5',.25),(.32,'F5',.25),(.6,'A5',.6)]: place(horn(freq(n), d), t0, .15, pan=-.15)
for tt, f0, f1 in [(.9,3200,4200),(1.02,3300,4400),(2.3,2800,3600)]: place(chirp(f0, f1), tt, .05, pan=.5)
place(baa(310), 1.2, .08, pan=.35); place(baa(360, .5), 2.4, .06, pan=.5)
polka(1.25, 13.5, 112)
paws(.2, 2.9, .29, .06, -.2)
# dog show: a murmuring crowd, a "that's the one!" ding and some applause
place(murmur(3.6), 3.1, .05)
for j, n in enumerate(['C6','F6']): place(bell(freq(n), .7), 4.3 + j*.12, .12)
applause(4.45, 1.1, .05)
paws(3.05, 4.4, .29, .06)
# Horand: name chips, a pen scratch through the old name, and a ta-da
place(bell(freq('E6'), .6), 7.2, .13)
place(noise_burst(.25, lo=3, decay=.12)*np.sin(np.linspace(0, 40*np.pi, int(SR*.25))), 7.75, .09, pan=.2)
place(bell(freq('A6'), .6), 8.05, .13)
for j, n in enumerate(['F5','A5','C6']): place(bell(freq(n), 1.0), 8.6 + j*.07, .12)
# herding: quick paws, a couple of barks, sheep complaining
paws(10.85, 13.5, .21, .07, .1)
for tt, f0 in [(11.3, 520), (12.4, 560)]: place(bark(f0), tt, .32, pan=.2)
for tt, f in [(11.0, 330), (11.8, 290), (12.7, 350)]: place(baa(f, .45), tt, .06, pan=-.3)
# police: a whistle, then the theme as a brass march with a snare
place(whistle(), 13.7, .045, pan=.3)
polka(14.0, 17.9, 116, lead='horn', mgain=.1, snare_on=True)
for k in range(9): place(noise_burst(.03, lo=10, decay=.01), 13.8 + k*.42, .07, pan=-.2)       # boots on cobbles
# WWI: a soft snare roll, a far-off rumble or two, a low horn in D minor, running paws, a happy bark
for k in range(int(4.0/.06)): place(snare(.35 + .25*np.sin(k/9)), 18.05 + k*.06, .05, pan=.2)
for tt in (18.4, 19.9): place(boom(), tt, .12, pan=-.4)
B = 60/88; tt = 18.3
for n, d in [('D4',1.5),('F4',.5),('A4',2),('G4',1),('F4',1),('E4',1.5)]: place(horn(freq(n), d*B*.95), tt, .1, pan=-.1); tt += d*B
place(tuba(freq('D2'), 1.2), 18.3, .2); place(tuba(freq('A1'), 1.2), 19.66, .2)
paws(18.05, 20.6, .18, .08)
for tt, f0 in [(20.75, 540), (21.05, 580)]: place(bark(f0), tt, .32, pan=.1)
for n in ['D4','F#4','A4']: place(horn(freq(n), 1.3), 21.15, .045)
# map: a page whoosh, the dotted line, a ship's horn and landfall bells
place(whoosh(.45), 22.55, .2)
for k in range(24): place(noise_burst(.01, lo=2, decay=.003), 22.95 + k*.075, .05, pan=.3*np.sin(k))
place(ship_horn(98, .55), 23.2, .1); place(ship_horn(98, .9), 23.85, .1)
for k in range(3):
    n = int(SR*1.0); w = np.convolve(rng.uniform(-1,1,n), np.ones(40)/40, 'same')*np.sin(np.pi*np.arange(n)/n)**2
    place(w, 23.0 + k*.6, .35, pan=(k%2-.5)*.8)
place(bell(freq('E6'), .9), 24.75, .12); place(bell(freq('B5'), 1.2), 24.9, .12)
# Hollywood: silent-movie ragtime piano over a clattering projector, and a big heroic howl
RB = 60/138
RAG = [('E5',.5),('G5',.5),('E5',.5),('C5',1),('D5',.5),('E5',.5),('G5',.5), ('A5',1),('G5',.5),('E5',1),('C5',1),
       ('D5',.5),('E5',.5),('D5',.5),('B4',1),('C5',.5),('D5',.5),('F5',.5), ('E5',1),('D5',.5),('C5',2.5)]
mt = 25.5
for n, d in RAG*2:
    if mt > 30.0: break
    place(piano(freq(n), .5), mt, .1, pan=.15); mt += d*RB
STR = [('C3',['E4','G4','C5']),('G2',['D4','G4','B4']),('C3',['E4','G4','C5']),('F2',['F4','A4','C5']),
       ('G2',['D4','F4','B4']),('C3',['E4','G4','C5']),('A2',['E4','A4','C5']),('G2',['D4','G4','B4'])]
tt = 25.5; j = 0
while tt < 30.05:
    r, c = STR[(j//2) % 8]
    place(piano(freq(r), .4), tt, .12, pan=-.2)
    for n in c: place(piano(freq(n), .3), tt + RB, .045, pan=-.1)
    tt += 2*RB; j += 1
for k in range(int(4.7*18)): place(noise_burst(.008, lo=2, decay=.002), 25.45 + k/18, .03, pan=.5)
place(howl(1.0), 27.05, .16, pan=-.05)
# 1928 New York: an "ah-oo-gah" car horn, footsteps, and a warm little piano tune
place(klaxon(), 30.45, .07, pan=.4)
for k in range(9): place(noise_burst(.03, lo=10, decay=.01), 30.3 + k*.48, .06, pan=-.1)
paws(30.4, 34.6, .29, .05, .2)
GT = [('A4',1),('C5',.5),('F5',1.5),('E5',.5),('D5',.5),('C5',2),('A#4',1),('D5',.5),('G5',1.5),('F5',.5),('E5',.5),('F5',2)]
mt = 31.1; GB = 60/96
for n, d in GT:
    if mt > 34.5: break
    place(piano(freq(n), 1.0), mt, .13, pan=.1); mt += d*GB
for tt, n in [(31.1,'F2'),(32.35,'C2'),(33.6,'A#1')]: place(bass(freq(n), 1.2), tt, .2); place(piano(freq(n)*4, .9), tt+.02, .06)
# today: a bright ukulele and glockenspiel, a squeaky toy and a happy woof
UB = 60/120; tt = 34.9
for k, ch in enumerate([['F4','A4','C5','F5'],['F4','A4','C5','F5'],['C4','E4','G4','C5'],['A#3','D4','F4','A#4'],['F4','A4','C5','F5'],['C4','E4','G4','C5'],['F4','A4','C5','F5']]):
    strum(ch, tt + k*UB, .1)
    place(bass(freq(ch[0])/2, .45), tt + k*UB, .16)
mt = 35.0
for n, d in THEME[:9]:
    if mt > 38.1: break
    place(bell(freq(n)*2, .5), mt, .1, pan=.25); mt += d*UB*.75
place(squeak(), 35.7, .06, pan=.3)
place(bark(600), 37.0, .25)
# end card: the polka comes back for a happy finish
polka(38.45, 41.35, 124, mgain=.11)
fin = 41.5
for n in ['F3','A3','C4','F4']: place(accordion(freq(n), .7), fin, .1)
place(tuba(freq('F2'), .7), fin, .35)
for j, n in enumerate(['F5','A5','C6']): place(bell(freq(n), .8), fin + j*.05, .12)
place(bark(560), fin + .3, .3)
# a soft paper slide and a camera click each time a real-history picture appears
for tc in (5.5, 9.3, 16.5, 21.1, 28.7, 33.3):
    place(whoosh(.3), tc - .05, .12)
    place(noise_burst(.012, lo=2, decay=.003), tc + .12, .25); place(noise_burst(.02, lo=3, decay=.006), tc + .16, .18)

mix = np.stack([L, R], 1)
mix[:int(SR*.03)] *= np.linspace(0,1,int(SR*.03))[:,None]
mix[-int(SR*.5):] *= np.linspace(1,0,int(SR*.5))[:,None]
mix = mix/np.max(np.abs(mix))*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "soundtrack.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
