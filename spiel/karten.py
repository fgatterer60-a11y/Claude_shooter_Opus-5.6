"""Alle Karten des Spiels. Eine neue Karte: Datei karte_<name>.py mit M=neu(...) und hier eintragen."""
import karte,karte_sand,karte_eis,karte_ruine
from kartenbau import FUSS
KARTEN={m.M.id:m.M for m in(karte_sand,karte_eis,karte_ruine,karte)}
VORGABE='sand'
