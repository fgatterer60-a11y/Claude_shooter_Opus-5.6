#!/bin/zsh
# SPERRFEUER starten (Doppelklick). Zusaetze: --gegner 2 --stufe leicht|mittel|schwer  --ziel 15  --fenster
cd "$(dirname "$0")" || exit 1
B=/Applications/Blender.app/Contents/MacOS/Blender
[ -x "$B" ] || B=$(command -v blender)
[ -x "$B" ] || { echo "Blender wurde nicht gefunden."; read -r; exit 1; }
if [ ! -f spiel.blend ]; then
  echo "Baue die Spielszene, das dauert ein paar Sekunden ..."
  "$B" -b --factory-startup --python-exit-code 1 --python spiel/szene_bauen.py || { echo "Das hat nicht geklappt."; read -r; exit 1; }
fi
exec "$B" --factory-startup spiel.blend --python spiel/spiel.py -- "$@"
