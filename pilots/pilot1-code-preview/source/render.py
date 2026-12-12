"""Renders 'Tamtam's Rainy Day Band' pilot preview as vector 2D animation (skia), synced to timeline.json."""
import skia, json, math, sys, subprocess, numpy as np
W, H, FPS = 1920, 1080, 24
TL = json.load(open('/tmp/pilotout/timeline.json'))
BEAT, BAR, T0, TOTAL = TL['beat'], TL['bar'], TL['t0'], TL['total']
SEC = TL['sections']
def tb(bar, beat=0.0): return T0 + bar * BAR + beat * BEAT

def C(h, a=1.0):
    h = h.lstrip('#'); return skia.Color4f(int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def mix(h1, h2, k, a=1.0):
    c1, c2 = C(h1), C(h2)
    return skia.Color4f(c1.fR + (c2.fR - c1.fR) * k, c1.fG + (c2.fG - c1.fG) * k, c1.fB + (c2.fB - c1.fB) * k, a)
def P(color, stroke=None, cap=True, blur=None):
    p = skia.Paint(AntiAlias=True, Color4f=color if isinstance(color, skia.Color4f) else C(color))
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def oval(c, cx, cy, rx, ry, paint): c.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), paint)
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

NAVY, CREAM, TEAL = '#1E2A44', '#FFF8E1', '#26A69A'
TF = skia.Typeface.MakeFromFile('/tmp/fonts/Nunito.ttf')
def weight(w):
    tag = (ord('w') << 24) | (ord('g') << 16) | (ord('h') << 8) | ord('t')
    Co = skia.FontArguments.VariationPosition.Coordinate
    pos = skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([Co(tag, float(w))]))
    fa = skia.FontArguments(); fa.setVariationDesignPosition(pos); return TF.makeClone(fa)
TF_B = skia.Typeface.MakeFromFile('/tmp/fonts/Nunito-850.ttf'); TF_M = skia.Typeface.MakeFromFile('/tmp/fonts/Nunito-650.ttf')

# ---------------- events ----------------
EV = TL['events']
taps = [e['t'] for e in EV if e['ev'] in ('boom',) or (e['ev'] == 'call' and e.get('kind') != 'clappat')]
claps_t = [e['t'] for e in EV if e['ev'] == 'call' and e.get('kind') == 'clappat']
for name in ('chorus1', 'chorus2', 'final'):
    a, b = SEC[name]; bar0 = round((a - T0) / BAR)
    for bb in range(8): taps += [tb(bar0 + bb, 0), tb(bar0 + bb, 2)]
for bb in list(range(8, 10)) + list(range(18, 26)) + [48, 49]: taps += [tb(bb, 0), tb(bb, 2)]
taps.sort()
def pulse(t, times, decay=0.13):
    v = 0.0
    for e in times:
        if e > t + 0.06: break
        d = t - e
        if d < -0.06: continue
        v = max(v, math.exp(-d / decay) if d >= 0 else (1 + d / 0.06))
    return v
def in_sec(t, name): a, b = SEC[name]; return a <= t < b
def lyric_at(t):
    for L in TL['lyrics']:
        if L['start'] <= t < L['end']: return L
    return None
items = [e for e in EV if e['ev'] == 'item']
bells = [e['t'] for e in EV if e['ev'] == 'bell']

# ---------------- characters (each drawn at height=1 local units, feet at origin, y up = negative) ----------------
def eye(c, x, y, rw, rh, blink=0.0, look=(0, 0)):
    rh2 = rh * (1 - 0.92 * blink)
    oval(c, x, y, rw, rh2, P(NAVY))
    if blink < 0.6:
        c.drawCircle(x + rw * 0.35 + look[0] * rw * .2, y - rh2 * 0.35, rw * 0.32, P('#FFFFFF'))
        c.drawCircle(x - rw * 0.25 + look[0] * rw * .2, y + rh2 * 0.3, rw * 0.14, P('#FFFFFF'))
def blink_at(t, seed):
    ph = (t + seed * 1.37) % 3.9
    return 1.0 if ph < 0.12 else 0.0
def mouth(c, x, y, w, kind, open_=0.0, col='#5D2E3A'):
    if kind == 'sad':
        p = skia.Path(); p.moveTo(x - w, y + w * .25); p.quadTo(x, y - w * .35, x + w, y + w * .25); c.drawPath(p, P(col, w * .28))
    elif open_ > 0.08:
        oval(c, x, y + w * .1, w * .55, w * (.2 + .45 * open_), P(col)); oval(c, x, y + w * (.25 + .3 * open_), w * .3, w * .15 * open_, P('#F48FB1'))
    else:
        p = skia.Path(); p.moveTo(x - w, y - w * .1); p.quadTo(x, y + w * .55, x + w, y - w * .1); c.drawPath(p, P(col, w * .28))

