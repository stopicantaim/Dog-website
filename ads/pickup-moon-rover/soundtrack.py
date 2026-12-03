#!/usr/bin/env python3
"""Moon rover ad: a trap-style track with 808s, hi-hat rolls, a lead hook and drops on every fix, timed to the voiceover. Made entirely in code, nothing sampled or licensed."""
import numpy as np, wave, sys

SR = 48000
DUR = 39.7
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
def rumble(d, amt=1.0):
    n = int(SR*d); s = rng.uniform(-1,1,n)
    for w in (60, 60, 30): s = np.convolve(s, np.ones(w)/w, 'same')
    t = np.arange(n)/SR; s = s/np.max(np.abs(s))*(1 + .25*np.sin(2*np.pi*13*t))
    return s*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.3)*amt
def cough():
    return noise_burst(.18, lo=25, decay=.07)*1.6 + sweep(110, 60, .18, 'square')*.3
def static(d):
    n = int(SR*d); s = rng.uniform(-1,1,n); s = s - np.roll(s,1)*.5
    g = (np.sin(2*np.pi*np.arange(n)/SR*3.1) > -.2)*.7 + .3
    return s*g*np.minimum(1,np.arange(n)/SR/.05)*np.minimum(1,(n-np.arange(n))/SR/.1)
def vrrm(d):
    t = np.arange(int(SR*d))/SR; f = 70 + 25*np.sin(2*np.pi*1.3*t) + 10*np.sin(2*np.pi*7*t)
    ph = 2*np.pi*np.cumsum(f)/SR; s = np.tanh(2*(np.sin(ph) + .5*np.sin(2*ph) + .3*np.sin(3*ph)))
    return s*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.3)
def slowboing(f=150, d=.9):
    t = np.arange(int(SR*d))/SR; ff = f + 80*np.sin(2*np.pi*5*t)*np.exp(-t*3)
    return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t*3.5)

# ── arrangement on the voiceover timing ──
place(wind(DUR, .5), 0, .05, pan=-.3)                                           # a low hum of empty space
# the rocket, the drop, the slam, the floaty bounce
place(rumble(1.7), 0.0, .3, pan=-.4); place(rumble(1.4)*.6, .3, .15, pan=.4)
for k in range(8): place(hat(.02), .05 + k*S*2, .05, pan=.3)
place(noise_burst(.08, lo=3, decay=.03), .55, .3); place(sweep(300, 120, .12, 'square')*.4, .56, .1)
place(sweep(2200, 500, .7), .75, .07); place(whoosh(.7), .75, .25)
SL = 1.45
place(impact(), SL, .55); place(b808(D('D1'), 1.1, glide=.8), SL, .5); place(noise_burst(.4, lo=20, decay=.12), SL, .35)
place(slowboing(140, 1.2), SL+.2, .25); place(slowboing(220, .5), SL+1.35, .12)
bars(SL, 6.5, 3); hook(SL, 6.5)
# junk floats down and bounces; the crate thuds
place(kick2(), 2.0, .35); place(bonk(300), 2.0, .12)
for tl, f in ((2.2, 200), (2.45, 260), (2.7, 170), (2.95, 320)): place(slowboing(f, .7), tl, .1, pan=.3)
# frozen tyres: crackles; the fix drops in
place(buzz(), 3.2, .08)
for j in range(10): place(noise_burst(.03, lo=2, decay=.008), 3.6 + j*.2, .06, pan=(-1)**j*.3)
place(impact(), 6.59, .35); bars(6.59, 10.6, 3); hook(6.59, 10.6, .1); stabs(6.59, 10.6); shimmer(6.75); ding(7.6)
# the rocket's story: coughs, nosedive, crash, the truck's "uh oh"
place(sweep(1100, 240, 2.1)*np.linspace(.2,1,int(SR*2.1)), 6.9, .07, pan=-.2)
CR = 9.0
place(impact(), CR, .5); place(noise_burst(1.4, lo=30, decay=.5), CR, .35); place(b808(D('D1'), 1.4, glide=.4), CR, .35)
place(sweep(520, 330, .18), 9.15, .1); place(sweep(400, 250, .3), 9.38, .1)
# no air: the engine coughs and dies
place(buzz(), 10.86, .08); bars(10.86, 14.3, 1, 'D#1')
for k in range(5): place(cough(), 10.9 + k*.42, .22 - k*.03, pan=-.3)
place(sweep(140, 35, 1.0, 'square')*np.linspace(1,0,int(SR*1.0)), 12.6, .08)
place(riser(.4), 14.0, .14)
# batteries + solar wings: power-up
place(impact(), 14.44, .35); bars(14.44, 19.3, 3); hook(14.44, 19.3, .11); stabs(14.44, 19.3)
place(sweep(200, 1400, .5), 14.55, .06); ding(15.0); shimmer(16.4); ding(17.2)
# stuck in the dust: wheels spin
place(buzz(), 19.44, .08); bars(19.44, 23.2, 1, 'C1'); place(vrrm(2.6), 20.6, .12, pan=.1)
place(riser(.45), 22.9, .14)
place(impact(), 23.35, .35); bars(23.35, 27.2, 3); hook(23.35, 27.2, .1); stabs(23.35, 27.2); shimmer(23.6); ding(25.0)
place(vrrm(1.8)*.7, 25.0, .07)
# 240,000 miles: radio static, no signal
place(buzz(), 27.36, .08); bars(27.36, 30.9, 1, 'C1'); place(static(3.0), 27.6, .035, pan=.3)
place(riser(.5), 30.5, .15)
# dish pops up: calling home
place(impact(), 30.99, .35); bars(30.99, 34.9, 3); hook(30.99, 34.9, .1); stabs(30.99, 34.9); place(slowboing(300, .4), 31.15, .1)
for k in range(5): place(bell(D('E7'), .4), 32.0 + k*.6, .07, pan=.3); place(bell(D('B6'), .4), 32.15 + k*.6, .05, pan=.3)
# the reveal: build, then the hook comes back big; the crate bursts
place(riser(1.3), 35.1, .16)
place(impact(), 36.4, .45); bars(36.4, 39.5, 3); hook(36.4, 39.5, .12); stabs(36.4, 39.5, .07)
place(noise_burst(.15, lo=10, decay=.05), 36.5, .25); place(sweep(400, 1600, .25), 36.5, .08)
for j, n in enumerate(['A5','C#6','E6']): place(bell(D(n), .8), 36.75 + j*.08, .08)
place(impact(), 38.26, .35); shimmer(38.3)

mix = np.stack([L, R], 1)
mix[:int(SR*.01)] *= np.linspace(0,1,int(SR*.01))[:,None]
mix[-int(SR*.4):] *= np.linspace(1,0,int(SR*.4))[:,None]
mix = np.tanh(mix/np.max(np.abs(mix))*1.4)/np.tanh(1.4)*0.89
out = sys.argv[1] if len(sys.argv) > 1 else "rover.wav"
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out)
