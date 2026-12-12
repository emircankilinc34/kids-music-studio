"""Tamtam's Rainy Day Band - fully code-synthesized arrangement (no samples, no external tools)."""
import numpy as np, json, wave, sys
SR = 44100
BPM = 112
BEAT = 60.0 / BPM
BAR = 4 * BEAT
T0 = 0.4  # lead-in silence
NBARS = 60
TOTAL = T0 + NBARS * BAR + 3.0
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

def t_of(bar, beat=0.0):
    return T0 + bar * BAR + beat * BEAT

NOTE = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def freq(n):
    name, octv = n[:-1], int(n[-1])
    midi = 12 * (octv + 1) + NOTE[name]
    return 440.0 * 2 ** ((midi - 69) / 12)

tracks = {k: np.zeros(N) for k in ['lead','uke','bass','kick','brush','pots','claps','rain','bell','shaker']}

def add(track, start_s, sig):
    i = int(start_s * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    tracks[track][i:j] += sig[:j - i]

def onepole_lp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    # vectorised-ish via lfilter replacement (small loops ok for short signals)
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y

# ---------- instruments ----------
def lead_note(f, dur, vel=1.0):
    n = int((dur + 0.08) * SR); t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.15) / 0.2, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.12 * np.sin(3 * ph) + 0.05 * np.sin(5 * ph) + 0.18 * np.sin(2 * ph)
    env = np.minimum(1, t / 0.03) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.03))
    env *= 0.85 + 0.15 * np.exp(-t / 0.25)
    return 0.22 * vel * s * env

def pluck(f, dur=1.2, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for h in range(1, 9):
        if f * h > 9000: break
        s += (1.0 / h ** 1.1) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.2 + 1.6 * h))
    s *= np.minimum(1, t / 0.003)
    return 0.07 * vel * s

def bass_note(f, dur, vel=1.0):
    n = int((dur + 0.1) * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t / 0.9) * np.where(t < dur, 1, np.exp(-(t - dur) / 0.05))
    return 0.28 * vel * s * env

def kick(vel=1.0):  # box drum / cajon-ish
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 55 + 70 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    s += 0.25 * rng.standard_normal(n) * np.exp(-t / 0.015)
    return 0.5 * vel * s

