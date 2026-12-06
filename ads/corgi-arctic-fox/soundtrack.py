#!/usr/bin/env python3
"""Corgi to Arctic fox: a light trap-style track with icy wind, snores, bear footsteps, a chomp, digging and a reveal drop. Made entirely in code, nothing sampled or licensed."""
import numpy as np, wave, sys

SR = 48000
import re, os
HTML = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corgi.html")).read()
LB = HTML[HTML.index("const LINES = ["):]; LB = LB[:LB.index("];")]
LN = [(float(a),float(b)) for a,b in re.findall(r'\[([\d.]+),([\d.]+),"', LB)]
DUR = LN[-1][1] + 1.5
N = int(SR*DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def _place_raw(sig, t, gain=1.0, pan=0.0):
    i = int(t*SR); j = min(N, i+len(sig))
    if i >= N or j <= i: return
    s = sig[:j-i]*gain
    L[i:j] += s*np.cos((pan+1)*np.pi/4)*1.41
    R[i:j] += s*np.sin((pan+1)*np.pi/4)*1.41
SHIFT_ON = False
def place(sig, t, gain=1.0, pan=0.0):
    if SHIFT_ON and t >= 14.0: t += 5.06
    _place_raw(sig, t, gain, pan)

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
D = lambda n: freq(n)
BPM = 140; B = 60/BPM; S = B/4                      # one beat, one 16th
def b808(f, d=.9, glide=0):
    t = np.arange(int(SR*d))/SR; ff = f*(1 + glide*np.exp(-t*18))
    s = np.sin(2*np.pi*np.cumsum(ff)/SR); s = np.tanh(2.2*s)
    return s*np.minimum(1,t/.004)*np.exp(-t/(d*.55))
def kick2():
    t = np.arange(int(SR*.32))/SR; f = 160*np.exp(-t*30)+48
    return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*11)
def snare():
    t = np.arange(int(SR*.25))/SR; n = rng.uniform(-1,1,len(t)); n = n - np.roll(n,1)*.6
    return (n*.7*np.exp(-t*18) + np.sin(2*np.pi*190*t)*np.exp(-t*30)*.6)
def hat(d=.035, open_=False):
    n = int(SR*(.18 if open_ else d)); s = rng.uniform(-1,1,n); s = s - np.roll(s,1); s = s - np.roll(s,1)*.5
    return s*np.exp(-np.arange(n)/SR/(.06 if open_ else .012))*.5
def lead(f, d):
    t = np.arange(int(SR*d))/SR; vib = 1 + .006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.15)
    ph = 2*np.pi*np.cumsum(f*vib)/SR
    s = .6*np.sign(np.sin(ph)) + .4*(2*((ph/(2*np.pi))%1)-1)
    k = np.ones(6)/6; s = np.convolve(s, k, 'same')             # take the fizz off
    return s*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.03)*.35
def stab(fs, d=.22):
    t = np.arange(int(SR*d))/SR
    s = sum(np.sign(np.sin(2*np.pi*f*t))*.5 + np.sin(2*np.pi*f*2*t)*.3 for f in fs)/len(fs)
    return np.convolve(s, np.ones(8)/8, 'same')*np.exp(-t*9)
def riser(d):
    n = int(SR*d); t = np.arange(n)/SR; s = rng.uniform(-1,1,n); s = s - np.roll(s,1)*(.3+.6*t/d)
    return s*(t/d)**2*.6 + sweep(200, 1800, d)*(t/d)**2*.4
def impact():
    t = np.arange(int(SR*1.4))/SR; f = 70*np.exp(-t*2)+30
    return np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*3) + rng.uniform(-1,1,len(t))*np.exp(-t*14)*.4
def echo(sig, delay=B*.75, fb=.35, n=3):
    out = np.copy(sig); dl = int(SR*delay)
    out = np.concatenate([out, np.zeros(dl*n)])
    for k in range(1,n+1): out[k*dl:k*dl+len(sig)] += sig*(fb**k)
    return out

