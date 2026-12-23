# Portfolio Markus Faschang

Quellcode von [alpenente.github.io](https://alpenente.github.io): reines HTML und CSS, ohne Framework, Cookies oder Tracking.

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `site/index.html`, `site/en/index.html` | Startseite auf Deutsch und Englisch |
| `site/impressum.html`, `site/en/legal.html` | Impressum und Datenschutz |
| `site/assets/` | Stylesheet, Schriften, Bilder, Lebenslauf |
| `tools/fotos.py` | Verkleinert Fotos und entfernt Aufnahmeort und Kameradaten |
| `tools/hoehenlinien.py` | Berechnet die Höhenlinien aus offenen Geländedaten |

Nur der Ordner `site/` wird veröffentlicht. Jeder Push auf `main` startet das automatisch über GitHub Actions.

## Lokal ansehen

```
python -m http.server 8420 --directory site
```

Danach http://localhost:8420 öffnen.

## Foto ergänzen

```
python -m pip install Pillow pillow-heif
python tools/fotos.py "Pfad/zum/Original.jpg" kurzer-name --format 3:2
python tools/fotos.py --pruefen
```

Dieses Repository ist öffentlich. Originalfotos und persönliche Unterlagen gehören nicht hinein.

## Quellen

- Geländedaten: © offene Daten Österreichs, Digitales Geländemodell (DGM) Österreich, CC BY 3.0 AT. Produced using Copernicus data and information funded by the European Union, EU-DEM layers. Bezogen über Terrain Tiles auf AWS.
- Schriften: Barlow Semi Condensed und Atkinson Hyperlegible Next, SIL Open Font License 1.1 (Lizenztexte in `site/assets/fonts/`).
