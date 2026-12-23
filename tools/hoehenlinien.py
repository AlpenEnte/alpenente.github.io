"""Erzeugt die Höhenlinien-Grafik für den Startbereich.

Aufruf:  python tools/hoehenlinien.py <Ordner für Rohdaten>

Lädt offene Höhendaten (Terrain Tiles, Format "terrarium") für das Inntal
zwischen Zirl und Innsbruck, berechnet daraus Höhenlinien und schreibt
site/assets/img/hoehenlinien.svg.

Datengrundlage: Digitales Geländemodell Österreich (data.gv.at, CC BY 3.0 AT)
und EU-DEM (Copernicus). Die Quellenangabe steht im Impressum der Website.
"""
import math
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageMath

ZOOM = 12
WEST, SUED, OST, NORD = 11.10, 47.19, 11.52, 47.36
STUFE, HAUPTSTUFE = 100, 500  # Meter
SKALA = 4                     # Rasterzelle -> SVG-Einheiten
ZIEL = Path(__file__).resolve().parent.parent / "site/assets/img/hoehenlinien.svg"
URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

# Bekannte Punkte, um Lage und Höhe zu kontrollieren und zu beschriften
ORTE = {
    "Zirl": (47.2736, 11.2397),
    "Innsbruck": (47.2685, 11.3933),
    "Großer Solstein": (47.3003, 11.3139),
    "Hafelekarspitze": (47.3128, 11.3867),
    "Patscherkofel": (47.2088, 11.4606),
}


def kachel(lat, lon):
    n = 2 ** ZOOM
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return (lon + 180) / 360 * n, y


