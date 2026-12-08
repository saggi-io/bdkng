"""BDKNG Adventskalender – Türchen-Video (9:16, moderner Stil für TikTok/Reels).
Szenen: Hook (Schloss + große Türchen-Zahl), Zoom auf das heutige Türchen, Rätsel des Tages (ohne Lösung),
Abspann mit Link. Rendert jede data/advent-videos/<id>.json ohne fertiges Video nach
assets/social/videos/<id>.mp4. Musik: Weihnachtsmusik aus dem Kalender (CC BY), sonst Musik aus assets/musik."""
import sys, os, math, json, subprocess, glob, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(B, 'tools', 'fonts')
GOLD = (243, 205, 120); GOLD_D = (205, 158, 70); WEISS = (255, 255, 255); ROT = (190, 40, 52); DUNKEL = (12, 30, 24)
MUSIK_URL = 'https://upload.wikimedia.org/wikipedia/commons/a/a6/We_Wish_you_a_Merry_Christmas_%28ISRC_USUAN1100369%29.mp3'


def f(n, s): return ImageFont.truetype(os.path.join(FD, n), s)
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


SCHLOSS = Image.open(os.path.join(B, 'advent', 'schloss.jpg')).convert('RGB')
SX, SY = SCHLOSS.width / 1648, SCHLOSS.height / 928  # Türchen-Koordinaten beziehen sich auf 1648 x 928
KRONE = Image.open(os.path.join(B, 'assets', 'logos', 'bdkng-krone-gold.png')).convert('RGBA'); KRONE = KRONE.crop(KRONE.getbbox())
ICONS = [Image.open(os.path.join(B, 'assets', 'social', 'icons', n + '.png')).convert('RGBA').resize((84, 84), Image.LANCZOS)
         for n in ('whatsapp', 'facebook', 'instagram', 'tiktok')]

