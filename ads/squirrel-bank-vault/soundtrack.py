#!/usr/bin/env python3
"""Squirrel bank vault (blue jay hater): a punchier trap-style track for the fennec fox ad, version C (23.6 s): 808s, hi-hat rolls, a desert lead hook, drops on every fix. Made entirely in code, nothing sampled or licensed."""
import numpy as np, wave, sys

SR = 48000
import re, os
HTML = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "squirrel.html")).read()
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
place(wind(DUR, .5), 0, .05, pan=-.3)
for tb in (.3, 2.1, 15.6, 19.0, 30.0, 44.0, 52.0, 60.0):
    for k in range(3): place(chirp(3000 + k*300, 4200 - k*200, .06), tb + k*.09, .03, pan=-.5)
# the stash: a cozy groove
bars(0, K(1), 1, 'D1'); stabs(.0, K(1), .04)
# the theft: three swoops
for i in range(3):
    ts = K(1) + .1 + i*(E(1) + .4 - K(1))/3; flap(ts); place(whoosh(.4), ts + .2, .2); place(bonk(620 - i*80), ts + .45*(E(1)+.4-K(1))/3, .2)
place(buzz(), K(1) + .05, .08); bars(K(1), K(2), 2, 'D#1')
# the comment
notif(K(3) - .15)
place(sweep(900, 120, .5), K(3), .1); place(b808(D('D1'), 1.0, glide=.5), K(3) + .05, .4); place(impact(), K(3) + .05, .3)
place(sweep(500, 380, .2), K(3) + .5, .09); place(sweep(380, 250, .3), K(3) + .75, .09)          # "wah wah"
# so our squirrel... the vault
bars(K(4), K(5), 1, 'C1'); place(riser(1.2), K(5) - 1.2, .14)
place(impact(), K(5), .45); bars(K(5), K(6) + .4, 3); hook(K(5), K(6) + .4, .11); stabs(K(5), K(6) + .4); shimmer(K(5) + .1)
tt = np.arange(int(SR*.6))/SR; place(np.sin(2*np.pi*np.cumsum(1400*np.exp(-tt*3) + 200)/SR)*np.sin(np.pi*tt/.6), K(6) + .35, .08)     # rewind
# step 1: rebar clanks, the pour, the drill test
bars(K(6) + .6, K(10) - .3, 2, 'D1')
for k in range(8): clank(K(7) + .15 + k*.16, .07, 1500 + (k%3)*300)
place(noise_burst(1.5, lo=60, decay=.6), K(8), .25); place(sweep(90, 60, 1.4)*.6, K(8), .12)
place(whine(E(9) - K(9) - .1), K(9) + .1, .07, pan=.3)
for k, ts in enumerate([K(9)+1.15, K(9)+1.9, K(9)+2.6]): clank(ts, .3, 2200 - k*200)
notif(24.7)
# step 2: the door
place(riser(.4), K(10) - .4, .12); place(impact(), K(10), .3); bars(K(10), K(13) - .3, 2, 'D1'); stabs(K(10), K(13) - .3, .05)
for k in range(5): place(kick2(), K(11) + .15 + k*.38, .3); clank(K(11) + .15 + k*.38, .08, 900)
place(impact(), LN[11][0] + 4.0, .3); place(b808(D('D1')*.75, 1.2, glide=.3), LN[11][0] + 4.0, .35)
SW = 37.38
place(sweep(2000, 2600, .25), SW - .3, .05); place(whoosh(1.0), SW + .3, .25); slam(SW + 1.05, .4)
notif(37.3)
# step 3: wheel + bolts
place(riser(.4), K(13) - .4, .12); place(impact(), K(13), .3); bars(K(13), K(15) - .3, 2, 'D1'); hook(K(13), K(15) - .3, .06)
for k in range(14): place(noise_burst(.02, lo=1, decay=.004), K(14) + .05 + k*.07, .1, pan=.2)
BOLTS = 42.9
for k in range(12): place(kick2()[:int(SR*.08)], BOLTS + k*.025, .12); clank(BOLTS + k*.025, .03, 2400)
notif(45.3)
# step 4: time lock — ticking, a whirring set, access denied
place(riser(.4), K(15) - .4, .12); place(impact(), K(15), .3); bars(K(15), K(17) - .3, 1, 'C1')
for k in range(int((E(16) - K(16))/.5)): place(noise_burst(.012, lo=1, decay=.003), K(16) + k*.5, .12, pan=-.2 if k%2 else .2)
place(sweep(300, 1600, 1.1)*.5, 51.45, .06)
place(bell(D('C6'), .4), 54.7, .12); place(buzz(), 55.35, .12)
notif(55.3)
# step 5: relocker demo
place(riser(.4), K(17) - .4, .12); place(impact(), K(17), .3); bars(K(17), K(19) - .4, 2, 'C1'); stabs(K(17), K(19) - .4, .04)
place(whine(1.0, 1100), 61.45, .06); smash(62.45, .35); slam(63.75, .45)
# night: crickets, the drill, smash, slams
place(whoosh(.8), K(19) - .5, .15)
cricket(K(19) - .2, DUR - K(19))
for k in range(3): place(sweep(420, 380, .5)*np.sin(np.pi*np.arange(int(SR*.5))/int(SR*.5)), K(19) + .6 + k*.0, .04)             # owl-ish
bars(K(19) + .2, K(20), 1, 'C1')
place(whine(GL := 72.05 - K(20), 900), K(20) + .05, .1, pan=.2)
smash(72.05, .45); slam(73.35, .55); slam(73.6, .4)
place(sweep(800, 200, .8), 74.0, .06)
for ts in (K(21) + .9, K(22) + .4, K(22) + 1.4): mmf(ts)
bars(K(21), K(23) - .2, 1, 'D#1')
# the reply
notif(K(22) - .2); notif(K(23) - .2)
place(impact(), K(23), .4); bars(K(23), DUR - .2, 3); hook(K(23), DUR - .2, .11); place(b808(D('D1'), 1.2, glide=.6), K(23), .4)

mix = np.stack([L, R], 1)
mix[:int(SR*.01)] *= np.linspace(0,1,int(SR*.01))[:,None]
mix[-int(SR*.4):] *= np.linspace(1,0,int(SR*.4))[:,None]
mix = np.tanh(mix/np.max(np.abs(mix))*1.4)/np.tanh(1.4)*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "squirrel.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
