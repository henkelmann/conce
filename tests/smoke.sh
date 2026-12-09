#!/usr/bin/env bash
# Schnelltest: legt ControlCenter + Projekt + private Meetings-Ablage an, meldet an, sammelt ein.
set -euo pipefail
C="$(cd "$(dirname "$0")/.." && pwd)/bin/conce"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
"$C" init "$T/cc" --name "Mein ControlCenter" --type controlcenter --owner "Erika Muster" --purpose "Steuerung meines Bereichs."
"$C" init "$T/p1" --name "Projekt Alpha" --owner "Max Beispiel" --purpose "Neues CMS einführen."
"$C" init "$T/jf" --name "1:1 Max" --type meetings --visibility private --owner "Erika Muster"
sed -i.bak 's/^ampel: grau/ampel: gelb/; s/^bedarf: –/bedarf: Budgetfreigabe bis Q1/' "$T/p1/STATUS.md"
printf '| A-001 | Lastenheft schreiben | Max Beispiel | – | 2026-12-20 | offen | Kickoff |\n' >> "$T/p1/05_Arbeitsunterlagen/Register/Aufgaben.md"
"$C" module add okr --dir "$T/p1"
"$C" status "$T/p1"
cd "$T/cc"
"$C" register add ../p1
"$C" register add ../jf
"$C" register list
"$C" collect
grep -q "Projekt Alpha" 00_UEBERSICHT.md
grep -q "🔒" 00_UEBERSICHT.md
grep -q "A-001" 00_UEBERSICHT.md
! grep -q "1:1 Max.*Lastenheft" 00_UEBERSICHT.md
"$C" module list --dir "$T/p1" >/dev/null
echo "OK: Smoke-Test bestanden"