def tamtam(c, t, mood='happy', sing=0.0, tap=0.0, bounce=0.0, arm_target='belly'):
    body, belly, dk = '#FF8A65', '#FFF3E0', '#E8704D'
    c.save(); c.translate(0, -bounce * 0.04)
    for sx in (-1, 1): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx * 0.19 - 0.08, -0.16, 0.16, 0.17), .07, .07), P(dk))
    sq = 1 + 0.03 * tap
    oval(c, 0, -0.38, 0.37 * sq, 0.34 / sq, P(body)); oval(c, 0, -0.38, 0.37 * sq, 0.34 / sq, P(dk, 0.012))
    r = 0.21 * (1 + 0.04 * tap)
    c.drawCircle(0, -0.36, r, P(belly)); c.drawCircle(0, -0.36, r, P('#E0CDB0', 0.01))
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        c.drawCircle(0.18 * math.cos(a) * (r / .21), -0.36 + 0.18 * math.sin(a) * (r / .21), 0.019, P(TEAL))
    # arms: rest pose vs tapping down (towards belly or box)
    for sx in (-1, 1):
        base = (sx * 0.31, -0.55)
        ang = math.radians(sx * (35 - 55 * tap)) if arm_target == 'belly' else math.radians(sx * (20 - 10 * tap))
        if arm_target == 'belly':
            hx, hy = sx * (0.30 - 0.17 * tap), -0.42 + 0.06 * tap
        elif arm_target == 'box':
            hx, hy = sx * (0.36 - 0.02 * tap), -0.30 + 0.12 * tap
        else:  # wave
            hx, hy = sx * 0.45, -0.85 - 0.05 * math.sin(t * 8 + sx)
        p = skia.Path(); p.moveTo(*base); p.quadTo(sx * 0.42, (base[1] + hy) / 2, hx, hy); c.drawPath(p, P(body, 0.11)); c.drawCircle(hx, hy, 0.065, P(body))
    # bandana
    p = skia.Path(); p.moveTo(-0.22, -0.62); p.lineTo(0.22, -0.62); p.lineTo(0.0, -0.50); p.close(); c.drawPath(p, P(TEAL))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.23, -0.66, 0.23, -0.6), .03, .03), P('#1E8C82'))
    # head
    for sx in (-1, 1): c.drawCircle(sx * 0.19, -0.99, 0.055, P(body)); c.drawCircle(sx * 0.19, -0.99, 0.03, P('#F48FB1'))
    oval(c, 0, -0.82, 0.27, 0.21, P(body))
    oval(c, 0, -0.72, 0.25, 0.15, P('#FFAB91'))
    for sx in (-1, 1): oval(c, sx * 0.075, -0.76, 0.022, 0.016, P('#A0503A'))
    for sx in (-1, 1): c.drawCircle(sx * 0.2, -0.7, 0.045, P(C('#F48FB1', .55)))
    bl = blink_at(t, 1)
    for sx in (-1, 1): eye(c, sx * 0.1, -0.9, 0.037, 0.048, bl)
    if mood == 'sad':
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(sx * 0.15, -0.97); p.lineTo(sx * 0.05, -0.955); c.drawPath(p, P(dk, 0.014))
    mouth(c, 0, -0.655, 0.07, 'sad' if mood == 'sad' else 'smile', sing)
    c.restore()

def kiko(c, t, mood='happy', sing=0.0, bounce=0.0, tint=None, shake=0.0, uncurl=0.0):
    base = '#7CB342'; belly = '#DCEDC8'
    if tint: base = tint
    dk = '#558B2F' if not tint else tint
    c.save(); c.translate(0, -bounce * 0.05)
    # spiral tail
    p = skia.Path(); cx, cy = 0.28, -0.28
    n = 60; turns = 1.8 - 1.0 * uncurl
    for i in range(n + 1):
        u = i / n; ang = -math.pi * 0.6 + u * turns * 2 * math.pi
        rad = 0.2 * (1 - u * 0.85) + 0.15 * uncurl * u
        x, y = cx + rad * math.cos(ang) * 0.9 + 0.05, cy - 0.05 + rad * math.sin(ang)
        (p.moveTo if i == 0 else p.lineTo)(x, y)
    c.drawPath(p, P(base, 0.07)); c.drawPath(p, P(dk, 0.012))
    for sx in (-1, 1): oval(c, sx * 0.1, -0.05, 0.07, 0.05, P(dk))
    oval(c, 0, -0.36, 0.22, 0.28, P(base)); oval(c, 0, -0.33, 0.14, 0.2, P(belly))
    # arms holding paper bag
    bagx = 0.0 + 0.03 * math.sin(t * 40) * shake; bagy = -0.33 + 0.02 * math.cos(t * 38) * shake
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(sx * 0.18, -0.45); p.quadTo(sx * 0.2, -0.36, bagx + sx * 0.07, bagy); c.drawPath(p, P(base, 0.07))
    if shake > 0:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bagx - 0.08, bagy - 0.1, 0.16, 0.18), .02, .02), P('#D7B98E'))
        for k in range(3):
            q = skia.Path(); xx = bagx + 0.13 + 0.03 * k
            q.moveTo(xx, bagy - 0.05 - 0.02 * k); q.quadTo(xx + 0.03, bagy, xx, bagy + 0.05 + 0.02 * k); c.drawPath(q, P(NAVY, 0.008).__class__(P(C(NAVY, .35 * shake), 0.01)))
    oval(c, 0, -0.76, 0.27, 0.23, P(base))
    # crest (paintbrush tip)
    p = skia.Path(); p.moveTo(-0.07, -0.95); p.cubicTo(-0.06, -1.06, 0.02, -1.12, 0.07, -1.15); p.cubicTo(0.06, -1.06, 0.07, -0.99, 0.06, -0.95); p.close(); c.drawPath(p, P('#B39DDB'))
    bl = blink_at(t, 2)
    for sx in (-1, 1):
        c.drawCircle(sx * 0.14, -0.8, 0.09, P(base)); c.drawCircle(sx * 0.14, -0.8, 0.09, P(dk, 0.01))
        eye(c, sx * 0.14, -0.8, 0.045, 0.05, bl)
    for sx in (-1, 1): c.drawCircle(sx * 0.2, -0.67, 0.035, P(C('#F48FB1', .45)))
    mouth(c, 0, -0.66, 0.06, 'sad' if mood == 'sad' else 'smile', sing)
    c.restore()

