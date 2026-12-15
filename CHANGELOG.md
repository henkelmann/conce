# Changelog

## 0.2.1 – 2026-12-15

- Fix: `collect` sortiert Aufgaben nach Datum, auch bei gemischten Formaten (JJJJ-MM-TT, TT.MM.JJJJ, „Jan 2027“, MM.JJJJ)
- `collect` zeigt Datum einheitlich als TT.MM.JJJJ, markiert überfällige (⏰) und bald fällige (❗) Aufgaben
- STATUS-Regel: `stand` als TT.MM.JJJJ empfohlen

## 0.2.0 – 2026-12-09

- Neu: `conce adopt` und Skill-Ablauf zum Aufnehmen bestehender Projektordner (ändert nichts Vorhandenes, `--dry-run`)

## 0.1.0 – 2026-12-09

Erste Version.

- Skill `conce` mit CLI `conce` (init, status, module, register, collect)
- Ablage-Typen `project`, `controlcenter`, `meetings`
- Module `core`, `status`, `tasks`, `meetings` (beta), `okr` (beta), `organisation` (geplant), Beispiel für MCP-Module
- Befehle `/conce`, `/conce-status`, `/offene-fragen`, `/entscheidungen`, `/aufgaben`, `/meeting`
- Mitgelieferte Skills von Matt Pocock (`grill-me`, `grill-with-docs`, `to-spec`, `handoff` u. a.)
- Installer für OpenCode, optional Claude Code
