#!/usr/bin/env python3
"""Sea otter ad: a trap-style track with 808s, hi-hat rolls, a lead hook and drops on every fix, timed to the voiceover. Made entirely in code, nothing sampled or licensed. Pass "short" to build the short cut (story time 17.8 → 33.3 removed)."""
import numpy as np, wave, sys

SR = 48000
SHORT = 'short' in sys.argv
CA, CB = 17.8, 33.3
DUR = 38.0 - ((CB-CA) if SHORT else 0)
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
    if SHORT:
        if CA <= t < CB: return
        if t >= CB: t -= (CB - CA)
        elif t + len(sig)/SR > CA: sig = sig[:max(1,int((CA - t)*SR))]*np.linspace(1,0,max(1,int((CA - t)*SR)))**.3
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
def waves(d):
    n = int(SR*d); s = rng.uniform(-1,1,n)
    for w in (25, 25): s = np.convolve(s, np.ones(w)/w, 'same')
    t = np.arange(n)/SR; s *= (.55 + .45*np.sin(2*np.pi*.16*t)**2)
    return s/np.max(np.abs(s))*np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)
def splash(d=.9):
    n = int(SR*d); s = rng.uniform(-1,1,n); s = np.convolve(s, np.ones(4)/4, 'same')
    t = np.arange(n)/SR; return s*np.minimum(1,t/.004)*np.exp(-t/(d*.3))
def blub(f=300):
    t = np.arange(int(SR*.09))/SR; ff = f*(1 + 2.5*t/.09)
    return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.sin(np.pi*t/.09)
def dun(f=55, d=.45):
    t = np.arange(int(SR*d))/SR; return np.tanh(2*np.sin(2*np.pi*f*t))*np.minimum(1,t/.01)*np.exp(-t/(d*.6))
def snore(d=1.0):
    t = np.arange(int(SR*d))/SR; f = 90 + 20*np.sin(np.pi*t/d)
    s = np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)) + rng.uniform(-1,1,len(t))*.4
    return np.convolve(s, np.ones(20)/20, 'same')*np.sin(np.pi*t/d)**2
def rocksmash():
    b = bonk(240)*1.2; nb = noise_burst(.12, lo=3, decay=.02)*.8; b[:len(nb)] += nb; return b

# ── arrangement on the voiceover timing ──
place(waves(38.0), 0, .09, pan=-.2); place(waves(38.0)[::-1], 0, .06, pan=.3)
# the plane, the drop, the splash
place(prop_drone(1.6), 0.0, .16, pan=-.4); place(prop_drone(1.2)*.6, .35, .08, pan=.4)
for k in range(8): place(hat(.02), .05 + k*S*2, .05, pan=.3)
place(noise_burst(.08, lo=3, decay=.03), .55, .3); place(sweep(300, 120, .12, 'square')*.4, .56, .1)
place(sweep(2200, 500, .7), .75, .07); place(whoosh(.7), .75, .25)
SPL = 1.45
place(impact(), SPL, .45); place(splash(1.2), SPL, .5); place(b808(D('D1'), 1.1, glide=.8), SPL, .45)
for k, tb in enumerate((2.0, 2.2, 2.35, 2.6)): place(blub(260 + 60*k), tb, .12, pan=.2)
bars(SPL, 5.85, 3); hook(SPL, 5.85)
# junk splashes, the crate
for tl in (1.75, 2.05, 2.65, 2.0): place(splash(.4), tl, .14, pan=.3)
place(squeak2(), 2.75, .07); place(blub(180), 2.45, .1); place(blub(150), 2.6, .08)
# short little legs: frantic paddling; the shark fin circles in
place(buzz(), 2.92, .08)
for j in range(14): place(splash(.12), 3.0 + j*.2, .06, pan=(-1)**j*.3)
for k, td in enumerate((3.3, 3.95, 4.5, 4.95, 5.3, 5.55)): place(dun(55 if k%2==0 else 58), td, .3)
# flippers: one big kick, a leap, the drop
place(impact(), 5.85, .35); bars(5.85, 10.0, 3); hook(5.85, 10.0, .1); stabs(5.85, 10.0); shimmer(6.1); ding(7.1)
place(whoosh(.5), 6.3, .25); place(splash(.6), 7.42, .3); place(sweep(500, 1400, .25), 8.25, .05)
# the plane's story: coughs, nosedive, crash into the sea, "uh oh"
for tc in (3.6, 5.3):
    for k in range(3): place(sweep(160, 90, .09, 'square')*.5, tc + k*.13, .05, pan=.5)
