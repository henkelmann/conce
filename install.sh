#!/usr/bin/env bash
# CONCE-Installer: macht den Skill `conce`, die mitgelieferten Skills (Matt Pocock) und die Befehle
# global in OpenCode (und optional Claude Code) verfügbar.
#
#   ./install.sh                 # aus geklontem Repo, verlinkt (Updates per git pull)
#   ./install.sh --copy          # kopiert statt zu verlinken
#   ./install.sh --claude        # zusätzlich für Claude Code (~/.claude)
#   ./install.sh --no-vendor     # ohne Matt-Pocock-Skills
#   ./install.sh --uninstall     # entfernt alles, was dieser Installer angelegt hat
#
# Remote: curl -fsSL https://raw.githubusercontent.com/henkelmann/conce/main/install.sh | bash
set -euo pipefail

REPO_URL="${CONCE_REPO:-https://github.com/henkelmann/conce.git}"
HOME_DIR="${CONCE_HOME:-$HOME/.conce}"
OC_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
CL_DIR="$HOME/.claude"
BIN_DIR="$HOME/.local/bin"
MODE=link; CLAUDE=0; VENDOR=1; UNINSTALL=0

for a in "$@"; do
  case "$a" in
    --copy) MODE=copy ;;
    --claude) CLAUDE=1 ;;
    --no-vendor) VENDOR=0 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "Unbekannte Option: $a"; exit 1 ;;
  esac
done

# Quelle bestimmen: lokales Repo oder klonen nach ~/.conce
SRC="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ ! -f "$SRC/skills/conce/SKILL.md" ]; then
  if [ -d "$HOME_DIR/.git" ]; then git -C "$HOME_DIR" pull --ff-only -q
  else git clone -q "$REPO_URL" "$HOME_DIR"; fi
  SRC="$HOME_DIR"
fi

MARK=".conce-installed"
targets_skills=("$OC_DIR/skills"); targets_cmds=("$OC_DIR/commands")
if [ $CLAUDE = 1 ]; then targets_skills+=("$CL_DIR/skills"); targets_cmds+=("$CL_DIR/commands"); fi

place() { # place <quelle> <ziel>
  local src="$1" dst="$2"
  if [ -L "$dst" ]; then
    case "$(readlink "$dst")" in
      "$SRC"/*|"$HOME_DIR"/*) rm "$dst" ;;
      *) echo "  übersprungen (fremder Link): $dst -> $(readlink "$dst")"; return ;;
    esac
  elif [ -e "$dst" ]; then
    if [ -d "$dst" ] && [ -f "$dst/$MARK" ]; then rm -rf "$dst"
    else echo "  übersprungen (existiert, nicht von CONCE): $dst"; return; fi
  fi
  if [ $MODE = link ]; then ln -s "$src" "$dst"
  else cp -R "$src" "$dst"; [ -d "$dst" ] && touch "$dst/$MARK"; fi
}

remove_ours() { # entfernt nur Symlinks ins Repo bzw. markierte Kopien
  local dst="$1"
  if [ -L "$dst" ]; then case "$(readlink "$dst")" in "$SRC"/*|"$HOME_DIR"/*) rm "$dst" ;; esac
  elif [ -d "$dst" ] && [ -f "$dst/$MARK" ]; then rm -rf "$dst"; fi
}

skill_dirs() {
  find "$SRC/skills/conce" -maxdepth 0
  if [ $VENDOR = 1 ]; then find "$SRC/skills/vendor" -name SKILL.md -exec dirname {} \; ; fi
}

if [ $UNINSTALL = 1 ]; then
  for t in "${targets_skills[@]}"; do
    [ -d "$t" ] && for d in "$t"/*; do remove_ours "$d"; done
  done
  for t in "${targets_cmds[@]}"; do
    [ -d "$t" ] && for f in "$t"/*.md; do [ -e "$f" ] || [ -L "$f" ] && remove_ours "$f"; done
  done
  remove_ours "$BIN_DIR/conce"
  echo "CONCE entfernt. (Repo unter $SRC bleibt bestehen.)"
  exit 0
fi

command -v python3 >/dev/null || { echo "python3 wird benötigt."; exit 1; }

n=0
for t in "${targets_skills[@]}"; do
  mkdir -p "$t"
  while read -r d; do place "$d" "$t/$(basename "$d")"; n=$((n+1)); done < <(skill_dirs)
done
for t in "${targets_cmds[@]}"; do
  mkdir -p "$t"
  for f in "$SRC"/commands/*.md; do place "$f" "$t/$(basename "$f")"; done
done

mkdir -p "$BIN_DIR"
chmod +x "$SRC/skills/conce/scripts/conce.py" "$SRC/bin/conce"
place "$SRC/bin/conce" "$BIN_DIR/conce"

echo "CONCE installiert ($MODE) aus $SRC"
echo "  Skills:   ${targets_skills[*]}"
echo "  Befehle:  ${targets_cmds[*]}"
echo "  CLI:      $BIN_DIR/conce"
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) echo "  Hinweis: $BIN_DIR zum PATH hinzufügen, um 'conce' direkt aufzurufen." ;; esac
echo
echo "Los geht's: Ordner anlegen, OpenCode darin starten und '/conce' eingeben."
