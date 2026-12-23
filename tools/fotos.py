"""Bereitet Fotos für die Website auf.

Aufruf:
  python tools/fotos.py <Originalfoto> <Name> [--format 4:5] [--mitte 0.5,0.4]
  python tools/fotos.py --pruefen

Beispiel:
  python tools/fotos.py "D:/Fotos/IMG_1234.jpg" bruessel-bahnhof --format 3:2

Das Original wird nur gelesen. In site/assets/img/ entstehen verkleinerte
WebP-Dateien (<name>-480.webp usw.) ohne Aufnahmeort, Datum und Kameradaten.
--pruefen kontrolliert alle Bilder der Website auf solche Daten.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

ZIEL = Path(__file__).resolve().parent.parent / "site/assets/img"
BREITEN = (480, 960, 1600)


def nach_srgb(bild):
    """Farbprofil (z. B. Display P3 vom Handy) in sRGB umrechnen."""
    profil = bild.info.get("icc_profile")
    if not profil:
        return bild.convert("RGB")
    from io import BytesIO
    return ImageCms.profileToProfile(
        bild, ImageCms.ImageCmsProfile(BytesIO(profil)),
        ImageCms.createProfile("sRGB"), outputMode="RGB")


def aufbereiten(quelle, name, verhaeltnis, mitte):
    if quelle.suffix.lower() in (".heic", ".heif"):
        import pillow_heif
        pillow_heif.register_heif_opener()
    bild = nach_srgb(ImageOps.exif_transpose(Image.open(quelle)))
    if verhaeltnis:
        b, h = (int(t) for t in verhaeltnis.split(":"))
        breite = min(bild.width, bild.height * b // h)
        bild = ImageOps.fit(bild, (breite, breite * h // b), centering=mitte)
    # Neues Bild nur aus den Bildpunkten: keine Metadaten können mitkommen
    sauber = Image.new("RGB", bild.size)
    sauber.paste(bild)

    breiten = [b for b in BREITEN if b <= sauber.width] or [sauber.width]
    ZIEL.mkdir(parents=True, exist_ok=True)
    for b in breiten:
        h = round(sauber.height * b / sauber.width)
        datei = ZIEL / f"{name}-{b}.webp"
        sauber.resize((b, h), Image.Resampling.LANCZOS).save(datei, quality=80, method=6)
        print(f"{datei.name}: {b} x {h}, {datei.stat().st_size / 1024:.0f} KB")


def pruefen():
    fehler = 0
    bilder = [p for p in ZIEL.rglob("*") if p.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png")]
    for p in bilder:
        with Image.open(p) as bild:
            funde = [k for k in ("exif", "xmp", "XML:com.adobe.xmp") if bild.info.get(k)]
            if funde or len(bild.getexif()):
                fehler += 1
                print(f"ACHTUNG {p.name}: enthält Metadaten {funde}")
    print(f"{len(bilder)} Bilder geprüft, {fehler} mit Metadaten")
    return fehler


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Fotos für die Website aufbereiten")
    a.add_argument("quelle", nargs="?", type=Path)
    a.add_argument("name", nargs="?")
    a.add_argument("--format", help="Seitenverhältnis, z. B. 4:5")
    a.add_argument("--mitte", default="0.5,0.5", help="Bildmitte beim Zuschnitt, 0 bis 1")
    a.add_argument("--pruefen", action="store_true")
    o = a.parse_args()
    if o.pruefen:
        sys.exit(1 if pruefen() else 0)
    if not (o.quelle and o.name):
        a.error("Originalfoto und Name angeben oder --pruefen verwenden")
    aufbereiten(o.quelle, o.name, o.format, tuple(float(t) for t in o.mitte.split(",")))
