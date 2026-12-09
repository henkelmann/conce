# Architektur

## Grundsätze

1. **Dateien sind die Schnittstelle.** `conce.json`, `registry.json`, der Kopf von `STATUS.md` und die Register-Tabellen haben feste Formate. Agents, CLI und künftige Oberflächen lesen und schreiben dieselben Dateien.
2. **Föderiert statt zentral.** Jede Ablage gehört ihrem Team und liegt dort, wo es arbeitet. Ein ControlCenter liest nur und kopiert nichts zurück.
3. **Rechte kommen von der Ablage.** CONCE hat keine eigene Benutzerverwaltung. Wer den Ordner lesen kann, kann ihn einsammeln. `visibility: private` sorgt zusätzlich dafür, dass ein ControlCenter keine Inhalte zeigt.
4. **Agent-first, Oberfläche später.** Der Skill `conce` steuert die CLI `conce.py`. Eine TUI oder Web-App kommt als weitere Hülle um dieselbe Logik.

## Schichten

```
┌────────────────────────────────────────────────────────┐
│ Hüllen: OpenCode / Claude Code (Skill + Befehle)        │
│         CLI `conce` · später TUI, Web                   │
├────────────────────────────────────────────────────────┤
│ Kern: skills/conce/scripts/conce.py                     │
│   init · status · module · register · collect           │
├────────────────────────────────────────────────────────┤
│ Module: builtin (Vorlagen + INSTRUCTIONS.md) · mcp      │
├────────────────────────────────────────────────────────┤
│ Ablagen: Dateien in Git / Drive / lokal                 │
└────────────────────────────────────────────────────────┘
```

## Formate (Schema 1)

### `conce.json`

```json
{
  "conce": 1,
  "id": "projekt-alpha-3f9c2a",
  "name": "Projekt Alpha",
  "type": "project | controlcenter | meetings",
  "owner": "Max Beispiel",
  "purpose": "Ein Satz.",
  "visibility": "team | private | public",
  "modules": ["core", "status", "tasks"],
  "created": "2026-12-09"
}
```

`id` ist stabil und eindeutig. Name und Pfad dürfen sich ändern.

### `registry.json` (nur ControlCenter)

```json
{
  "conce": 1,
  "entries": [
    { "id": "projekt-alpha-3f9c2a", "name": "Projekt Alpha", "type": "project",
      "owner": "Max Beispiel", "visibility": "team", "path": "/abs/pfad", "added": "2026-12-09" }
  ]
}
```

Geplant: `"source": "git+https://…"` als Alternative zu `path`.

### `STATUS.md`

YAML-ähnlicher Kopf mit den Feldern `ampel` (gruen, gelb, rot, grau), `stand`, `owner`, `mission`, `zusammenfassung`, `bedarf`, `objective`. Darunter die Abschnitte `## Nächste Schritte`, `## Risiken`, `## Erfolge` als Listen.

### Register

Markdown-Tabellen mit Kopfzeile. Ausgewertet werden die Spalten `ID`, `Status`, `Owner`, `Bis`, `Aufgabe`, `Delegiert an`, `Entscheidung`. Als offen gilt, wessen Status nicht `beantwortet`, `verworfen`, `erledigt` oder `ersetzt` enthält.

## Ebenen

Ein ControlCenter ist selbst eine Ablage mit `STATUS.md`. Es kann deshalb im ControlCenter der nächsthöheren Ebene angemeldet werden, z. B. Team → Bereich → Geschäftsführung. Ziele fließen über das Modul `okr` und das Feld `objective` nach unten.

## Offene Punkte

- Remote-Register und Synchronisation über Git
- Vorgaben nach unten verteilen (z. B. `conce publish`)
- Konflikte bei gleichzeitigem Schreiben in synchronisierten Ordnern
- Signierte oder geprüfte Module aus Drittquellen