# drum patterns, one bar = 16 sixteenths. energy: 0 off, 1 half, 2 full, 3 full + rolls
KICK = [1,0,0,0, 0,0,0,0, 0,0,1,0, 0,0,0,0]
SNR  = [0,0,0,0, 0,0,0,0, 1,0,0,0, 0,0,0,0]
def bars(t0, t1, energy, root='D1'):
    t = t0; k = 0
    while t < t1 - 1e-6:
        st = k % 16
        if energy>=1 and KICK[st]: place(kick2(), t, .55)
        if energy>=1 and SNR[st]: place(snare(), t, .32); place(clap(), t, .12)
        if energy>=1 and st in (0,10): place(b808(D(root), .8 if st==0 else .5, glide=.5 if st==10 else 0), t, .38)
        if energy>=1 and st==14: place(b808(D(root)*2**(3/12), .3), t, .3)
        if energy>=2 and st%2==0: place(hat(), t, .12, pan=.25)
        if energy>=3 and st in (12,13,14,15): place(hat(.02), t, .09, pan=.25); place(hat(.02), t+S/2, .07, pan=.25)   # roll
        if energy>=2 and st==6: place(hat(open_=True), t, .08, pan=-.25)
        t += S; k += 1
# the lead hook: D phrygian dominant (D Eb F# G A Bb C), two bars
HOOK = [('D5',2),('F#5',1),('G5',1),('A5',2),('G5',1),('F#5',1),('D#5',2),('D5',2),('A4',2),('C5',2),
        ('D5',2),('F#5',1),('G5',1),('A5',3),('C6',1),('A#5',2),('A5',2),('G5',2),('F#5',2)]
def hook(t0, t1, g=.11):
    t = t0
    while t < t1 - .05:
        for n, d in HOOK:
            if t >= t1 - .05: break
            dd = min(d*S, t1 - t); place(echo(lead(D(n), dd*.95)), t, g, pan=-.1); t += d*S
def stabs(t0, t1, g=.07):
    t = t0; k = 0
    chords = [['D4','F#4','A4'],['D#4','G4','A#4'],['C4','D#4','G4'],['D4','F#4','A4']]
    while t < t1 - 1e-6:
        ch = chords[(k//8)%4]
        if k%8 in (0,3,6): place(stab([D(n) for n in ch]), t, g, pan=.15)
        t += S*2; k += 1


# ── arrangement on the voiceover timing ──
def prop_drone(d):
    t = np.arange(int(SR*d))/SR; f = 95*(1 + .03*np.sin(2*np.pi*.7*t))
    ph = 2*np.pi*np.cumsum(f)/SR; s = np.tanh(1.8*(np.sin(ph) + .5*np.sin(2*ph) + .3*np.sin(3*ph)))*(1 + .35*np.sin(2*np.pi*31*t))
    return s*np.minimum(1, t/.15)*np.minimum(1, (d-t)/.5)
def wind(d, amt=1.0):
    n = int(SR*d); s = rng.uniform(-1,1,n)
    for w in (40, 40): s = np.convolve(s, np.ones(w)/w, 'same')
    t = np.arange(n)/SR; s *= (1 + .6*np.sin(2*np.pi*.23*t) + .3*np.sin(2*np.pi*.71*t+1))
    return s/np.max(np.abs(s))*np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)*amt
def bonk(f=520):
    t = np.arange(int(SR*.25))/SR; ff = f*np.exp(-t*8)
    return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t*14) + noise_burst(.25, lo=4, decay=.02)[:len(t)]*.3
def boing():
    t = np.arange(int(SR*.4))/SR; f = 180 + 120*np.sin(2*np.pi*9*t)*np.exp(-t*5)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5)
def squeak2():
    t = np.arange(int(SR*.2))/SR; f = 2200 + 900*np.sin(np.pi*t/.2)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.2)
K = lambda i: LN[i][0]; E = lambda i: LN[i][1]
def notif(t0):
    place(bell(D('E6'), .35), t0, .13, pan=.3); place(bell(D('B6'), .4), t0 + .09, .12, pan=.3)