def zippi(c, t, mood='happy', sing=0.0, toot=0.0):
    c.save(); c.translate(0, -0.06 * math.sin(t * 3.1))
    # wings (motion-blur ghosts)
    for g in range(3):
        a = math.sin(t * 50 + g * 0.9) * 0.7
        for sx in (-1,):
            c.save(); c.translate(-0.05, -0.55); c.rotate(math.degrees(-0.4 + a))
            oval(c, -0.25, 0, 0.27, 0.1, P(C('#FFD54F', 0.35))); c.restore()
    p = skia.Path(); p.moveTo(-0.25, -0.38); p.lineTo(-0.48, -0.30); p.lineTo(-0.45, -0.42); p.close(); c.drawPath(p, P('#29B6F6'))
    c.drawCircle(0, -0.45, 0.3, P('#4FC3F7')); c.drawCircle(0, -0.45, 0.3, P('#29A3DB', 0.012))
    oval(c, 0.05, -0.38, 0.18, 0.2, P('#FFFFFF'))
    # beak + horn
    p = skia.Path(); p.moveTo(0.26, -0.52); p.lineTo(0.66, -0.55); p.lineTo(0.27, -0.46); p.close(); c.drawPath(p, P('#6D4C41'))
    if toot > 0.05:
        p = skia.Path(); p.moveTo(0.6, -0.55); p.lineTo(0.95, -0.66); p.lineTo(0.95, -0.44); p.close(); c.drawPath(p, P('#FF8A65'))
        for k in range(3):
            q = skia.Path(); xx = 1.02 + 0.07 * k
            q.moveTo(xx, -0.65 - .03 * k); q.quadTo(xx + 0.05, -0.55, xx, -0.45 + .03 * k); c.drawPath(q, P(C(NAVY, .4 * toot), 0.018))
    # head feather
    p = skia.Path(); p.moveTo(0.0, -0.74); p.cubicTo(-0.05, -0.92, 0.12, -0.98, 0.1, -0.86); c.drawPath(p, P('#EC407A', 0.05))
    eye(c, 0.13, -0.56, 0.05, 0.06, blink_at(t, 3))
    c.drawCircle(0.2, -0.45, 0.04, P(C('#F48FB1', .5)))
    c.restore()

def bramble(c, t, mood='happy', sing=0.0, strum=0.0, bounce=0.0):
    sh, sk = '#8D6E63', '#A5D6A7'
    c.save(); c.translate(0, -bounce * 0.03)
    for x in (-0.45, -0.2, 0.25, 0.48): oval(c, x, -0.06, 0.1, 0.08, P('#8BC48D'))
    # head on neck (right)
    p = skia.Path(); p.moveTo(0.55, -0.3); p.quadTo(0.7, -0.35, 0.78, -0.5); c.drawPath(p, P(sk, 0.16))
    c.drawCircle(0.82, -0.56, 0.22, P(sk)); c.drawCircle(0.82, -0.56, 0.22, P('#81B784', 0.012))
    bl = blink_at(t, 4)
    for dx in (-0.08, 0.1):
        eye(c, 0.82 + dx, -0.6, 0.03, 0.036, bl)
        c.drawCircle(0.82 + dx, -0.6, 0.07, P(NAVY, 0.016))
    p = skia.Path(); p.moveTo(0.8 - 0.01, -0.6); p.lineTo(0.85, -0.6); c.drawPath(p, P(NAVY, 0.016))
    mouth(c, 0.84, -0.47, 0.06, 'sad' if mood == 'sad' else 'smile', sing)
    # shell dome
    shell = skia.Path(); shell.moveTo(-0.7, -0.14); shell.cubicTo(-0.7, -0.95, 0.66, -0.95, 0.66, -0.14); shell.close()
    c.drawPath(shell, P(sh))
    c.save(); c.clipPath(shell, doAntiAlias=True)
    hp = P('#FFCA28', 0.022)
    for row in range(-1, 4):
        for col in range(-4, 5):
            hx = col * 0.26 + (0.13 if row % 2 else 0); hy = -0.2 - row * 0.22
            hexp = skia.Path()
            for k in range(7):
                a = math.pi / 6 + k * math.pi / 3
                (hexp.moveTo if k == 0 else hexp.lineTo)(hx + 0.13 * math.cos(a), hy + 0.13 * math.sin(a))
            c.drawPath(hexp, hp)
    c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.74, -0.2, 0.7, -0.1), .05, .05), P('#6D4C41'))
    oval(c, -0.02, -0.78, 0.3, 0.07, P('#66BB6A'))
    for fx in (-0.18, 0.0, 0.16):
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.drawCircle(fx + 0.025 * math.cos(a), -0.82 + 0.025 * math.sin(a), 0.018, P('#FFFFFF'))
        c.drawCircle(fx, -0.82, 0.012, P('#FFD54F'))
    # ukulele + strumming arm
    c.save(); c.translate(0.38, -0.3); c.rotate(-25)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.02, -0.4, 0.02, 0.0), .01, .01), P('#8D6E63'))
    c.drawCircle(0, 0.02, 0.1, P('#FFF8E1')); c.drawCircle(0, -0.1, 0.075, P('#FFF8E1')); c.drawCircle(0, 0.0, 0.03, P('#5D4037'))
    c.restore()
    sx = 0.43 + 0.03 * strum; sy = -0.28 + 0.03 * strum
    p = skia.Path(); p.moveTo(0.55, -0.2); p.quadTo(0.6, -0.25, sx, sy); c.drawPath(p, P(sk, 0.07)); c.drawCircle(sx, sy, 0.04, P(sk))
    c.restore()

