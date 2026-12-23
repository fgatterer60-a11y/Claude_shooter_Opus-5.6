#!/bin/bash
# Baut SPERRFEUER.app aus dem Spiel und einem installierten Blender 5.3.
#   app/bauen.sh          nur die App
#   app/bauen.sh --zip    App und SPERRFEUER-mac.zip zum Weitergeben
# Das Skript loescht nichts: Liegt schon eine App oder ein ZIP im Zielordner, bricht es ab. (.noindex: Spotlight zeigt Baustaende nicht an)
# Anderer Zielordner: ZIEL=neu app/bauen.sh --zip
set -eu
cd "$(dirname "$0")/.."
BL="${BLENDER_APP:-/Applications/Blender.app}"
ZIEL="${ZIEL:-fertig.noindex/neu}"
A="$ZIEL/SPERRFEUER.app"
C="$A/Contents"

if [ ! -d "$BL" ]; then echo "Blender fehlt: $BL"; exit 1; fi
if [ -e "$A" ]; then echo "$A gibt es schon. Bitte zuerst in den Papierkorb legen."; exit 1; fi
if [ "${1:-}" = "--zip" ] && [ -e "$ZIEL/SPERRFEUER-mac.zip" ]; then echo "$ZIEL/SPERRFEUER-mac.zip gibt es schon. Bitte zuerst in den Papierkorb legen."; exit 1; fi

if [ ! -f spiel.blend ]; then
  echo "Baue die Spielszene ..."
  "$BL/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python spiel/szene_bauen.py
fi

mkdir -p "$C/MacOS" "$C/Resources/spiel/teile"
clang -O2 -Wall -mmacosx-version-min=13.0 -arch arm64 -o "$C/MacOS/SPERRFEUER" app/start.c
cp app/Info.plist "$C/"
cp app/LIZENZEN.txt "$C/Resources/"
# Spielszene ohne die Ordnerpfade dieses Rechners
HOME=/private/tmp "$BL/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python app/pfade_saeubern.py -- "$C/Resources" spiel.blend | grep "SAUBER\|FEHLER"
[ -f "$C/Resources/spiel.blend" ]
for m in kern kartenbau karte karte_sand karte_eis karte_ruine karten bots ansicht sturz pad maus netz menue spiel; do cp "spiel/$m.py" "$C/Resources/spiel/"; done
cp spiel/teile/*.json spiel/teile/*.npz "$C/Resources/spiel/teile/"

I="$(mktemp -d)/s.iconset"
mkdir "$I"
for g in 16 32 128 256 512; do
  sips -z $g $g app/symbol.png --out "$I/icon_${g}x${g}.png" >/dev/null
  sips -z $((g*2)) $((g*2)) app/symbol.png --out "$I/icon_${g}x${g}@2x.png" >/dev/null
done
iconutil -c icns "$I" -o "$C/Resources/SPERRFEUER.icns"

# Blender kommt nicht als eigene App hinein, sondern als Spielkern von SPERRFEUER
ditto "$BL/Contents/MacOS/Blender" "$C/MacOS/SPERRFEUER-Spiel"
for d in "$BL"/Contents/Resources/5.* "$BL/Contents/Resources/lib" "$BL/Contents/Resources/text"; do ditto "$d" "$C/Resources/$(basename "$d")"; done
codesign --force -s - -i spiel.sperrfeuer.kern "$C/MacOS/SPERRFEUER-Spiel"
codesign --force -s - "$A"
codesign --verify --deep --strict "$A" && echo "Signatur in Ordnung"
du -sh "$A"

if [ "${1:-}" = "--zip" ]; then
  ditto -c -k --keepParent "$A" "$ZIEL/SPERRFEUER-mac.zip"
  ls -lh "$ZIEL/SPERRFEUER-mac.zip"
fi