def clank(t0, g=.2, f=1900):
    place(bell(f, .5)*np.exp(-np.arange(int(SR*.5))/SR*9), t0, g*.6, pan=.2); place(noise_burst(.05, lo=1, decay=.01), t0, g, pan=.2); place(bell(f*1.37, .4), t0, g*.25, pan=.2)
def whine(d, f=820):
    t = np.arange(int(SR*d))/SR; ff = f*(1 + .02*np.sin(2*np.pi*31*t))
    ph = 2*np.pi*np.cumsum(ff)/SR; s = np.tanh(2*(np.sin(ph) + .5*np.sin(2*ph) + .3*np.sin(3.01*ph))) + rng.uniform(-1,1,len(t))*.15
    return s*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08)
def smash(t0, g=.4):
    place(noise_burst(.6, lo=1, decay=.12), t0, g); place(impact(), t0, g*.5)
    for k in range(14): place(bell(D(['A6','C7','E7','G7','B6'][k%5]), .3), t0 + .02 + k*.035 + (k%3)*.01, .05, pan=(k%5-2)*.2)
def slam(t0, g=.5):
    place(impact(), t0, g); place(kick2(), t0, g*.8); clank(t0, .25, 700); place(noise_burst(.25, lo=12, decay=.06), t0, g*.4)
def flap(t0):
    for k in range(3): place(whoosh(.09), t0 + k*.1, .12, pan=-.2)
def mmf(t0):
    t = np.arange(int(SR*.3))/SR; f = 300 + 80*np.sin(2*np.pi*7*t); s = np.sin(2*np.pi*np.cumsum(f)/SR) + .5*np.sin(4*np.pi*np.cumsum(f)/SR)
    place(np.convolve(s, np.ones(40)/40, 'same')*np.sin(np.pi*t/.3), t0, .14, pan=.3)
def cricket(t0, d):
    t = 0.0
    while t < d:
        c = np.sin(2*np.pi*4300*np.arange(int(SR*.05))/SR)*np.sin(np.pi*np.arange(int(SR*.05))/int(SR*.05))*(1+np.sin(2*np.pi*60*np.arange(int(SR*.05))/SR))
        for k in range(3): place(c, t0 + t + k*.07, .018, pan=.5)
        t += .9 + .3*np.sin(t)
# birdsong + leaves in the day
WRAP, NOM = 17.75, 24.08
TOSS, CURL, WAKE = K(6) + 1.0, K(3) + .05, K(5) - .15
GRAB, DIGT, DROPF, COVER = K(8) + .1, K(8) + .7, K(8) + 1.9, K(8) + 2.35
def snore(t0):
    t = np.arange(int(SR*.9))/SR; s = rng.uniform(-1,1,len(t)); s = np.convolve(s, np.ones(60)/60, 'same')
    s *= (1 + .8*np.sin(2*np.pi*38*t))*np.sin(np.pi*t/.9)**2; place(s/np.max(np.abs(s)), t0, .05, pan=.2)
def crunch(t0, g=.12):
    place(noise_burst(.08, lo=3, decay=.025), t0, g, pan=.15)
def chomp(t0):
    for k in range(3): place(bonk(300 + k*40)[:int(SR*.12)], t0 + k*.13, .14, pan=.2); crunch(t0 + k*.13 + .02, .08)
def stomp(t0, g=.18):
    place(kick2()[:int(SR*.25)], t0, g, pan=-.2); place(noise_burst(.12, lo=6, decay=.05), t0, g*.4, pan=-.2)
def pizz(t0, f, g=.07):
    place(pluck(f, .25, .7), t0, g, pan=.3)