# Hintergrund: Schloss bildfüllend, weich gezeichnet und abgedunkelt (wird einmal berechnet)
_r = H / SCHLOSS.height
_bg = SCHLOSS.resize((int(SCHLOSS.width * _r), H), Image.LANCZOS)
_bg = _bg.crop(((_bg.width - W) // 2, 0, (_bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(28))
_dark = Image.new('RGB', (W, H), DUNKEL)
HG = Image.blend(_bg, _dark, 0.55)
_v = Image.new('L', (W, H)); _vd = ImageDraw.Draw(_v)
for y in range(H):  # Verlauf: oben und unten dunkler, damit Schrift gut lesbar ist
    t = y / H; _vd.line((0, y, W, y), fill=int(150 * max(0, 1 - t * 3.2) + 170 * max(0, (t - 0.72) / 0.28)))
HG = Image.composite(Image.new('RGB', (W, H), (6, 16, 12)), HG, _v)


def mitte(d, y, txt, font, fill, a=1.0, im=None, schatten=True):
    """Text horizontal zentriert, optional halbtransparent und mit weichem Schatten."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    if schatten: ld.text((W // 2 + 3, y + 5), txt, font=font, fill=(0, 0, 0, int(150 * a)), anchor='mt')
    ld.text((W // 2, y), txt, font=font, fill=fill + (int(255 * a),), anchor='mt')
    im.alpha_composite(lay)


def umbrechen(d, text, font, maxw):
    zeilen, z = [], ''
    for w in str(text).split():
        t = (z + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: z = t
        else:
            if z: zeilen.append(z)
            z = w
    if z: zeilen.append(z)
    return zeilen


def tuer_box(nr):
    x, y, w, h = DATA['coords'][str(nr)]  # x, y = Mittelpunkt (im Kalender per translate(-50%,-50%) zentriert)
    return (x - w / 2) * SX, (y - h / 2) * SY, w * SX, h * SY


def schloss_ausschnitt(cx, cy, zoom, bw, bh):
    """Ausschnitt des Schlosses um (cx, cy) mit Zoomfaktor, skaliert auf bw x bh."""
    sw = SCHLOSS.width / zoom; sh = sw * bh / bw
    if sh > SCHLOSS.height: sh = SCHLOSS.height; sw = sh * bw / bh
    x0 = min(max(cx - sw / 2, 0), SCHLOSS.width - sw); y0 = min(max(cy - sh / 2, 0), SCHLOSS.height - sh)
    return SCHLOSS.resize((bw, bh), Image.LANCZOS, box=(x0, y0, x0 + sw, y0 + sh)), (x0, y0, sw / bw)


def rund(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    return m


def leuchten(lay, box, t, staerke=1.0):
    """Goldener, pulsierender Rahmen um das Türchen."""
    x, y, w, h = box; p = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.3)
    d = ImageDraw.Draw(lay)
    for i, a in enumerate((70, 130, 235)):
        g = int((3 - i) * (7 + 8 * p))
        d.rounded_rectangle([x - g, y - g, x + w + g, y + h + g], 14 + g, outline=GOLD + (min(255, int(a * staerke)),), width=5 + i * 3)


def fuss(im, a=1.0, titel='bdkng.de/advent'):
    d = ImageDraw.Draw(im); y = H - 330
    mitte(d, y, titel, f('InterDisplay-Black.otf', 70), WEISS, a, im)
    x = (W - (4 * 84 + 3 * 26)) // 2
    for ic in ICONS:
        c = ic.copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * a))); im.alpha_composite(c, (x, y + 110)); x += 110
    mitte(d, y + 220, 'BDKNG · Bad König kompakt', f('Inter-Bold.otf', 30), (235, 225, 205), a, im, False)


# ---------- Szenen ----------
def s_hook(t):   # 0–2,6 s: ab dem ersten Bild die Rätselfrage groß, darunter Schloss mit leuchtendem Türchen
    im = HG.convert("RGBA"); d = ImageDraw.Draw(im); nr = DATA["nr"]
    frage = DATA.get("frage") or DATA.get("titel") or ""
    # Kein "Kinnicher" in der Zeile, wenn eine Antwort selbst "Kinnich" lautet (sonst waere die Loesung verraten)
    verraet = any("kinnich" in str(a).lower() for a in (DATA.get("antworten") or []))
    mitte(d, 170, "Weißt du das?" if verraet else "Weißt du das, Kinnicher?", f("InterDisplay-Black.otf", 68), GOLD, 1.0, im)
    gr = 104
    while True:
        fz = f("InterDisplay-Black.otf", gr); zl = umbrechen(d, frage, fz, W - 120)
        if (len(zl) <= 4 and len(zl) * gr * 1.16 <= 480) or gr <= 56: break
        gr -= 4
    y = 300 + max(0, int((480 - len(zl) * gr * 1.16) / 2))
    for z in zl:
        mitte(d, y, z, fz, WEISS, 1.0, im); y += int(gr * 1.16)
    bw, bh = 1000, int(1000 * SCHLOSS.height / SCHLOSS.width)
    zoom = 1.0 + 0.05 * t
    bild, (x0, y0, sk) = schloss_ausschnitt(SCHLOSS.width / 2, SCHLOSS.height / 2, zoom, bw, bh)
    bild = bild.convert("RGBA"); lay = Image.new("RGBA", bild.size, (0, 0, 0, 0))
    tx, ty, tw, th = tuer_box(nr)
    leuchten(lay, ((tx - x0) / sk, (ty - y0) / sk, tw / sk, th / sk), t)
    bild.alpha_composite(lay)
    oy = 840
    im.paste(bild, ((W - bw) // 2, oy), rund(bild, 36))
    mitte(d, oy + bh + 55, "Türchen " + str(nr), f("InterDisplay-Black.otf", 96), GOLD, 1.0, im)
    mitte(d, oy + bh + 180, "24 Türchen Heimat · Bad König", f("Inter-Bold.otf", 42), WEISS, 1.0, im)
    return im.convert("RGB")

def s_zoom(t, dauer=2.6):  # Kamerafahrt auf das heutige Türchen
    im = HG.convert('RGBA'); d = ImageDraw.Draw(im); nr = DATA['nr']
    p = ease_io(t / (dauer - 0.4))
    tx, ty, tw, th = tuer_box(nr); cx, cy = tx + tw / 2, ty + th / 2
    bw, bh = 1000, 1240
    zmax = SCHLOSS.width / (tw * 4.2)
    zoom = 1.0 + (max(1.2, min(zmax, 5.5)) - 1.0) * p
    mx = SCHLOSS.width / 2 + (cx - SCHLOSS.width / 2) * p; my = SCHLOSS.height / 2 + (cy - SCHLOSS.height / 2) * p
    bild, (x0, y0, sk) = schloss_ausschnitt(mx, my, zoom, bw, bh)
    bild = bild.convert('RGBA'); lay = Image.new('RGBA', bild.size, (0, 0, 0, 0))
    leuchten(lay, ((tx - x0) / sk, (ty - y0) / sk, tw / sk, th / sk), t, 0.6 + 0.4 * p)
    bild.alpha_composite(lay)
    im.paste(bild, ((W - bw) // 2, 330), rund(bild, 40))
    a = ease((t - 0.2) / 0.4)
    mitte(d, 150, 'Heute öffnet', f('Inter-Bold.otf', 56), WEISS, a, im)
    mitte(d, 225, 'Türchen ' + str(nr), f('InterDisplay-Black.otf', 96), GOLD, a, im)
    b = ease((t - 1.2) / 0.5)
    if DATA.get('titel'):
        for i, z in enumerate(umbrechen(d, DATA['titel'], f('InterDisplay-Black.otf', 64), W - 140)[:2]):
            mitte(d, 1640 + i * 76, z, f('InterDisplay-Black.otf', 64), WEISS, b, im)
    return im.convert('RGB')


def s_raetsel(t):
    # Platz fuer die Social-Media-Bedienelemente rechts und die Beschreibung unten lassen.
    im = HG.convert('RGBA'); d = ImageDraw.Draw(im)
    a = ease(t / 0.4)
    fl = f('Inter-Bold.otf', 38); lbl = 'RÄTSEL DES TAGES'
    lw = d.textlength(lbl, font=fl) + 70
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([65, 160, 65 + lw, 235], 38, fill=ROT + (int(255 * a),))
    ld.text((65 + lw / 2, 198), lbl, font=fl, fill=WEISS + (int(255 * a),), anchor='mm')
    im.alpha_composite(lay)
    frage = DATA.get('frage') or DATA.get('titel') or 'Was verbirgt sich hinter dem Türchen?'
    gr = 68
    while True:
        fz = f('InterDisplay-Black.otf', gr); zl = umbrechen(d, frage, fz, 790)
        if len(zl) <= 3 or gr <= 38: break
        gr -= 4
    y = 285
    for i, z in enumerate(zl):
        b = ease((t - 0.15 - i * 0.12) / 0.4)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((67, y + 3), z, font=fz, fill=(0, 0, 0, int(150 * b)))
        ld.text((64, y), z, font=fz, fill=WEISS + (int(255 * b),))
        im.alpha_composite(lay); y += int(gr * 1.18)
    y += 38
    ant = DATA.get('antworten') or []
    if ant:
        bw_, bh_, gap = 800, 126, 16
        for i, txt in enumerate(ant[:4]):
            b = ease((t - 0.9 - i * 0.28) / 0.35)
            if b <= 0: continue
            top = y + i * (bh_ + gap)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle([60, top, 60 + bw_, top + bh_], 24, fill=(255, 255, 255, int(240 * b)))
            ld.text((90, top + bh_ / 2), 'ABCD'[i], font=f('InterDisplay-Black.otf', 48), fill=ROT + (int(255 * b),), anchor='lm')
            size = 43
            while True:
                fa = f('Inter-Bold.otf', size); lines = umbrechen(ld, txt, fa, 665)
                if (len(lines) <= 2 and all(ld.textlength(z, font=fa) <= 665 for z in lines)) or size <= 24: break
                size -= 2
            lineh = int(size * 1.16)
            start = top + (bh_ - len(lines) * lineh) / 2
            for j, line in enumerate(lines):
                ld.text((155, start + j * lineh), line, font=fa, fill=DUNKEL + (int(255 * b),))
            im.alpha_composite(lay)
        y += len(ant[:4]) * (bh_ + gap) + 16
    c = ease((t - (2.2 if ant else 1.0)) / 0.4)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((65, y), 'Dein Tipp in die Kommentare!', font=f('Inter-Bold.otf', 42), fill=WEISS + (int(255 * c),))
    im.alpha_composite(lay)
    return im.convert('RGB')


def s_ende(t):  # Abspann: Lösung im Kalender, Link
    im = HG.convert('RGBA'); d = ImageDraw.Draw(im); a = ease(t / 0.4)
    k = KRONE.copy(); s = 1 + 0.03 * math.sin(t * 2 * math.pi * 0.9); k.thumbnail((int(360 * s), int(360 * s)), Image.LANCZOS)
    im.alpha_composite(k, ((W - k.width) // 2, 230 + (360 - k.height) // 2))
    mitte(d, 680, 'Die Lösung', f('InterDisplay-Black.otf', 96), WEISS, a, im)
    mitte(d, 790, 'gibt\'s auf', f('InterDisplay-Black.otf', 96), WEISS, a, im)
    b = ease((t - 0.4) / 0.4)
    fl = f('InterDisplay-Black.otf', 72); txt = 'bdkng.de/advent'; lw = d.textlength(txt, font=fl) + 100
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([W / 2 - lw / 2, 960, W / 2 + lw / 2, 1080], 60, fill=GOLD + (int(255 * b),))
    ld.text((W // 2, 1020), txt, font=fl, fill=DUNKEL + (int(255 * b),), anchor='mm')
    im.alpha_composite(lay)
    c = ease((t - 0.8) / 0.4)
    mitte(d, 1160, 'Entdecken • Erinnern • Rätseln', f('Inter-Bold.otf', 50), GOLD, c, im)
    mitte(d, 1240, 'Jeden Tag ein neues Türchen ab 7 Uhr', f('Inter-Medium.otf', 40), WEISS, c, im)
    fuss(im, c, 'Folge BDKNG!')
    return im.convert('RGB')


def szene(name, dauer, fn):
    tmp = name + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(dauer * FPS)): p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, name)


def render(D, OUT, tmp):
    global DATA
    DATA = D
    sz = [('a1.mp4', 2.6, s_hook), ('a2.mp4', 2.8, lambda t: s_zoom(t, 2.8)), ('a3.mp4', 6.5 if D.get('antworten') else 5.0, s_raetsel), ('a4.mp4', 3.4, s_ende)]
    for n, dauer, fn in sz: szene(os.path.join(tmp, n), dauer, fn)
    with open(os.path.join(tmp, 'liste.txt'), 'w') as fl:
        for n, _, _ in sz: fl.write("file '" + os.path.join(tmp, n) + "'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'liste.txt'), '-c', 'copy', OUT], check=True)


def musik(tmp):
    """Weihnachtsmusik wie im Kalender (Kevin MacLeod, CC BY 3.0); Ersatz: Musik aus assets/musik."""
    ziel = os.path.join(tmp, 'xmas.mp3')
    if not os.path.exists(ziel):
        try:
            req = urllib.request.Request(MUSIK_URL, headers={'User-Agent': 'BDKNG-Video/1.0 (https://bdkng.de; info@bdkng.de)'})
            with urllib.request.urlopen(req, timeout=60) as r, open(ziel, 'wb') as o: o.write(r.read())
        except Exception as e:
            print('Weihnachtsmusik nicht ladbar:', e)
    if os.path.exists(ziel) and os.path.getsize(ziel) > 100000: return ziel
    t = sorted(glob.glob(os.path.join(B, 'assets', 'musik', '*.mp3')))
    return t[0] if t else None


if __name__ == '__main__':
    ziel = os.path.join(B, 'assets', 'social', 'videos'); os.makedirs(ziel, exist_ok=True)
    tmp = '/tmp/bdkng-advent'; os.makedirs(tmp, exist_ok=True)
    for fjson in sorted(glob.glob(os.path.join(B, 'data', 'advent-videos', '*.json')))[-2:]:
        vid = os.path.splitext(os.path.basename(fjson))[0]; out = os.path.join(ziel, vid + '.mp4')
        if os.path.exists(out): continue
        stumm = out + '.stumm.mp4'
        render(json.load(open(fjson, encoding='utf-8')), stumm, tmp)
        m = musik(tmp)
        if m:
            lang = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', stumm], capture_output=True, text=True).stdout.strip() or 15)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', stumm, '-i', m, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
                            '-af', 'volume=0.8,afade=t=in:d=0.3,afade=t=out:st=%.2f:d=1.5' % max(0, lang - 1.5), '-shortest', out + '.tmp.mp4'], check=True)
            os.remove(stumm)
        else:
            os.replace(stumm, out + '.tmp.mp4')
        os.replace(out + '.tmp.mp4', out)
    # nur die letzten 3 Türchen-Videos aufheben
    for alt in sorted(glob.glob(os.path.join(ziel, '*-advent.mp4')))[:-3]: os.remove(alt)