def fenna(c, t, sing=0.0, glow=1.0, startle=0.0):
    c.save(); c.translate(0, -0.05 * math.sin(t * 1.7 + 1))
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial(skia.Point(0, -0.25), 0.9, [C('#FFE082', 0.42 * glow), C('#FFE082', 0.0)]))
    c.drawCircle(0, -0.25, 0.9, g)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 0.12, -0.62); c.rotate(sx * (20 + 12 * math.sin(t * 9)))
        oval(c, sx * 0.16, -0.05, 0.18, 0.1, P(C('#E3F2FD', 0.7))); c.restore()
    oval(c, 0, -0.25, 0.2, 0.24, P(mix('#FFB300', '#FFE082', glow)))
    oval(c, 0, -0.25, 0.12, 0.15, P(C('#FFFDE7', 0.7 * glow)))
    oval(c, 0, -0.52, 0.17, 0.16, P('#3949AB'))
    c.drawCircle(0, -0.72, 0.2, P('#3949AB'))
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(sx * 0.07, -0.88); p.cubicTo(sx * 0.1, -1.05, sx * 0.25, -1.0, sx * 0.2, -0.93); c.drawPath(p, P('#283593', 0.025))
        c.drawCircle(sx * 0.2, -0.93, 0.035, P('#FFAB91'))
    s = 1 + 0.25 * startle
    for sx in (-1, 1): eye(c, sx * 0.075, -0.74, 0.035 * s, 0.045 * s, blink_at(t, 5))
    mouth(c, 0, -0.63, 0.045, 'smile', sing, col='#FFE0B2')
    c.restore()

def place(c, fn, x, y, height_px, *a, **k):
    c.save(); c.translate(x, y); c.scale(height_px, height_px); fn(c, *a, **k); c.restore()

# ---------------- backgrounds ----------------
RNG = np.random.default_rng(3)
DROPS = RNG.random((260, 3))
def rain(c, t, x0, y0, w, h, alpha=0.5, speed=900):
    p = P(C('#E3F2FD', alpha), 2.2)
    for dx, dy, ds in DROPS:
        x = x0 + dx * w + (t * 60) % 40
        y = y0 + ((dy * h + t * speed * (0.8 + 0.4 * ds)) % h)
        c.drawLine(x, y, x - 6, y + 26, p)

def cloud(c, x, y, s, col):
    for dx, dy, r in ((0, 0, 1), (-0.9, 0.25, 0.7), (0.9, 0.25, 0.75), (-0.4, -0.35, 0.7), (0.45, -0.3, 0.65)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, P(col))