# the Arctic: wind all the way through, stronger at night
place(wind(DUR, .6), 0, .06, pan=-.3); place(wind(DUR, .6), 0, .05, pan=.3)
# the drop: the plane, the fall, the slam
place(prop_drone(2.0), 0, .14, pan=-.3); place(whoosh(.7), .75, .22); place(sweep(1400, 300, .7), .75, .07)
place(impact(), 1.45, .5); place(noise_burst(.5, lo=2, decay=.15), 1.45, .3); place(kick2(), 1.45, .4)
place(boing(), 1.68, .1)
bars(2.0, K(1), 1, 'E1')
# fifty below: shivers, the heat draining
for k in range(4): place(buzz(), K(1) + .3 + k*.8, .04, pan=(k%2-.5)*.4)
place(sweep(900, 200, 2.5), K(1) + .5, .05)
bars(K(1), K(2), 1, 'F1')
# fur: the fix
place(riser(.6), K(2) - .6, .12); place(impact(), K(2), .3); shimmer(K(2) + .3); ding(K(2) + .6)
bars(K(2), K(3) - .2, 2, 'E1'); stabs(K(2), K(3) - .2, .05)
for k in range(4): place(squeak2(), 10.15 + k*.12, .03, pan=.2)
ding(10.4)
# sleep: snores, the wind bites
place(whoosh(.5), CURL + .1, .12); crunch(CURL + .22, .1)
for k in range(4): snore(CURL + .7 + k*1.45)
place(wind(3.0, 1.0), K(3) + .4, .16, pan=.4)
for k in range(3): place(sweep(2600, 1800, .35), K(3) + 1.6 + k*.45, .03, pan=.5)
# the tail: grows, wraps, blanket
place(riser(.5), K(4) - .5, .1); place(impact(), K(4), .25)
place(sweep(200, 900, 1.2), K(4) + .2, .07); place(boing(), K(4) + 1.4, .1)
place(whoosh(.6), WRAP - .1, .2); ding(WRAP + .9)
bars(K(4), K(5) - .2, 2, 'E1'); hook(K(4), K(5) - .2, .05)
# nothing to eat: growl
place(growl(.9), K(5) + .5, .12); place(sweep(500, 380, .2), K(5) + .2, .06); place(sweep(380, 250, .3), K(5) + .45, .06)
# the polar bear: heavy steps, the sneak, the toss, the chomp
BEAR0, BEAR1 = K(6) - .7, K(6) + 3.6
t = BEAR0 + .2
while t < BEAR1 - .2: stomp(t); t += .57
for k, n in enumerate(['E4','G4','B4','G4','E4','G4','B4','D5','B4']): pizz(K(6) + .1 + k*.22, D(n))
place(growl(.5), TOSS - .25, .1)
place(whoosh(.35), TOSS, .15); place(whoosh(.35), TOSS + .18, .13); place(bonk(700), TOSS + .7, .09); place(bonk(640), TOSS + .88, .08)
chomp(NOM); ding(NOM + .4)
bars(K(6), K(7) - .2, 1, 'E1')
# tomorrow: uh oh
place(sweep(700, 300, .6), K(7) + .1, .07); place(bell(D('E5'), .6), K(7) + .3, .08); place(bell(D('D#5'), .8), K(7) + .7, .08)
# the cache: digging, plop, cover, freezer
bars(K(8), K(9) - .3, 2, 'E1'); stabs(K(8), K(9) - .3, .04)
place(whoosh(.3), GRAB, .1)
t = DIGT
while t < DROPF: crunch(t, .14); t += .085
place(sweep(900, 180, .25), DROPF + .1, .12); place(bonk(260), DROPF + .3, .12)
t = COVER - .1
while t < COVER + .4: crunch(t, .12); t += .09
ding(COVER + .3); place(bell(D('B6'), .8), COVER + .45, .06)
# the reveal
place(riser(1.0), K(9) - 1.0, .16)
place(impact(), K(9), .45); place(b808(D('E1'), 1.2, glide=.6), K(9), .4)
bars(K(9), DUR - .2, 3, 'E1'); hook(K(9), DUR - .2, .1)
place(kick2(), K(9) + .35, .3); crunch(K(9) + .35, .2)
place(boing(), K(9) + 1.5, .12); shimmer(K(9) + 1.55)

mix = np.stack([L, R], 1)
mix[:int(SR*.01)] *= np.linspace(0,1,int(SR*.01))[:,None]
mix[-int(SR*.4):] *= np.linspace(1,0,int(SR*.4))[:,None]
mix = np.tanh(mix/np.max(np.abs(mix))*1.4)/np.tanh(1.4)*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "corgi.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