place(sweep(1100, 240, 2.0)*np.linspace(.2,1,int(SR*2.0)), 7.85, .07, pan=-.2)
CR = 9.85
place(impact(), CR, .45); place(splash(1.6), CR, .35); place(b808(D('D1'), 1.4, glide=.4), CR, .3)
place(sweep(520, 330, .18), 10.0, .1); place(sweep(400, 250, .3), 10.23, .1)
# freezing water: thin and shivery, teeth chattering; the fur fix drops in
place(buzz(), 10.39, .08); bars(10.39, 12.8, 1, 'D#1'); place(riser(.35), 12.5, .14)
for j in range(10): place(noise_burst(.04, lo=3, decay=.015), 10.6 + j*.21, .05, pan=.4)
place(impact(), 12.9, .35); bars(12.9, 17.8, 3); hook(12.9, 17.8, .11); stabs(12.9, 17.8); shimmer(13.4); ding(15.0)
# dinner locked in shells → rock smash
place(buzz(), 18.08, .08); bars(18.08, 21.1, 1, 'D#1'); place(riser(.3), 20.85, .14)
place(bonk(700), 19.7, .08); place(bonk(760), 20.1, .06)
place(impact(), 21.2, .35); bars(21.2, 25.6, 3); hook(21.2, 25.6, .1); stabs(21.2, 25.6)
for ts in (22.4, 22.85): place(rocksmash(), ts, .3)
place(rocksmash(), 23.3, .35); place(bell(D('A6'), .6), 23.35, .1); ding(23.8)
# asleep and drifting: sleepy groove, snores; the seaweed fix
place(buzz(), 25.9, .07); bars(25.9, 29.4, 1, 'C1')
for k in range(3): place(snore(1.0), 26.4 + k*1.0, .1, pan=.1)
place(riser(.4), 29.15, .14)
place(impact(), 29.54, .35); bars(29.54, 33.2, 3); hook(29.54, 33.2, .1); stabs(29.54, 33.2); shimmer(30.2); ding(31.0)
# the reveal: build, then the hook comes back big; the crate bursts; the parachute
place(riser(1.2), 33.8, .16)
place(impact(), 35.02, .45); bars(35.02, 37.9, 3); hook(35.02, 37.9, .12); stabs(35.02, 37.9, .07)
place(noise_burst(.15, lo=10, decay=.05), 35.05, .25); place(sweep(400, 1600, .25), 35.05, .08)
for j, n in enumerate(['A5','C#6','E6']): place(bell(D(n), .8), 35.3 + j*.08, .08)
place(impact(), 36.67, .3); shimmer(36.7)

mix = np.stack([L, R], 1)
mix[:int(SR*.01)] *= np.linspace(0,1,int(SR*.01))[:,None]
mix[-int(SR*.4):] *= np.linspace(1,0,int(SR*.4))[:,None]
mix = np.tanh(mix/np.max(np.abs(mix))*1.4)/np.tanh(1.4)*0.89
out = [a for a in sys.argv[1:] if a.endswith('.wav')]; out = out[0] if out else ("otterB.wav" if SHORT else "otterA.wav")
with wave.open(out,'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix*32767).astype('<i2').tobytes())
print("wrote", out, DUR)