def harbour(c, t, clear=0.0, lamp=0.0, raining=1.0, sun=0.0, rainbow=0.0):
    sky = skia.Paint(); sky.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 700)],
          [mix('#8E9AAF', '#81D4FA', clear), mix('#C5CAE9', '#E1F5FE', clear)])); c.drawRect(skia.Rect(0, 0, W, 700), sky)
    if sun > 0:
        c.drawCircle(1500, 220, 140, P(C('#FFF59D', 0.5 * sun), blur=40)); c.drawCircle(1500, 220, 95, P(C('#FFE082', sun)))
    if rainbow > 0:
        cols = ['#EF9A9A', '#FFCC80', '#FFF59D', '#A5D6A7', '#90CAF9', '#9FA8DA', '#CE93D8']
        for i, cc in enumerate(cols):
            p = P(C(cc, 0.55 * rainbow), 26, cap=False)
            r = 620 - i * 26
            c.drawArc(skia.Rect.MakeLTRB(960 - r, 700 - r, 960 + r, 700 + r), 180, 180, False, p)
    gcol = mix('#9E9EAE', '#FFFFFF', clear)
    off = clear * 700
    for i, (x, y, s) in enumerate(((250, 150, 70), (700, 110, 90), (1200, 160, 80), (1650, 120, 75), (450, 260, 55), (1450, 280, 60))):
        cloud(c, x + (t * 8 % 60) + (-off if x < 960 else off), y - clear * 60, s, C('#FFFFFF', 0.9) if clear > .5 else gcol)
    # sea
    sea = skia.Paint(); sea.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 640), skia.Point(0, 1080)], [mix('#5C8D99', '#4DB6AC', clear), mix('#3E6B78', '#26A69A', clear)]))
    c.drawRect(skia.Rect(0, 640, W, H), sea)
    for k in range(6):
        y = 700 + k * 60
        p = skia.Path(); p.moveTo(0, y)
        for xx in range(0, W + 80, 80): p.quadTo(xx + 20, y - 8 + 4 * math.sin(t * 1.5 + xx * 0.01 + k), xx + 40, y)
        c.drawPath(p, P(C('#FFFFFF', 0.18), 3))
    # lighthouse (right)
    lx = 1650
    p = skia.Path(); p.moveTo(lx - 70, 690); p.lineTo(lx - 45, 330); p.lineTo(lx + 45, 330); p.lineTo(lx + 70, 690); p.close(); c.drawPath(p, P('#FFF8E1'))
    for yy in (420, 540):
        q = skia.Path(); w1 = 45 + (yy - 330) / 360 * 25; w2 = 45 + (yy + 50 - 330) / 360 * 25
        q.moveTo(lx - w1, yy); q.lineTo(lx + w1, yy); q.lineTo(lx + w2, yy + 50); q.lineTo(lx - w2, yy + 50); q.close(); c.drawPath(q, P('#FF8A65'))
    c.drawCircle(lx, 300, 120 * (0.6 + 0.4 * lamp), P(C('#FFE082', 0.35 * lamp), blur=30))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(lx - 40, 270, lx + 40, 330), 10, 10), P(mix('#FFE7A8', '#FFD54F', lamp)))
    p = skia.Path(); p.moveTo(lx - 55, 272); p.lineTo(lx, 220); p.lineTo(lx + 55, 272); p.close(); c.drawPath(p, P(TEAL))
    # houses (left)
    hx = 80
    for i, (w, h, col, roof) in enumerate(((180, 230, '#F8BBD0', '#EC407A'), (160, 280, '#FFE0B2', '#FF8A65'), (200, 210, '#C8E6C9', '#26A69A'), (170, 260, '#BBDEFB', '#5C6BC0'), (190, 240, '#FFF9C4', '#FFB300'))):
        x = hx; y = 690 - h
        if i == 2:  # drum bakery: cylinder
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y + 30, x + w, 690), 20, 20), P('#FFCCBC'))
            oval(c, x + w / 2, y + 30, w / 2, 28, P('#FFF3E0'))
            for k in range(5): c.drawLine(x + 10 + k * (w - 20) / 4, y + 50, x + 10 + k * (w - 20) / 4 + 20, 680, P('#FF8A65', 4))
        else:
            c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, 690), P(col))
            p = skia.Path(); p.moveTo(x - 12, y); p.lineTo(x + w / 2, y - 70); p.lineTo(x + w + 12, y); p.close(); c.drawPath(p, P(roof))
            for wy in (y + 50, y + 130):
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + w / 2 - 28, wy, 56, 56), 28, 28), P(mix('#FFF8E1', '#FFE082', 0.5 * (1 - clear))))
        hx += w + 30
    c.drawRect(skia.Rect.MakeLTRB(0, 680, 1150, 700), P('#BCAAA4'))
    if raining > 0: rain(c, t, 0, 0, W, H, 0.45 * raining)

def interior(c, t, raining=1.0):
    c.drawRect(skia.Rect(0, 0, W, H), P('#FFF3E0'))
    for k in range(0, W, 120): c.drawRect(skia.Rect.MakeXYWH(k, 0, 60, 760), P(C('#FFE0B2', 0.45)))
    c.drawRect(skia.Rect.MakeLTRB(0, 760, W, H), P('#D7B98E'))
    for k in range(0, W, 160): c.drawLine(k, 760, k - 120, H, P(C('#C4A57A', 0.6), 3))
    # big window
    wx0, wy0, wx1, wy1 = 560, 90, 1360, 560
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(wx0 - 24, wy0 - 24, wx1 + 24, wy1 + 24), 30, 30), P('#FFFFFF'))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1))
    sky = skia.Paint(); sky.setShader(skia.GradientShader.MakeLinear([skia.Point(0, wy0), skia.Point(0, wy1)], [C('#90A4AE'), C('#CFD8DC')])); c.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), sky)
    cloud(c, 800 + (t * 6) % 80, 200, 70, C('#B0BEC5')); cloud(c, 1180, 260, 55, C('#B0BEC5'))
    c.drawRect(skia.Rect.MakeLTRB(wx0, 470, wx1, wy1), P('#78909C'))
    if raining: rain(c, t, wx0, wy0, wx1 - wx0, wy1 - wy0, 0.6)
    for k in range(9):  # drops sliding on glass
        x = wx0 + 60 + k * 85; y = wy0 + ((t * (40 + k * 7) + k * 97) % (wy1 - wy0))
        oval(c, x, y, 7, 10, P(C('#FFFFFF', 0.55)))
    c.restore()
    c.drawLine(960, wy0, 960, wy1, P('#FFFFFF', 14)); c.drawLine(wx0, 325, wx1, 325, P('#FFFFFF', 14))
    # shelf with pots and pans
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(1450, 300, 1850, 320), 8, 8), P('#A1887F'))
    for i, col in enumerate(('#B0BEC5', '#90A4AE', '#FFAB91')):
        x = 1500 + i * 120
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 40, 230, x + 40, 300), 14, 14), P(col)); c.drawLine(x - 55, 245, x - 40, 245, P('#78909C', 8))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(70, 300, 470, 320), 8, 8), P('#A1887F'))
    for i in range(4): c.drawCircle(130 + i * 90, 272, 28, P(('#FFCDD2', '#C5E1A5', '#B3E5FC', '#FFF59D')[i]))

