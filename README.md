# CONCE – ControlCenter

**Ziele nach unten, Status nach oben, Abstimmung auf Augenhöhe, unterstützt von AI-Agents.**

CONCE ist ein Toolset für AI-Agents wie [OpenCode](https://opencode.ai) und Claude Code. Damit legt jede Person, jedes Team und jedes Projekt eine **Ablage mit derselben einfachen Struktur** an: Status, offene Fragen, Entscheidungen, Aufgaben und Meetings. Ablagen lassen sich in einem **ControlCenter** anmelden, das ihren Status automatisch einsammelt. So arbeitet man gemeinsam über Teams, Ebenen und Firmengrenzen hinweg, ohne zentrale Plattform.

> Status: **0.1 – frühe Vorschau.** Feedback und Mitarbeit willkommen.

```
   ControlCenter (Führung)  ── registry.json ──┐  conce collect → 00_UEBERSICHT.md
          ▲ Status             │ Vorgaben       │
          │                    ▼                │
   Projekt A   Projekt B   Initiative C   1:1 (privat)
   conce.json · STATUS.md · Register (F/E/A) · Meetings
```

## Warum

- Status entsteht in der Projektarbeit, statt vor jedem Termin neu zusammengesucht zu werden.
- Entscheidungen, offene Fragen und Aufgaben haben feste IDs und gehen nicht verloren.
- Jede Ebene hat dieselbe Sicht auf ihren Bereich, und Vertrauliches bleibt privat.
- Alles liegt als Markdown und JSON vor. Das ist lesbar für Menschen und Agents und an keinen Hersteller gebunden.
- Es ist modular: Eigene Module oder externe Quellen per MCP lassen sich einbinden.

## Installation (OpenCode)

**Voraussetzungen:** [OpenCode](https://opencode.ai), `git`, `python3` (≥ 3.9). macOS oder Linux; unter Windows WSL nutzen.

```bash
git clone https://github.com/henkelmann/conce.git ~/.conce
~/.conce/install.sh
```

Oder in einem Schritt:

```bash
curl -fsSL https://raw.githubusercontent.com/henkelmann/conce/main/install.sh | bash
```

> Ist das Repo privat, funktioniert der `curl`-Weg nicht. Dann `git clone` mit Zugang (SSH oder `gh auth login`) nutzen.

Der Installer verlinkt:

| Was | Wohin |
|---|---|
| Skill `conce` und Skills von Matt Pocock (`grill-me`, `grill-with-docs`, `to-spec`, `handoff` …) | `~/.config/opencode/skills/` |
| Befehle `/conce`, `/conce-status`, `/aufgaben`, `/meeting`, `/offene-fragen`, `/entscheidungen`, `/grill-me` … | `~/.config/opencode/commands/` |
| CLI `conce` | `~/.local/bin/conce` |

Optionen: `--claude` (zusätzlich für Claude Code), `--copy` (kopieren statt verlinken), `--no-vendor` (ohne Pocock-Skills), `--uninstall`.

**Update:** `git -C ~/.conce pull` (bei Links genügt das; bei `--copy` danach `install.sh` erneut).

Bestehende Dateien mit gleichem Namen werden **nicht** überschrieben, sondern übersprungen und gemeldet.

## Schnellstart

```bash
mkdir -p ~/Ablagen/mein-controlcenter && cd ~/Ablagen/mein-controlcenter
opencode
```

In OpenCode:

```
/conce
```

Der Agent fragt nach Name, Zweck, Owner und Typ und legt die Ablage an. Danach geht es zum Beispiel so weiter:

```
/grill-with-docs Was soll mein ControlCenter leisten?
/conce register add ~/Ablagen/projekt-alpha
/conce-status
/meeting Status-Meeting vorbereiten
/aufgaben
```

Ohne Agent geht es auch über die CLI:

```bash
conce init ~/Ablagen/projekt-alpha --name "Projekt Alpha" --owner "Max Beispiel" --purpose "Neues CMS einführen."
conce init ~/Ablagen/cc --name "Mein ControlCenter" --type controlcenter
cd ~/Ablagen/cc && conce register add ../projekt-alpha && conce collect
```

## Bestehendes Projekt aufnehmen

Projekte, die schon eine ähnliche Struktur haben (Index, Register, Sessions), werden aufgenommen, ohne dass etwas Bestehendes geändert wird:

```
cd ~/Ablagen/mein-projekt && opencode
/conce bestehendes Projekt aufnehmen
```

Oder über die CLI:

```bash
conce adopt ~/Ablagen/mein-projekt --dry-run      # zeigt, was angelegt würde
conce adopt ~/Ablagen/mein-projekt --owner "Max Beispiel" --purpose "…"
```

`adopt` legt nur `conce.json`, `STATUS.md` und `Register/Aufgaben.md` an, falls sie fehlen. Der Agent füllt danach `STATUS.md` aus dem vorhandenen Index.

## Konzepte

| Begriff | Bedeutung |
|---|---|
| **Ablage** | Ordner mit `conce.json`. Typ `project` (Projekt, Initiative), `controlcenter` (eigene Steuerungssicht) oder `meetings` (z. B. 1:1, privat) |
| **ControlCenter** | Ablage mit `registry.json`. `conce collect` liest Status, offene Fragen und Aufgaben aller angemeldeten Ablagen und schreibt `00_UEBERSICHT.md` |
| **Register** | `Offene-Fragen.md` (F-NNN), `Entscheidungen.md` (E-NNN), `Aufgaben.md` (A-NNN): Tabellen mit festen IDs |
| **STATUS.md** | Status mit festen Kopf-Feldern (Ampel, Stand, Mission, Zusammenfassung, Bedarf, Objective) |
| **Modul** | Erweiterung mit Vorlagen und Agent-Anweisungen (eingebaut) oder MCP-Anbindung (extern) |
| **Sichtbarkeit** | `team`, `private`, `public`. Private Ablagen zeigt ein ControlCenter nur als 🔒 mit Anzahl offener Aufgaben |

### Struktur einer Ablage

```
conce.json                  Steckbrief (ID, Name, Typ, Owner, Module, Sichtbarkeit)
AGENTS.md / CLAUDE.md       Regeln für den Agent
00_INDEX.md                 Stand, nächste Schritte, Änderungsprotokoll
STATUS.md                   Status für übergeordnete ControlCenter     (Modul status)
01_Entscheidungsvorlage/  02_Diagramme/  03_Ist-Analyse/
04_Meetings/                Serien, Agenden, Protokolle                (Modul meetings)
05_Arbeitsunterlagen/
  Register/                 Offene-Fragen · Entscheidungen · Aufgaben
  Strategie/OKR.md          Vision, Mission, OKR, KPIs                 (Modul okr)
  GLOSSARY.md  adr/  Kontext/
06_Work/Sessions/           Agent Sessions
```

### Module

| Modul | Stand | Inhalt |
|---|---|---|
| `core` | stabil | Index, Register F/E, Glossar, ADRs, Sessions |
| `status` | stabil | `STATUS.md` zum Einsammeln |
| `tasks` | stabil | Aufgaben, eigene und delegierte |
| `meetings` | beta | Meeting-Serien, Vorlage, Meeting-Agent (`/meeting`) |
| `okr` | beta | Vision, Mission, Objectives, Key Results, KPIs |
| `organisation` | geplant | Teams, Produkte, Capabilities, Architektur |
| MCP-Module | Beispiel | externe Daten, z. B. Kennzahlen, Kalender, Tickets |

`conce module list` · `conce module add meetings` · Eigene Module: [docs/modules.md](docs/modules.md)

## Gemeinsam arbeiten

Ablagen liegen dort, wo das Team ohnehin arbeitet: in einem Git-Repo oder einem synchronisierten Ordner (Google Drive, OneDrive, SharePoint). Ein ControlCenter meldet sie über ihren lokalen Pfad an. Wer eine Ablage nicht sehen darf, sieht sie auch im ControlCenter nicht, denn die Rechte kommen von der Ablage selbst. Mehr dazu: [docs/architecture.md](docs/architecture.md).

## Roadmap

- [x] 0.1 Skill, CLI, Module core/status/tasks/meetings/okr, Register, Collect
- [ ] Meeting-Modul: Import bestehender Agenden, Transkripte, Sprache
- [ ] Remote-Register (Git-URL statt lokalem Pfad), Vorgaben nach unten verteilen
- [ ] Modul Organisation, Metriken über MCP
- [ ] Terminal-Oberfläche (TUI) und Web-Oberfläche auf denselben Dateien
- [ ] Gemini CLI und weitere Agents

## Mitmachen

Issues und Pull Requests sind willkommen. Hinweise für Entwickler: [AGENTS.md](AGENTS.md). Vor jedem Commit `tests/smoke.sh` ausführen.

## Lizenz

[MIT](LICENSE). Mitgelieferte Skills von Matt Pocock: MIT, siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
