# SPERRFEUER installieren und spielen

## Was du brauchst

- einen Mac mit Apple-Chip (M1 oder neuer) und macOS 13 oder neuer
- etwa 2 GB freien Platz
- Blender musst du nicht installieren, es steckt in der App

## Installieren

1. `SPERRFEUER-mac.zip` herunterladen oder dir schicken lassen und doppelklicken.
2. `SPERRFEUER.app` in den Ordner **Programme** ziehen.
3. Die App doppelklicken. Beim ersten Mal meldet macOS, dass es die App nicht prüfen kann, weil sie nicht aus dem App Store kommt.
4. **Systemeinstellungen → Datenschutz & Sicherheit** öffnen, ganz nach unten scrollen und bei SPERRFEUER auf **Dennoch öffnen** klicken. Das ist nur einmal nötig. Mach das nur, wenn du die Datei direkt von jemandem hast, dem du vertraust.
5. Fragt macOS nach dem **lokalen Netzwerk** oder nach **eingehenden Verbindungen**, erlaube beides. Sonst findet ihr euch im WLAN nicht.

## Karte und Startzone

Die Karte wählst du vor der Runde unter **SPIELEN** oder als Gastgeber im Warteraum unter **KARTE UND REGELN**. Es gibt Wüstenstadt, Eisstation, Dschungelruine und Talsperre.

Jedes Team startet in einer eigenen Zone hinter einer Mauer. Durch die Tore in deiner Farbe kommst nur du mit deinem Team. Gegner werden dort aufgehalten.

## Zusammen spielen

Alle brauchen dieselbe Version des Spiels.

### Im gleichen WLAN

1. Eine Person klickt auf **ZUSAMMEN SPIELEN → SPIEL ERÖFFNEN**.
2. Die anderen klicken auf **ZUSAMMEN SPIELEN**. Das offene Spiel erscheint dort nach kurzer Zeit, ein Klick genügt.
3. Im Warteraum wählt der Gastgeber, ob ihr zusammen gegen Bots oder gegeneinander spielt, und klickt auf **STARTEN**. Freunde können auch später dazukommen.

### Mit Code

Erscheint das Spiel nicht in der Liste, gibt der Gastgeber den Code aus seinem Warteraum weiter (zum Beispiel `234XT`). Die anderen tippen ihn unter **ZUSAMMEN SPIELEN** ein und klicken auf **BEITRETEN**.

Der Code enthält die Netzwerkadresse des Gastgebers. Er hilft, wenn das WLAN nur die automatische Suche blockiert.

### Wenn auch der Code nicht geht

Manche WLANs (Schule, Hotel, Gastnetz) verbieten jede Verbindung zwischen zwei Geräten. Dagegen hilft auch der Code nicht. Dann:

1. Am Handy einen **persönlichen Hotspot** einschalten.
2. Alle Computer damit verbinden.
3. Neu eröffnen und den neuen Code verwenden.

### Über das Internet

Das geht nur mit etwas Aufwand, denn SPERRFEUER hat keinen eigenen Vermittlungsserver. Der Gastgeber muss im Router den **UDP-Port 47800** auf seinen Computer weiterleiten. Die anderen geben statt des Codes seine öffentliche Adresse ein, zum Beispiel `203.0.113.5:47800`.

Alternativ läuft auf einem Server mit Python 3 ein eigener Spielserver:

```bash
python3 spiel/netz.py --server --bots 3
```

## Steuerung

| Tastatur und Maus | PlayStation-Controller | |
|---|---|---|
| W A S D | linker Stick | gehen |
| Umschalt | L3 | sprinten |
| Maus | rechter Stick | umsehen |
| Maus links | R2 | schießen |
| Maus rechts oder E | L2 | zielen |
| Leertaste | ✕ | springen; vor einer Kante halten: hochziehen |
| Strg oder C | ○ | ducken; aus dem Sprint: rutschen |
| R | □ | nachladen |
| Q | △ | vorige Waffe |
| 1 … 0, T, G, Mausrad | L1 / R1 | Waffe wechseln |
| F | R3 | Waffe ansehen |
| Tab | Touchpad halten | Punktetafel |
| Esc | Options | Pause; dort auch Runde verlassen und Spiel beenden |

**Controller verbinden:** per USB-Kabel anstecken oder über Bluetooth koppeln. Zum Koppeln die **PS-Taste** und **Create** (PS4: **Share**) gedrückt halten, bis das Licht schnell blinkt, dann in den Systemeinstellungen unter **Bluetooth** verbinden.

Empfindlichkeit von Maus und Controller, Sichtfeld und Lautstärke stellst du unter **EINSTELLUNGEN** ein.

## Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| Die App öffnet sich nicht | Schritt 4 oben wiederholen |
| Freunde finden dein Spiel nicht | **Systemeinstellungen → Datenschutz & Sicherheit → Lokales Netzwerk**: SPERRFEUER einschalten. Ein VPN ausschalten |
| „Dieser Code stimmt nicht“ | Code vergleichen. Die Zeichen 0, 1, I und O kommen nie vor |
| Es ruckelt | andere Programme schließen, Netzteil anstecken |

## Deinstallieren

`SPERRFEUER.app` in den Papierkorb legen. Deine Einstellungen liegen in `~/Library/Application Support/SPERRFEUER`.