def sign(c, x, y, text, s=1.0, alpha=1.0):
    font = skia.Font(TF_B, 34 * s)
    w = font.measureText(text) + 50 * s
    c.drawLine(x, y + 40 * s, x, y + 160 * s, P(C('#8D6E63', alpha), 12 * s))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - 30 * s, w, 76 * s), 14 * s, 14 * s), P(C('#FFFFFF', alpha)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - 30 * s, w, 76 * s), 14 * s, 14 * s), P(C('#8D6E63', alpha), 5 * s))
    c.drawString(text, x - (w - 50 * s) / 2, y + 20 * s, font, P(C(NAVY, alpha)))

def box(c, x, y, s, hit=0.0):
    q = 1 + 0.05 * hit
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 90 * s * q, y - 120 * s / q, x + 90 * s * q, y), 10 * s, 10 * s), P('#D7A86E'))
    c.drawRect(skia.Rect.MakeLTRB(x - 90 * s * q, y - 120 * s / q, x + 90 * s * q, y - 95 * s / q), P('#C4935A'))
    if hit > 0.2:
        for k in range(3):
            r = (60 + 40 * k) * s * (1.3 - hit * 0.3)
            c.drawArc(skia.Rect.MakeLTRB(x - r, y - 60 * s - r, x + r, y - 60 * s + r), 200, 140, False, P(C('#FF8A65', 0.5 * hit), 6 * s))

def porch(c, t, clear=0.0, raining=1.0, sun=0.0, rainbow=0.0):
    harbour(c, t, clear, 0, 0, sun, rainbow)
    c.drawRect(skia.Rect.MakeLTRB(0, 820, W, H), P('#BCAAA4'))
    for k in range(0, W, 110): c.drawLine(k, 820, k, H, P('#A1887F', 4))
    c.drawRect(skia.Rect.MakeLTRB(0, 805, W, 830), P('#8D6E63'))
    # awning
    for k in range(12):
        col = '#FF8A65' if k % 2 == 0 else '#FFF8E1'
        p = skia.Path(); p.moveTo(k * 165, 0); p.lineTo(k * 165 + 165, 0); p.lineTo(k * 165 + 165, 70); p.quadTo(k * 165 + 82, 110, k * 165, 70); p.close(); c.drawPath(p, P(col))
    for x in (60, 1860): c.drawRect(skia.Rect.MakeLTRB(x - 14, 60, x + 14, 820), P('#8D6E63'))
    if raining > 0: rain(c, t, 0, 100, W, 720, 0.45 * raining)

ITEM_ORDER = ['spoons', 'boxes', 'pots', 'pans']
def item_icon(c, kind, x, y, s, a=1.0):
    if kind == 'spoons':
        c.drawLine(x - 10 * s, y + 40 * s, x + 10 * s, y - 20 * s, P(C('#90A4AE', a), 10 * s)); oval(c, x + 14 * s, y - 32 * s, 16 * s, 22 * s, P(C('#B0BEC5', a)))
    elif kind == 'boxes':
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 38 * s, y - 30 * s, x + 38 * s, y + 38 * s), 6 * s, 6 * s), P(C('#D7A86E', a)))
    elif kind == 'pots':
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 40 * s, y - 20 * s, x + 40 * s, y + 38 * s), 14 * s, 14 * s), P(C('#90A4AE', a)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 46 * s, y - 30 * s, x + 46 * s, y - 18 * s), 6 * s, 6 * s), P(C('#78909C', a)))
    else:
        c.drawCircle(x - 8 * s, y, 34 * s, P(C('#78909C', a))); c.drawLine(x + 22 * s, y, x + 70 * s, y - 6 * s, P(C('#5D4037', a), 12 * s))

def items_row(c, t):
    rel = [e for e in items if e['t'] - 0.1 <= t <= e['t'] + 4.5]
    if not rel: return
    for i, kind in enumerate(ITEM_ORDER):
        e = next((e for e in rel if e['item'] == kind), None)
        if not e or t < e['t']: continue
        d = t - e['t']; s = 1.0 + 0.35 * math.exp(-d / 0.18) - (0 if d < 4.0 else (d - 4.0) * 2)
        a = clamp(1 - max(0, d - 4.0) * 2)
        x = 640 + i * 210; y = 150
        c.drawCircle(x, y, 78 * s, P(C('#FFFFFF', 0.85 * a))); c.drawCircle(x, y, 78 * s, P(C(TEAL, a), 6))
        item_icon(c, kind, x, y, s, a)

# ---------------- band layout & scenes ----------------
def band(c, t, sec, groove, sing_all, who, box_hit):
    bounce = groove
    lead = lyric_at(t)
    def sing_for(name):
        if who == name: return 0.5 + 0.5 * abs(math.sin(t * 9))
        return (0.35 + 0.35 * abs(math.sin(t * 8.5))) if sing_all else 0.0
    shake = 1.0 if tb(18) <= t < tb(20) else (0.4 if sing_all else 0.0)
    toot = clamp(pulse(t, [tb(b, bt) for b in (20, 21) for bt in (2.5, 3)], 0.25))
    strum_v = abs(math.sin((t - T0) / BEAT * math.pi * 2)) if (sing_all or in_sec(t, 'verse2')) else 0.0
    place(c, bramble, 290, 900, 330, t, 'happy', sing_for('Bramble'), strum_v, bounce * .6)
    place(c, kiko, 730, 900, 300, t, 'happy', sing_for('Kiko'), bounce, None, shake, 0.0)
    box(c, 1000, 905, 1.0, box_hit)
    place(c, tamtam, 1000, 815, 470, t, 'happy', sing_for('Tamtam'), box_hit, bounce, 'box')
    place(c, zippi, 1330, 560, 200, t, 'happy', sing_for('Zippi'), toot)
    fl = 0.0
    a = tb(35); 
    if a <= t < a + 1.6: fl = 0.35 * (0.5 - 0.5 * math.cos((t - a) / 0.8 * 2 * math.pi))
    place(c, fenna, 1580, 760, 190, t, sing_for('Fenna'), 1.0 - fl, fl * 2)