def lade_hoehen(cache):
    x0, y0 = kachel(NORD, WEST)
    x1, y1 = kachel(SUED, OST)
    spalten = range(int(x0), int(x1) + 1)
    zeilen = range(int(y0), int(y1) + 1)
    cache.mkdir(parents=True, exist_ok=True)

    def hole(xy):
        datei = cache / f"{ZOOM}_{xy[0]}_{xy[1]}.png"
        if not datei.exists():
            url = URL.format(z=ZOOM, x=xy[0], y=xy[1])
            datei.write_bytes(urllib.request.urlopen(url, timeout=30).read())
        return xy, Image.open(datei).convert("RGB")

    mosaik = Image.new("RGB", (len(spalten) * 256, len(zeilen) * 256))
    with ThreadPoolExecutor(6) as pool:
        for (x, y), bild in pool.map(hole, [(x, y) for x in spalten for y in zeilen]):
            mosaik.paste(bild, ((x - spalten[0]) * 256, (y - zeilen[0]) * 256))

    ox, oy = (x0 - spalten[0]) * 256, (y0 - zeilen[0]) * 256
    breite, hoehe = round((x1 - x0) * 256), round((y1 - y0) * 256)
    r, g, b = mosaik.split()
    meter = ImageMath.lambda_eval(
        lambda a: a["float"](a["r"]) * 256 + a["float"](a["g"])
        + a["float"](a["b"]) / 256 - 32768, r=r, g=g, b=b)
    kasten = (ox, oy, ox + breite, oy + hoehe)
    # Halbieren mit Lanczos glättet das Rauschen, ohne Grate zu verlieren
    grob = meter.resize((breite // 2, hoehe // 2), Image.Resampling.LANCZOS, box=kasten)
    glatt = grob.resize((breite // 4, hoehe // 4), Image.Resampling.BOX)
    return glatt.resize(grob.size, Image.Resampling.BICUBIC), grob, (x0, y0, x1, y1)


def linien(z, w, h, stufe):
    """Marching Squares, Segmente über gemeinsame Kanten zu Linien verbunden."""
    nachbarn = {}

    def verbinde(a, b):
        nachbarn.setdefault(a, []).append(b)
        nachbarn.setdefault(b, []).append(a)

    for y in range(h - 1):
        for x in range(w - 1):
            a, b, c, d = z[y][x], z[y][x + 1], z[y + 1][x + 1], z[y + 1][x]
            k = (a > stufe) | (b > stufe) << 1 | (c > stufe) << 2 | (d > stufe) << 3
            if k in (0, 15):
                continue
            o, re, u, li = (x, y, 0), (x + 1, y, 1), (x, y + 1, 0), (x, y, 1)
            for s in {1: ((li, o),), 2: ((o, re),), 3: ((li, re),), 4: ((re, u),),
                      5: ((li, o), (re, u)), 6: ((o, u),), 7: ((li, u),), 8: ((li, u),),
                      9: ((o, u),), 10: ((o, re), (li, u)), 11: ((re, u),),
                      12: ((li, re),), 13: ((o, re),), 14: ((li, o),)}[k]:
                verbinde(*s)

    def punkt(kante):
        x, y, senkrecht = kante
        a = z[y][x]
        b = z[y + 1][x] if senkrecht else z[y][x + 1]
        t = (stufe - a) / (b - a)
        return (x, y + t) if senkrecht else (x + t, y)

    offen = set(nachbarn)
    # Erst Linien, die am Kartenrand enden, danach geschlossene Ringe
    for start in sorted(nachbarn, key=lambda k: len(nachbarn[k])):
        if start not in offen:
            continue
        weg, aktuell = [start], start
        offen.discard(start)
        while True:
            naechste = [n for n in nachbarn[aktuell] if n in offen]
            if not naechste:
                break
            aktuell = naechste[0]
            offen.discard(aktuell)
            weg.append(aktuell)
        ring = len(weg) > 2 and start in nachbarn[aktuell]
        yield [punkt(k) for k in weg], ring


def vereinfache(p, toleranz):
    """Douglas-Peucker, iterativ."""
    behalte = {0, len(p) - 1}
    stapel = [(0, len(p) - 1)]
    while stapel:
        i, j = stapel.pop()
        (x1, y1), (x2, y2) = p[i], p[j]
        laenge = math.hypot(x2 - x1, y2 - y1)
        weit, wo = 0, None
        for k in range(i + 1, j):
            x, y = p[k]
            d = (abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / laenge
                 if laenge else math.hypot(x - x1, y - y1))
            if d > weit:
                weit, wo = d, k
        if weit > toleranz:
            behalte.add(wo)
            stapel += [(i, wo), (wo, j)]
    return [p[i] for i in sorted(behalte)]


def pfad(punkte, ring):
    q = [(round(x * SKALA), round(y * SKALA)) for x, y in punkte]
    teile = [f"M{q[0][0]} {q[0][1]}l"]
    teile.append(" ".join(f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(q, q[1:]) if a != b))
    return "".join(teile).replace(" -", "-") + ("z" if ring else "")


def main():
    cache = Path(sys.argv[1])
    glatt, genau, (x0, y0, x1, y1) = lade_hoehen(cache)
    w, h = glatt.size
    werte = list(glatt.get_flattened_data() if hasattr(glatt, "get_flattened_data") else glatt.getdata())
    z = [werte[i * w:(i + 1) * w] for i in range(h)]

    fein, haupt = [], []
    for stufe in range(STUFE * math.ceil(min(werte) / STUFE), int(max(werte)) + 1, STUFE):
        ziel = haupt if stufe % HAUPTSTUFE == 0 else fein
        for punkte, ring in linien(z, w, h, stufe):
            if len(punkte) >= 14:
                ziel.append(pfad(vereinfache(punkte, 0.32), ring))

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * SKALA} {h * SKALA}" '
           f'fill="none" stroke-linejoin="round">'
           f'<path stroke="#b9c8bb" stroke-width="2" d="{"".join(fein)}"/>'
           f'<path stroke="#8fa895" stroke-width="3.4" d="{"".join(haupt)}"/></svg>')
    ZIEL.write_text(svg, encoding="utf-8")
    print(f"{ZIEL.name}: {len(svg) / 1024:.0f} KB, viewBox 0 0 {w * SKALA} {h * SKALA}, "
          f"Höhen {min(werte):.0f} bis {max(werte):.0f} m")

    gw, gh = genau.size
    for name, (lat, lon) in ORTE.items():
        kx, ky = kachel(lat, lon)
        fx, fy = (kx - x0) / (x1 - x0), (ky - y0) / (y1 - y0)
        px, py = int(fx * gw), int(fy * gh)
        umfeld = genau.crop((px - 5, py - 5, px + 6, py + 6)).getextrema()
        print(f"{name}: x={fx * w * SKALA:.0f} y={fy * h * SKALA:.0f}, "
              f"Höhe {genau.getpixel((px, py)):.0f} m, im Umfeld bis {umfeld[1]:.0f} m")


if __name__ == "__main__":
    main()