def brush(vel=1.0):
    n = int(0.25 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    s = s - onepole_lp(s, 900)  # high-pass-ish
    return 0.10 * vel * s * np.exp(-t / 0.08) * np.minimum(1, t / 0.01)

def pot(f=820, vel=1.0):
    n = int(0.4 * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in [(1, 1, .12), (2.71, .5, .07), (4.16, .3, .04), (5.43, .2, .03)])
    return 0.07 * vel * s * np.minimum(1, t / 0.001)

def clap(vel=1.0):
    n = int(0.2 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    s = s - onepole_lp(s, 700)
    env = np.zeros(n)
    for off in (0, 0.009, 0.018):
        tt = t - off
        env += np.where(tt >= 0, np.exp(-np.clip(tt, 0, None) / 0.012), 0) * 0.6
    env += np.exp(-t / 0.06) * 0.5
    return 0.16 * vel * s * env

def shaker(vel=1.0):
    n = int(0.12 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); s = s - onepole_lp(s, 3000)
    return 0.05 * vel * s * np.sin(np.pi * np.clip(t / 0.12, 0, 1)) ** 2

def bell(f, dur=1.6, vel=1.0):  # glockenspiel-ish
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in [(1, 1, .9), (2.76, .35, .35), (5.40, .15, .15), (8.93, .06, .08)])
    return 0.16 * vel * s * np.minimum(1, t / 0.002)

# ---------- harmony ----------
CH = {'G': ['G3', 'D4', 'G4', 'B4'], 'C': ['C4', 'E4', 'G4', 'C5'], 'D': ['D4', 'F#4', 'A4', 'D5'], 'Em': ['E4', 'G4', 'B4', 'E5']}
ROOT = {'G': 'G2', 'C': 'C3', 'D': 'D3', 'Em': 'E2'}
VERSE_CH = ['G', 'C', 'G', 'D', 'G', 'C', 'D', 'G']
CHORUS_CH = ['G', 'C', 'D', 'Em', 'C', 'G', 'D', 'G']

def strum(bar, chord, vel=1.0, pattern='full'):
    pat = [(0, 1, 1.0), (1, 1, .7), (1.5, -1, .55), (2.5, -1, .55), (3, 1, .75), (3.5, -1, .5)] if pattern == 'full' else [(0, 1, .9), (2, 1, .7)]
    for beat, direction, v in pat:
        notes = CH[chord] if direction > 0 else CH[chord][::-1]
        for k, nt in enumerate(notes):
            add('uke', t_of(bar, beat) + k * 0.011, pluck(freq(nt), 1.1, vel * v))

def bassline(bar, chord, vel=1.0):
    r = freq(ROOT[chord])
    add('bass', t_of(bar, 0), bass_note(r, BEAT * 1.6, vel))
    add('bass', t_of(bar, 2), bass_note(r * 1.5, BEAT * 0.9, vel * .8))
    add('bass', t_of(bar, 3), bass_note(r, BEAT * 0.9, vel * .8))

def groove(bar, vel=1.0, pots=False):
    add('kick', t_of(bar, 0), kick(vel)); add('kick', t_of(bar, 2), kick(vel * .85))
    add('brush', t_of(bar, 1), brush(vel)); add('brush', t_of(bar, 3), brush(vel))
    for b in (0.5, 1.5, 2.5, 3.5): add('shaker', t_of(bar, b), shaker(vel))
    if pots:
        add('pots', t_of(bar, 1.5), pot(820, vel)); add('pots', t_of(bar, 3.5), pot(1040, vel * .8))

def melody(bar0, notes, vel=1.0):
    pos = 0.0
    for n, d in notes:
        if n != 'r':
            add('lead', t_of(bar0, pos), lead_note(freq(n), d * BEAT * 0.92, vel))
        pos += d
    return pos

VERSE_MEL = [
    [('D4', .5), ('D4', .5), ('G4', .5), ('G4', .5), ('A4', .5), ('B4', .5), ('A4', 1), ('G4', .5), ('E4', .5), ('G4', 2), ('r', 1)],
    [('D4', .5), ('D4', .5), ('G4', .5), ('G4', .5), ('A4', .5), ('B4', .5), ('D5', 1), ('C5', .5), ('B4', .5), ('A4', 2), ('r', 1)],
    [('B4', .5), ('B4', .5), ('B4', .5), ('A4', .5), ('G4', .5), ('A4', .5), ('B4', 1), ('C5', .5), ('B4', .5), ('A4', 1), ('G4', 1), ('E4', 1)],
    [('D4', .5), ('E4', .5), ('F#4', .5), ('G4', .5), ('A4', 1), ('B4', .5), ('A4', .5), ('G4', 3), ('r', 1)],
]
CHORUS_MEL = [
    [('B4', .5), ('B4', .5), ('A4', .5), ('G4', .5), ('D5', 1), ('D5', 1), ('E5', 2), ('r', 2)],
    [('A4', .5), ('A4', .5), ('B4', .5), ('A4', .5), ('F#4', 1), ('A4', 1), ('G4', 1), ('G4', 1), ('G4', 2)],
    [('E5', .5), ('E5', .5), ('D5', .5), ('C5', .5), ('C5', 1), ('B4', 1), ('B4', 2), ('r', 2)],
    [('A4', .5), ('A4', .5), ('A4', .5), ('B4', .5), ('C5', .5), ('C5', .5), ('B4', .5), ('A4', .5), ('A4', 1), ('G4', 3)],
]
for m in VERSE_MEL + CHORUS_MEL:
    assert abs(sum(d for _, d in m) - 8) < 1e-9, m

def section_verse(b0, full=True):
    for i, ch in enumerate(VERSE_CH):
        strum(b0 + i, ch, .8 if full else .6, 'full' if full else 'soft')
        if full: bassline(b0 + i, ch, .8)
    for li, m in enumerate(VERSE_MEL):
        melody(b0 + 2 * li, m, .85)

def section_chorus(b0, vel=1.0):
    for i, ch in enumerate(CHORUS_CH):
        strum(b0 + i, ch, vel); bassline(b0 + i, ch, vel); groove(b0 + i, vel, pots=True)
    for li, m in enumerate(CHORUS_MEL):
        melody(b0 + 2 * li, m, vel)
    # claps in the gaps: after "tap tap tap" and on "clap clap clap"
    for b in (2, 3): add('claps', t_of(b0 + 1, b), clap(vel))
    for b in (0, 1, 2): add('claps', t_of(b0 + 3, b), clap(vel))
    for b in (2, 3): add('claps', t_of(b0 + 5, b), clap(vel * .8))

events = []  # visual sync events
def ev(evkind, bar, beat=0.0, **kw):
    events.append(dict(ev=evkind, t=round(t_of(bar, beat), 4), **kw))

# ---- Arrangement ----
# rain ambience over intro + verse 1, fading as song warms up
rn = rng.standard_normal(N)
rn = onepole_lp(rn, 2500) - onepole_lp(rn, 300) if False else rn
ts = np.arange(N) / SR
rain_env = np.clip(1 - (ts - t_of(6)) / (t_of(10) - t_of(6)), 0, 1) * np.minimum(1, ts / 1.0)
rain_env = np.maximum(rain_env, 0.25 * ((ts > t_of(10)) & (ts < t_of(50))))  # quiet rain until final chorus
rain_env *= np.clip(1 - (ts - t_of(50)) / (4 * BAR), 0, 1)
# cheap filtered noise: moving average
k = 24; rn = np.convolve(rn, np.ones(k) / k, mode='same')
tracks['rain'] = 0.035 * rn * rain_env

# Intro bell motif "Bay Bell" 1-5-6-3' in G: G4 D5 E5 B5, quarter quarter half half
pos = 0
for n, d in [('G4', 1), ('D5', 1), ('E5', 2), ('B5', 2)]:
    add('bell', t_of(0, pos), bell(freq(n), 2.0)); ev('bell', 0, pos, note=n); pos += d

# Verse 1 (bars 2-9): soft uke, no drums until the BOOM (bar 6)
for i, ch in enumerate(VERSE_CH):
    strum(2 + i, ch, .55 if i < 4 else .8, 'soft' if i < 4 else 'full')
    if i >= 5: bassline(2 + i, ch, .7)
for li, m in enumerate(VERSE_MEL):
    melody(2 + 2 * li, m, .8)
add('kick', t_of(6, 2.5), kick(1.0)); ev('boom', 6, 2.5)   # "tapped a box - BOOM!"
add('kick', t_of(7, 0), kick(.8)); ev('boom', 7, 0)
for b in (8, 9): groove(b, .7)

section_chorus(10)
ev('item', 14, 0, item='spoons'); ev('item', 14, 1, item='boxes'); ev('item', 14, 2, item='pots'); ev('item', 15, 0, item='pans')

section_verse(18)
for b in range(18, 26): groove(b, .65)
for b in (18, 19):  # Kiko's paper bag: shaker accents
    for bt in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5): add('shaker', t_of(b, bt), shaker(1.4))