def camera(c, cx, cy, z):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh)
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)

def caption(c, t):
    L = lyric_at(t)
    if not L: return
    text = L['text']; dur = L['end'] - L['start']; prog = clamp((t - L['start']) / (dur * 0.85))
    a = clamp(min((t - L['start']) / 0.15, (L['end'] - t) / 0.15))
    size = 50; font = skia.Font(TF_B, size)
    while font.measureText(text) > 1500: size -= 2; font = skia.Font(TF_B, size)
    tw = font.measureText(text)
    x0 = (W - tw) / 2; y0 = 1005
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 40, y0 - size - 22, x0 + tw + 40, y0 + 26), 34, 34), P(C('#FFFFFF', 0.9 * a)))
    words = text.split(' '); n = len(words); x = x0; hi = int(prog * n + 0.999)
    for i, wd in enumerate(words):
        col = C(TEAL, a) if i < hi else C(NAVY, a)
        c.drawString(wd, x, y0, font, P(col)); x += font.measureText(wd + ' ')
    if L.get('who'):
        tag = L['who']; f2 = skia.Font(TF_B, 30); w2 = f2.measureText(tag)
        colmap = dict(Tamtam='#FF8A65', Fenna='#3949AB', Kiko='#7CB342', All=TEAL)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 30, y0 - size - 70, x0 - 30 + w2 + 40, y0 - size - 26), 22, 22), P(C(colmap.get(tag, TEAL), a)))
        c.drawString(tag, x0 - 10, y0 - size - 37, f2, P(C('#FFFFFF', a)))

def title_card(c, t):
    a = clamp(min((t - 0.6) / 0.6, (4.4 - t) / 0.5))
    if a <= 0: return
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, 340, 1590, 560), 40, 40), P(C(NAVY, 0.45 * a)))
    f = skia.Font(TF_B, 104); txt = "Tamtam's Rainy Day Band"; w = f.measureText(txt)
    c.drawString(txt, (W - w) / 2 + 5, 455, f, P(C(NAVY, 0.35 * a)))
    c.drawString(txt, (W - w) / 2, 450, f, P(C('#FFFFFF', a)))
    f2 = skia.Font(TF_M, 40); s2 = 'a Bopsy Bay song'; w2 = f2.measureText(s2)
    c.drawString(s2, (W - w2) / 2, 520, f2, P(C('#FFFFFF', a)))

def playalong_track(c, t):
    for bar, kind in ((42, 'tap'), (44, 'clappat'), (46, 'slow')):
        if not (tb(bar) <= t < tb(bar + 2)): continue
        beats = [0, 1, 2, 2.5, 3] if kind != 'slow' else [0, 2]
        call = t < tb(bar + 1)
        ref = bar if call else bar + 1
        for j, bt in enumerate(beats):
            x = 560 + bt * 220; y = 170
            is_clap = kind == 'clappat' and j in (0, 2, 3)
            on = pulse(t, [tb(ref, bt)], 0.25) if call else 0.0
            col = '#FF8A65' if not is_clap else '#7CB342'
            r = 52 * (1 + 0.3 * on)
            if call:
                c.drawCircle(x, y, r, P(C(col, 0.35 + 0.65 * on)))
            else:
                due = pulse(t, [tb(ref, bt)], 0.3)
                c.drawCircle(x, y, r, P(C('#FFFFFF', 0.85))); c.drawCircle(x, y, r * (1 + 0.15 * due), P(C(col, 0.6 + 0.4 * due), 8))
            f = skia.Font(TF_B, 26); lab = 'CLAP' if is_clap else ('PAT' if kind == 'clappat' else 'TAP')
            c.drawString(lab, x - f.measureText(lab) / 2, y + 10, f, P(NAVY))
        if not call:
            f = skia.Font(TF_B, 64); s = 'Your turn!'; c.drawString(s, (W - f.measureText(s)) / 2, 300, f, P(C(TEAL, 1)))

def end_card(c, t, t0):
    g = skia.Paint(); g.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C('#4DB6AC'), C('#26A69A')])); c.drawRect(skia.Rect(0, 0, W, H), g)
    for i in range(14): c.drawCircle((i * 157 + t * 10) % W, 120 + (i * 83) % 300, 6 + i % 4 * 3, P(C('#FFFFFF', 0.25)))
    place(c, bramble, 380, 900, 260, t, 'happy', 0, 0, 0)
    place(c, kiko, 700, 900, 250, t, 'happy', 0, 0.3 * abs(math.sin(t * 4)))
    place(c, tamtam, 980, 900, 360, t, 'happy', 0.0, 0.0, 0.0, 'wave')
    place(c, zippi, 1260, 700, 170, t, 'happy', 0)
    place(c, fenna, 1530, 820, 170, t, 0)
    a = clamp((t - t0) / 0.6)
    f = skia.Font(TF_B, 120); s = 'The End'; c.drawString(s, (W - f.measureText(s)) / 2, 300, f, P(C('#FFFFFF', a)))
    f2 = skia.Font(TF_M, 44); s2 = 'Bopsy Bay  ·  pilot preview (code-made, instrumental)'; c.drawString(s2, (W - f2.measureText(s2)) / 2, 380, f2, P(C('#E0F2F1', a)))

