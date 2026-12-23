# Wichtig beim Bearbeiten

Kurzregeln für alle, die an dieser Website arbeiten, auch für KI-Werkzeuge. Aufbau und Befehle stehen in der [README](README.md).

## Dieses Repository ist öffentlich

- Nie hochladen: Straße, Telefonnummer, Geburtsdatum, Zeugnisse, Ausweise, Originalfotos, Interna früherer Arbeitgeber. Auch gelöschte Dateien bleiben in der Git-Historie sichtbar.
- Öffentlich sind nur Name, Wohnort Zirl, E-Mail und LinkedIn.
- Die Lebenslauf-PDFs in `site/assets/docs/` sind Web-Versionen ohne private Angaben. Beim Austauschen den Dateinamen beibehalten und vorher den Kopfbereich kontrollieren.
- Commits nur mit der anonymen GitHub-Adresse (`…@users.noreply.github.com`). Auf einem neuen PC zuerst `git config user.email` einstellen.

## Ablauf

1. `git pull`, bevor du anfängst.
2. Ändern und lokal ansehen, am Computer und in Handybreite.
3. Push auf `main`. **Damit ist die Änderung sofort öffentlich.**
4. Unter „Actions“ nachsehen, ob der Lauf grün ist. Bricht er mit „No artifacts found“ ab, den Workflow neu starten.
5. Browser zeigen bis zu zehn Minuten lang noch die alte Version.

## Inhalt

- Jede Änderung auf Deutsch **und** Englisch: `site/index.html` und `site/en/index.html`. Die Sprungmarken heißen unterschiedlich, zum Beispiel `#werdegang` und `#career`.
- Nur belegte Angaben.
- Aktuell halten: „Verfügbar ab Jänner 2027“, der Stand der Masterarbeit und das Studienende 07/2027.

## Bilder

- Fotos immer mit `tools/fotos.py` aufbereiten, das entfernt den Aufnahmeort. Danach `--pruefen` ausführen und einen Alternativtext ergänzen.
- `vorschau-de.jpg` und `vorschau-en.jpg` (1200 × 630) erscheinen beim Teilen des Links. Bei neuem Porträt oder Leitsatz ebenfalls erneuern.

## Gestaltung und Technik

- Reines HTML und CSS, kein Framework, kein JavaScript.
- Keine Cookies, keine Analysewerkzeuge, keine fremden Dienste oder Schrift-Server. Das sichert der Datenschutztext im Impressum zu. Wer daran etwas ändert, muss auch diesen Text anpassen.
- Signalorange nur für Links, Stationen und Orte auf der Karte.
- Die Quellenangabe zu den Höhenlinien im Impressum ist Pflicht und muss bleiben.
- **Zeitstrahl:** `--a` und `--b` sind Anfang und Ende in Monaten ab Juli 2020 (Juli 2020 = 0). Die Achse umfasst 85 Monate. Reicht eine Station über Juli 2027 hinaus, muss die 85 in `style.css` überall angepasst werden. Bis 960 px Breite läuft er senkrecht, darüber waagrecht, also beide Ansichten prüfen.
