# AGENTS.md

Hinweise für AI-Agents, die in dieser Ablage arbeiten. Diese Ablage wurde mit **CONCE** angelegt (`conce.json`).

## Zweck

**{{PROJEKT}}**: {{ZWECK}}

Verantwortlich: {{NAME}}. Zielbild, Umfang und Vorgehen: _noch offen_. Der aktuelle Stand steht in `00_INDEX.md`.

## Vorgaben

- Feste Vorgaben (Technik, Sprache, Ton): _noch keine_. Hier eintragen, sobald sie entschieden sind.
- Offene Grundsatzfragen nicht stillschweigend entscheiden, sondern im Register `Offene-Fragen.md` führen.

## Struktur

- `conce.json`: Steckbrief der Ablage (Name, Typ, Owner, Mission, Module). Nicht von Hand umbenennen.
- `00_INDEX.md`: aktueller Stand, nächste Schritte, Änderungsprotokoll. **Bei jeder relevanten Änderung aktualisieren.**
- `STATUS.md` (Modul `status`): Status für übergeordnete ControlCenter. Felder im Kopf nicht umbenennen.
- `01_Entscheidungsvorlage/` aktuelle Vorlage, ältere unter `_Versionen/`
- `02_Diagramme/` · `03_Ist-Analyse/` · `04_Meetings/` (`JJJJ-MM-TT_Thema.md`)
- `05_Arbeitsunterlagen/`: Ausarbeitungen; `Kontext/` Fremdmaterial (nur lesen); `Register/`
- `06_Work/Sessions/`: Agent Sessions

## Register, Glossar, ADRs

- `05_Arbeitsunterlagen/Register/Offene-Fragen.md` (`F-NNN`), `Entscheidungen.md` (`E-NNN`), ggf. `Aufgaben.md` (`A-NNN`).
- Neue Fragen, Entscheidungen und Aufgaben **sofort** eintragen, nächste freie ID, IDs nie neu vergeben. Beantwortete Fragen nicht löschen, sondern auf `beantwortet → E-NNN` setzen.
- Glossar: `05_Arbeitsunterlagen/GLOSSARY.md`. ADRs: `05_Arbeitsunterlagen/adr/` (`0001-slug.md`), nur für schwer umkehrbare, überraschende Entscheidungen mit echter Abwägung. Diese Pfade ersetzen die Standardpfade der Skills.
- Vor `grill-me`, `grill-with-docs`, `grilling` oder `domain-modeling` die Ablageorte nennen und bestätigen lassen.

## Agent Sessions

Je Session ein Ordner `06_Work/Sessions/JJJJ-MM-TT_Name_Thema/` mit `SESSION.md` nach `_Vorlage_SESSION.md`.

## Arbeitsweise

- Relative Datumsangaben in absolute umwandeln.
- Keine Dateien in der obersten Ebene ablegen, außer den CONCE-Dateien.
- Status, Register und `conce.json` sind die Schnittstelle zu übergeordneten ControlCentern: Format beibehalten.
