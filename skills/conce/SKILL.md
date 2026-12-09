---
name: CONCE
description: CONCE (ControlCenter) – legt Ablagen für Projekte, Initiativen, Meetings oder ein persönliches ControlCenter an, verwaltet Module (Status, Aufgaben, Meetings, OKR, MCP-Module), meldet Ablagen in einem Register an und sammelt deren Status, offene Fragen, Entscheidungen und Aufgaben ein. Verwenden, wenn der Nutzer eine Ablage oder ein ControlCenter einrichten, ein Projekt anmelden, den Status sehen, Aufgaben verwalten oder ein Meeting vorbereiten, führen oder nachbereiten will, oder wenn „conce“ erwähnt wird.
---

# CONCE

CONCE = **Con**trol **Ce**nter. Eine Ablage ist ein Ordner mit `conce.json` (Steckbrief). Ein **ControlCenter** ist eine Ablage vom Typ `controlcenter` mit `registry.json`, in der andere Ablagen angemeldet sind; es sammelt deren Status ein.

Werkzeug: `scripts/conce.py` (Python 3, nur Standardbibliothek). Aufruf immer mit absolutem Pfad aus dem Basisordner dieses Skills:

```bash
python3 "<skill-basisordner>/scripts/conce.py" <befehl> …
```

Ist `conce` im PATH (Installer legt `~/.local/bin/conce` an), geht auch `conce <befehl>`.

## Befehle

| Befehl | Zweck |
|---|---|
| `init [ZIEL] --name N --type project\|controlcenter\|meetings --owner O --purpose P [--modules a,b] [--visibility team\|private\|public]` | Ablage anlegen (überschreibt nie) |
| `adopt [ZIEL] [--name N] [--owner O] [--purpose P] [--type …] [--dry-run]` | Bestehenden Projektordner aufnehmen: legt nur `conce.json` und fehlende Moduldateien an, ändert nichts Vorhandenes |
| `status [ZIEL]` | Status, offene Fragen, Entscheidungen, Aufgaben einer Ablage |
| `module list\|add NAME\|remove NAME [--dir ZIEL]` | Module anzeigen und verwalten |
| `register list\|add PFAD\|remove ID [--registry DATEI]` | Ablagen im ControlCenter an- und abmelden |
| `collect [--registry DATEI] [--out DATEI]` | Status aller angemeldeten Ablagen nach `00_UEBERSICHT.md` |

## Ablauf: Ablage anlegen

1. Fragen (in einer Runde): Name, Zweck in ein bis zwei Sätzen, Owner, Typ (`project` für Projekte und Initiativen, `controlcenter` für die eigene Steuerungssicht, `meetings` für vertrauliche Serien wie 1:1), Zielordner (Standard: aktueller Ordner; nicht direkt im Home-Verzeichnis). Bei `meetings` Sichtbarkeit `private` empfehlen.
2. `module list` zeigen, wenn der Nutzer Module wählen will; sonst Standard je Typ.
3. `init` ausführen, Ausgabe zeigen.
4. In `05_Arbeitsunterlagen/Register/Offene-Fragen.md` erste Fragen zum Zweck eintragen (F-001 ff.: Problem und Erfolgskriterium, Umfang, Beteiligte, Vorgehen).
5. Anbieten: im übergeordneten ControlCenter anmelden (`register add`), Zielbild schärfen mit `/grill-with-docs`.

## Ablauf: Bestehendes Projekt aufnehmen

1. Ordner bestimmen (Standard: aktueller Ordner). `00_INDEX.md` und `AGENTS.md`/`CLAUDE.md` lesen, um Name, Zweck und Owner vorzuschlagen.
2. `adopt --dry-run` ausführen und zeigen, was angelegt würde. Bestätigen lassen.
3. `adopt` mit Name, Owner und Zweck ausführen.
4. `STATUS.md` aus dem Projekt füllen: Ampel aus dem Stand vorschlagen (bestätigen lassen), Zusammenfassung und nächste Schritte aus `00_INDEX.md`, Bedarf aus offenen Fragen an Vorgesetzte, Mission aus dem Projektzweck.
5. In `AGENTS.md` bzw. `CLAUDE.md` des Projekts einen kurzen Abschnitt „CONCE“ ergänzen: `conce.json`, `STATUS.md` (Pflege nach `modules/status/INSTRUCTIONS.md`), ggf. `Register/Aufgaben.md`. Sonst nichts an bestehenden Dateien ändern.
6. Im `00_INDEX.md` einen Eintrag im Änderungsprotokoll ergänzen.
7. Anbieten: im ControlCenter anmelden (`register add <Pfad>`).

## Ablauf: Status und Übersicht

- Einzelne Ablage: `status`. Danach bei Bedarf `STATUS.md` mit dem Nutzer aktualisieren (Regeln: `modules/status/INSTRUCTIONS.md`).
- ControlCenter: `collect`, dann `00_UEBERSICHT.md` lesen und zusammenfassen: rote und gelbe Ampeln zuerst, Bedarf von oben, überfällige Aufgaben, nicht erreichbare Ablagen.

## Module

Vor der Arbeit mit einem Modul dessen `INSTRUCTIONS.md` lesen:

- `modules/status/INSTRUCTIONS.md` – STATUS.md pflegen
- `modules/tasks/INSTRUCTIONS.md` – Aufgaben (A-NNN), eigene und delegierte
- `modules/meetings/INSTRUCTIONS.md` – Meeting-Agent: vorbereiten, führen, nachbereiten
- `modules/okr/` – Vision, Mission, OKR; Projekte verweisen über `objective` in STATUS.md
- MCP-Module (`type: mcp`): `module add` zeigt den Befehl zum Verbinden des MCP-Servers. Eigene Module: siehe `docs/modules.md` im Repo.

## Regeln

- Nichts überschreiben; `init` und `module add` ergänzen nur.
- Private Ablagen (`visibility: private`, z. B. 1:1) nie in andere Ablagen kopieren; `collect` zeigt sie nur als 🔒 mit Anzahl offener Aufgaben.
- In jeder Ablage gelten deren `AGENTS.md` und Register-Regeln (IDs fortlaufend, nie neu vergeben).
- Antworte in der Sprache des Nutzers.
