# SPERRFEUER

Ein Ego-Shooter mit vier großen Karten, komplett in Blender gebaut: Modelle, Animationen, Klänge und das Spiel selbst. Zwei Teams, WARDEN und ROTLAUF, gegen Bots oder mit Freunden.

| Wüstenstadt | Eisstation |
|---|---|
| ![Marktplatz mit Karawanserei](bilder/sand.jpg) | ![Forschungsstation auf dem Gletscher](bilder/eis.jpg) |

| Dschungelruine | Talsperre |
|---|---|
| ![Forscherlager im Urwald](bilder/ruine.jpg) | ![Der Hof vor dem Krafthaus](bilder/hof.jpg) |

- vier Karten: Wüstenstadt, Eisstation, Dschungelruine und Talsperre, viele Gegenstände gehen kaputt
- geschützte Startzonen: Die Gegner kommen dort nicht hinein
- 12 Waffen mit eigenen Nachlade- und Wechselanimationen
- Bots in drei Stärken
- zusammen spielen im WLAN, automatisch gefunden oder per Code
- Tastatur und Maus oder PlayStation-Controller

![Die Figuren](bilder/figuren.jpg)

**Spielen:** Installation, Mehrspieler und Steuerung stehen in der [Anleitung](ANLEITUNG.md). Die fertige App ist zu groß für das Repository und wird als ZIP weitergegeben.

## Aus dem Quellcode starten

Du brauchst einen Mac mit Apple-Chip und [Blender 5.3](https://www.blender.org/download/) im Ordner Programme.

```bash
./spielen.command
```

Beim ersten Start wird die Spielszene `spiel.blend` gebaut, das dauert ein paar Sekunden. Sie liegt nicht im Repository, weil sie größer ist als die 100 MB, die GitHub je Datei erlaubt.

## App bauen

Dafür braucht es zusätzlich die Xcode Command Line Tools.

```bash
app/bauen.sh --zip
```

App und ZIP landen im Ordner `fertig.noindex/neu`. Das Skript überschreibt nichts, ein anderer Ordner geht mit `ZIEL=neu app/bauen.sh --zip`.

## Aufbau

| Ort | Inhalt |
|---|---|
| `spiel/kern.py`, `bots.py` | Regeln, Kollision, Bots |
| `spiel/karte*.py`, `kartenbau.py` | Grundrisse der vier Karten und der Baukasten dafür |
| `spiel/karten_bauen.py`, `deko_*.py` | Aussehen der neuen Karten, backt das Licht |
| `spiel/karte_schlank.py` | danach: packt Himmel kleiner, teilt große Karten auf zwei Dateien |
| `spiel/ansicht.py`, `sturz.py` | Hände, Figuren, Stürze |
| `spiel/netz.py` | Mehrspieler und eigener Server |
| `spiel/spiel.py`, `menue.py`, `pad.py` | Spielablauf, Menüs, Controller |
| `spiel/*_bauen.py` | bauen Karte, Waffen, Arme und Figuren nach `spiel/teile` |
| `app/` | macht daraus eine Mac-App |

## Prüfen

```bash
python3 spiel/test_kern.py
```

```bash
python3 spiel/test_bots.py
```

Eine Karte prüfen, hier die Wüstenstadt (`sand`, `eis`, `ruine` oder `talsperre`): Startzone dicht, keiner schaut hinein, Bots bleiben nicht hängen.

```bash
python3 spiel/test_karten.py sand
```

```bash
python3 spiel/test_netz.py
```

Die Abläufe in `spiel/pruefungen` steuern das echte Spielfenster.

## Noch nicht getestet

- ein echter PlayStation-Controller (bisher nur ein simulierter)
- zwei getrennte Computer in einem echten WLAN (bisher zwei Fenster auf einem Mac)
- der erste Start auf einem fremden Mac

## Lizenzen

Die App enthält ein unverändertes Blender (GNU GPL 3), siehe [LIZENZEN.txt](app/LIZENZEN.txt).