for b in (20, 21):  # Zippi's paper horn toots (lead blips)
    for bt in (2.5, 3): add('lead', t_of(b, bt), lead_note(freq('D5'), .2, .6))

section_chorus(26)
ev('item', 30, 0, item='spoons'); ev('item', 30, 1, item='boxes'); ev('item', 30, 2, item='pots'); ev('item', 31, 0, item='pans')

# Bridge 34-41
for bt in (0, 1, 2):
    add('kick', t_of(34, bt), kick(1.15)); ev('boom', 34, bt)
ev('flicker', 35, 0)
for bt in (0, 1, 2): add('kick', t_of(35, bt), kick(.25))
melody(36, [('E5', .5), ('D5', .5), ('B4', 1), ('A4', 2), ('r', 4)], .55)   # Fenna, soft
for i, ch in enumerate(['C', 'C', 'G', 'G']):
    strum(36 + i, ch, .4, 'soft')
melody(38, [('G4', .5), ('A4', .5), ('B4', 1), ('D5', 1), ('B4', 1), ('A4', 2), ('r', 2)], .7)
for b in (40,):
    for bt in (0, 1, 2, 2.5): add('pots', t_of(b, bt), pot(900, .35))
for bt in (0, 1, 2, 2.5): add('claps', t_of(41, bt), clap(.9))
for i, ch in enumerate(['D', 'D']):
    strum(40 + i, ch, .5 + .2 * i, 'soft')

# Play-along 42-49: Tamtam calls, kids answer in the gaps
calls = [(42, [0, 1, 2, 2.5, 3], 'tap'), (44, [0, 1, 2, 2.5, 3], 'clappat'), (46, [0, 2], 'slow')]
for bar, beats, kind in calls:
    for j, bt in enumerate(beats):
        if kind == 'clappat' and j in (0, 2, 3):
            add('claps', t_of(bar, bt), clap(1.0))
        else:
            add('kick', t_of(bar, bt), kick(.8))
        ev('call', bar, bt, kind=kind, idx=j)
    for bt in (0, 1, 2, 3):
        add('shaker', t_of(bar + 1, bt), shaker(.5))  # quiet count while kids copy
    ev('yourturn', bar + 1, 0, kind=kind)
for i, ch in enumerate(['C', 'D']):
    strum(48 + i, ch, .7 + .2 * i); bassline(48 + i, ch, .8); groove(48 + i, .6 + .3 * i)

# Final chorus 50-57
section_chorus(50, 1.0)
ev('item', 54, 0, item='spoons'); ev('item', 54, 1, item='boxes'); ev('item', 54, 2, item='pots'); ev('item', 55, 0, item='pans')
ev('rainbow', 52, 0)

