# apps.rutoso.de

Öffentliche Seite und Update-Quelle des **RuToSo-AppStores**.
Es gibt keine Liste zum Pflegen: Webseite und AppStore lesen direkt die Ordner unter `apps/`.

## Aufbau

```
apps/
├── AppStore/                 ← der AppStore selbst (oben auf der Seite groß, aktualisiert sich hieraus)
│   ├── RuToSo-AppStore-2.1.1.apk
│   ├── icon.png
│   ├── beschreibung.txt
│   ├── neuigkeiten.txt
│   ├── package.txt           (de.rutoso.appstore2 – nicht ändern)
│   └── index.html            (App-Seite)
├── Main/                     ← Startseite
│   ├── Norrsken/
│   └── Tidkoll/
│       ├── Tidkoll-1.0.0.apk
│       ├── icon.png              (optional)
│       ├── package.txt           (optional, empfohlen)
│       ├── beschreibung.txt      (optional)
│       ├── neuigkeiten.txt       (optional)
│       ├── mindestversion.txt    (optional, Pflicht-Update)
│       ├── android.txt           (optional, z. B. 8.0 – ältere Android-Versionen bekommen einen Hinweis)
│       ├── bilder/               (optional, erscheinen auf der App-Seite)
│       └── index.html            (optional, eigene App-Seite – aus einem anderen App-Ordner kopieren)
├── 1 Zuhause/                ← Bereich (Tab), Zahl vorn = Reihenfolge
│   └── 1 Hemstyr/
└── Seite 2/                  ← zweite Seite, darin derselbe Aufbau
    └── Main/
```

- Dateiname immer `Name-1.2.3.apk`. Die neueste Version gewinnt, ältere werden nie installiert.
- Ein Ordner `RTS` wird hier ignoriert. RTS gibt es nur im privaten Repo.
- Ein Bereich mit demselben Namen im privaten Repo wird in der App mit diesem zusammengelegt.

## Neue Version veröffentlichen

APK mit Versionsnummer in den App-Ordner legen und `neuigkeiten.txt` ergänzen. Fertig.
Ältere APKs nach ein paar Versionen löschen (siehe [Anleitung](anleitung.html)), damit das Repo klein bleibt.

Jede App braucht einen festen Signaturschlüssel, sonst scheitern spätere Updates.

## App-Liste (apps.json)

Die Webseite fragt nicht bei jedem Besuch die GitHub-API ab (die erlaubt ohne Anmeldung nur 60 Abfragen pro Stunde und Netz).
Stattdessen legt der Workflow `.github/workflows/app-liste.yml` bei jeder Änderung unter `apps/` die Datei `apps.json` neu an.
Für jede APK trägt er dabei die SHA-256-Prüfsumme und den Fingerabdruck des Signaturzertifikats ein (Skript `.github/app-liste.py`);
die Webseite zeigt beides unter „Datei prüfen“ an. Bekannte APKs werden nicht neu berechnet.
Das passiert von selbst, auch beim Veröffentlichen aus den App-Repos. Die Datei nicht von Hand bearbeiten.

Fehlt `apps.json` oder lässt sie sich nicht laden, fragt die Seite ersatzweise die GitHub-API.
Von Hand neu erzeugen: im Reiter **Actions** „App-Liste aktualisieren“ → **Run workflow**.

## App-Seite

Jede App mit einer `index.html` im Ordner bekommt eine eigene Seite, z. B. apps.rutoso.de/apps/Main/Norrsken/.
Die Datei ist überall gleich: einfach aus einem anderen App-Ordner kopieren. Name, Symbol, Beschreibung, Download und Neuigkeiten liest sie selbst aus dem Ordner.
Kurzadresse auf rutoso.de (z. B. rutoso.de/app/Norrsken) gibt es im Repo rutoso-start im Ordner `app/`.

## Windows-Übersicht (`windows/index.html`)

apps.rutoso.de/windows zeigt alle Windows-Programme und den AppStore für Windows. Version, Größe, Download, Neuigkeiten
und Prüfsumme liest die Seite (`assets/windows.js`) aus der `version.json` im jeweiligen Ordner; bei Updates ist dort nichts zu tun.
**Neues Programm:** Ordner `windows/<name>/` anlegen und in `windows/index.html` einen `<article>`-Block kopieren.
`windows.html` leitet nur noch weiter (alte Links), die Anleitung zum AppStore liegt unter `windows/appstore/`.