def groove_amt(t):
    on = any(in_sec(t, s) for s in ('chorus1', 'chorus2', 'final')) or tb(8) <= t < tb(10) or in_sec(t, 'verse2') or tb(48) <= t < tb(50)
    return abs(math.sin((t - T0) / BEAT * math.pi)) if on else 0.0

def frame(c, t):
    c.clear(C('#000000'))
    lamp = max([math.exp(-max(0, t - b) / 0.45) * (1 if t >= b else clamp(1 + (t - b) / 0.12)) for b in bells] + [0])
    gr = groove_amt(t); hit = pulse(t, taps)
    if t < tb(2):
        c.save(); z = 1 + 0.04 * t / tb(2); camera(c, 960, 540, z); harbour(c, t, 0, lamp, 1); c.restore(); title_card(c, t)
    elif t < tb(10):
        # verse 1: interior, sad then happy after the BOOM
        boom = tb(6, 2.5); mood = 'sad' if t < boom else 'happy'
        c.save()
        if tb(6) <= t < tb(8): camera(c, 1000, 640, 1.65)
        elif t >= tb(8): camera(c, 960, 600, 1.12)
        interior(c, t)
        if t < boom + 1.5: sign(c, 1690, 560, 'No beach band today', 0.9, clamp(1 - (t - boom) / 1.5))
        place(c, bramble, 330, 930, 300, t, mood, 0, 0, 0)
        place(c, kiko, 640, 930, 280, t, mood, 0, 0, None, 0, 0)
        box(c, 1000, 935, 1.0, hit if t > tb(6) else 0)
        place(c, tamtam, 1000, 840, 450, t, mood, 0, hit if t > tb(6) else 0, gr, 'box')
        place(c, zippi, 1320, 600, 190, t, 'happy', 0)
        place(c, fenna, 1420, 760, 180, t, 0)
        c.restore()
    elif t < tb(18) or (tb(34) <= t < tb(42)):
        c.save()
        if t >= tb(34):
            if t < tb(36): camera(c, 1250, 640, 1.35)
            elif t < tb(38): camera(c, 1560, 640, 2.0)
            elif t < tb(40): camera(c, 1000, 600, 1.7)
            else: camera(c, 960, 560, 1.1)
        else:
            camera(c, 960 + 40 * math.sin((t - tb(10)) / 17 * math.pi), 540, 1.0 + 0.05 * (t - tb(10)) / 17)
        interior(c, t); band(c, t, 'k', gr, t < tb(18), (lyric_at(t) or {}).get('who'), hit)
        c.restore(); items_row(c, t)
    elif t < tb(26):
        c.save()
        tgt = [(730, 640, 2.0), (1330, 520, 2.4), (380, 680, 1.9), (960, 560, 1.05)][int((t - tb(18)) // (2 * BAR))]
        camera(c, *tgt); interior(c, t); band(c, t, 'k', gr, False, None, hit); c.restore()
    elif t < tb(34) or (tb(50) <= t < tb(58)):
        final = t >= tb(50)
        clear = ease((t - tb(52)) / (2 * BAR)) if final else 0.0
        c.save(); z = (1.12 - 0.12 * ease((t - tb(50)) / (8 * BAR))) if final else (1.0 + 0.08 * (t - tb(26)) / (8 * BAR))
        camera(c, 960, 560, z)
        porch(c, t, clear, 1 - clear, clear, ease((t - tb(53)) / (2 * BAR)) if final else 0)
        band(c, t, 'p', gr, True, None, hit); c.restore(); items_row(c, t)
    elif t < tb(50):
        c.save(); camera(c, 960, 540, 1.0); interior(c, t, raining=1.0)
        c.drawRect(skia.Rect(0, 0, W, H), P(C('#FFF8E1', 0.55)))
        call_tap = pulse(t, taps); clap_v = pulse(t, claps_t)
        place(c, tamtam, 960, 1060, 640, t, 'happy', 0.6 * max(call_tap, clap_v), max(call_tap, clap_v), gr, 'belly')
        c.restore(); playalong_track(c, t)
    else:
        end_card(c, t, tb(58, 1))
    caption(c, t)
    f = skia.Font(TF_M, 22); c.drawString('Pilot preview v0.1', W - 230, 40, f, P(C('#FFFFFF', 0.45)))

if __name__ == '__main__':
    mode = sys.argv[1]
    surf = skia.Surface(W, H); cv = surf.getCanvas()
    if mode == 'stills':
        for ts in map(float, sys.argv[2:]):
            cv.save(); frame(cv, ts); cv.restore()
            surf.makeImageSnapshot().save(f'/tmp/pilotout/still_{ts:06.2f}.png', skia.kPNG)
    else:
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            cv.save(); frame(cv, fi / FPS); cv.restore()
            ff.stdin.write(surf.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        ff.stdin.close(); ff.wait()