# Outro 58-59: final G chord + bell
for k2, nt in enumerate(CH['G']):
    add('uke', t_of(58, 0) + k2 * 0.02, pluck(freq(nt), 2.5, .9))
add('bass', t_of(58, 0), bass_note(freq('G2'), 2.0, .8))
add('kick', t_of(58, 0), kick(.8))
pos = 0
for n, d in [('G4', 1), ('D5', 1), ('E5', 2), ('B5', 2)]:
    add('bell', t_of(58, 1 + pos), bell(freq(n), 2.2, .9)); ev('bell', 58, 1 + pos, note=n); pos += d

# ---------- mix ----------
gains = dict(lead=1.0, uke=0.9, bass=0.75, kick=0.8, brush=0.6, pots=0.7, claps=0.7, rain=1.0, bell=0.9, shaker=0.7)
pans = dict(lead=0.0, uke=-0.25, bass=0.0, kick=0.0, brush=0.2, pots=0.35, claps=-0.1, rain=0.0, bell=0.15, shaker=0.3)
L = np.zeros(N); R = np.zeros(N)
for k3, x in tracks.items():
    p = pans[k3]; g = gains[k3]
    L += x * g * np.sqrt((1 - p) / 2) * 1.414; R += x * g * np.sqrt((1 + p) / 2) * 1.414
# simple room: a couple of short delays
for d, a in ((0.031, .12), (0.047, .09), (0.083, .06)):
    s = int(d * SR)
    L[s:] += a * R[:-s]; R[s:] += a * L[:-s]
peak = max(np.abs(L).max(), np.abs(R).max())
L /= peak * 1.12; R /= peak * 1.12
st = np.stack([L, R], 1)
pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
with wave.open('/tmp/pilotout/music_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

# timeline for the renderer
lyr = []
def line(bar, bars, text, who=None):
    lyr.append(dict(start=round(t_of(bar), 4), end=round(t_of(bar + bars) - 0.05, 4), text=text, who=who))
V1 = ["Drip-drop on the window, grey clouds across the sky,", "“No beach band today,” said Bramble with a sigh.",
      "Then Tamtam tapped a box — BOOM! — and grinned from ear to ear:", "“We don't need the sunshine, the music's right here!”"]
CHO = ["Pitter, patter, tap tap tap,", "Make a rainy day band, clap clap clap!", "Spoons and boxes, pots and pans,", "Everybody join the rainy day band!"]
V2 = ["Kiko shook a paper bag — shh-shh, shh-shh, shh!", "Zippi blew a paper horn — toot-toot! — in a rush,",
      "Bramble strummed his ukulele, slow and warm and kind,", "And every little sound fit in, one beat at a time."]
for i, s in enumerate(V1): line(2 + 2 * i, 2, s)
for i, s in enumerate(CHO): line(10 + 2 * i, 2, s)
for i, s in enumerate(V2): line(18 + 2 * i, 2, s)
for i, s in enumerate(CHO): line(26 + 2 * i, 2, s)
line(34, 2, "BOOM! BOOM! BOOM!", 'Tamtam'); line(36, 2, "“Too loud for me, please.”", 'Fenna')
line(38, 2, "“Then let's play soft… like a breeze.”", 'Tamtam'); line(40, 2, "Soft, soft, tap tap…  LOUD, clap clap!")
line(42, 1, "Copy me!  tap – tap – tap-tap-tap", 'Tamtam'); line(43, 1, "Your turn!")
line(44, 1, "clap – pat – clap-clap-pat", 'Tamtam'); line(45, 1, "Your turn!")
line(46, 1, "slow… tap… slow… tap", 'Tamtam'); line(47, 1, "Your turn!")
line(48, 2, "Everybody, one more time!")
for i, s in enumerate(CHO): line(50 + 2 * i, 2, s)
line(58, 2, "“Look! The rain stopped… to listen!”", 'All')
sections = dict(intro=(t_of(0), t_of(2)), verse1=(t_of(2), t_of(10)), chorus1=(t_of(10), t_of(18)), verse2=(t_of(18), t_of(26)),
                chorus2=(t_of(26), t_of(34)), bridge=(t_of(34), t_of(42)), playalong=(t_of(42), t_of(50)), final=(t_of(50), t_of(58)),
                outro=(t_of(58), TOTAL))
json.dump(dict(bpm=BPM, beat=BEAT, bar=BAR, t0=T0, total=TOTAL, lyrics=lyr, events=events, sections=sections),
          open('/tmp/pilotout/timeline.json', 'w'), indent=1)
print('ok', TOTAL, len(events))
