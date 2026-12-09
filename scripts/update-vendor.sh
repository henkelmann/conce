#!/usr/bin/env bash
# Aktualisiert die mitgelieferten Skills von Matt Pocock aus github.com/mattpocock/skills.
set -euo pipefail
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git clone -q --depth 1 https://github.com/mattpocock/skills.git "$TMP/skills"
SHA="$(git -C "$TMP/skills" rev-parse --short HEAD)"
DST=skills/vendor/mattpocock
rm -rf "$DST/engineering" "$DST/productivity"
cp -R "$TMP/skills/skills/engineering" "$TMP/skills/skills/productivity" "$DST/"
cp "$TMP/skills/LICENSE" "$DST/LICENSE"
echo "Quelle: https://github.com/mattpocock/skills (Commit $SHA, $(date +%F))" > "$DST/SOURCE.txt"
echo "Aktualisiert auf $SHA. Bitte Änderungen prüfen (git diff) und committen."