## AppStore für Windows (`windows/`)

Liegt bewusst **nicht** unter `apps/`, damit er nicht in App-Liste, `apps.json` und Android-AppStore auftaucht.

```
windows/
└── version.json   ← Version, Dateiname, SHA-256, Größe, Neuigkeiten, dazu "pause"
```

**Seit 31.12.2026 pausiert** (Lizenz des Android SDK ungeklärt): ZIP entfernt, `"pause": true` blendet das Angebot auf der
Startseite aus. `version.json` bleibt liegen, installierte AppStores lesen sie beim Start. Zum Wieder-Anbieten ZIP hochladen,
`pause` entfernen und Übersicht sowie Anleitung auf den Stand vor der Pause zurückstellen.

Ohne Pause zeigt die Startseite am PC unter dem QR-Code zusätzlich „AppStore für Windows herunterladen“ (aus `version.json`).
Der Windows-AppStore liest beim Start `version.json` und bietet bei höherer Version „Jetzt aktualisieren“ an
(lädt die ZIP, prüft SHA-256, ersetzt seine Programmdateien).

**Neue Version veröffentlichen:** neue ZIP hochladen, in `version.json` `version`, `datei`, `sha256`, `groesse`,
`datum` und `neuigkeiten` anpassen. Ältere ZIPs können danach weg.

## Fjärrvy für Windows (`windows/fjaerrvy/`)

Remotedesktop-Verwaltung für Windows, eigene Seite unter apps.rutoso.de/windows/fjaerrvy/ (Kurzadresse rutoso.de/app/Fjaerrvy).

```
windows/fjaerrvy/
├── Fjaerrvy-1.0.0.exe   ← Download (einzelne .exe, .NET Framework 4.8)
├── version.json         ← Version, Dateiname, SHA-256, Größe; die App fragt sie bei „Nach Updates suchen“ ab
├── icon.png
└── index.html           ← Download-Seite
```

**Neue Version veröffentlichen:** neue .exe hochladen, in `version.json` `version`, `datei`, `sha256`, `groesse`,
`datum` und `neuigkeiten` anpassen. Ältere .exe-Dateien danach löschen.

## Hyllvy für Windows (`windows/hyllvy/`)

Datei-Explorer für Windows, eigene Seite unter apps.rutoso.de/windows/hyllvy/ (Kurzadresse rutoso.de/app/Hyllvy).

```
windows/hyllvy/
├── Hyllvy-1.6.0.exe     ← Download (einzelne .exe, 64-Bit)
├── version.json         ← Version, Dateiname, SHA-256, Größe; Hyllvy lädt damit neue Versionen selbst
├── icon.png
└── index.html           ← Download-Seite
```

**Neue Version veröffentlichen:** neue .exe hochladen, in `version.json` `version`, `datei`, `sha256`, `groesse`,
`datum` und `neuigkeiten` anpassen. Ältere .exe-Dateien danach löschen.

`windows/filvy/` gehört zum alten Namen (bis 1.2.0): Die Seite leitet weiter, `version.json` und die .exe bringen alte
Installationen über ihre eigene Update-Suche auf Hyllvy. Nicht löschen; bei neuen Versionen muss dort nichts geändert werden.

## Skärmvy für Windows (`windows/skaermvy/`)

Bildschirmfoto-Werkzeug für Windows, eigene Seite unter apps.rutoso.de/windows/skaermvy/ (Kurzadresse rutoso.de/app/Skaermvy).

```
windows/skaermvy/
├── Skaermvy-1.0.1.exe   ← Download (einzelne .exe, 64-Bit)
├── version.json         ← Version, Dateiname, SHA-256, Größe; Skärmvy lädt damit neue Versionen selbst
├── icon.png
└── index.html           ← Download-Seite
```

**Neue Version veröffentlichen:** neue .exe hochladen, in `version.json` `version`, `datei`, `sha256`, `groesse`,
`datum`, `neu` (ein Satz, zeigt die App) und `neuigkeiten` (Liste für die Webseite) anpassen. Ältere .exe-Dateien danach löschen.
