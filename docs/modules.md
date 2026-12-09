# Module entwickeln

Ein Modul ist ein Ordner unter `skills/conce/modules/<name>/` mit einer `module.json`.

## Eingebautes Modul (Vorlagen und Agent-Anweisungen)

```
modules/risiken/
  module.json
  INSTRUCTIONS.md          Regeln für den Agent
  templates/               wird beim Aktivieren in die Ablage kopiert (überschreibt nie)
    05_Arbeitsunterlagen/Register/Risiken.md
```

```json
{
  "name": "risiken",
  "title": "Risiken",
  "version": "0.1.0",
  "status": "beta",
  "type": "builtin",
  "description": "Risikoregister (R-NNN) mit Eintrittswahrscheinlichkeit, Auswirkung, Maßnahme.",
  "requires": ["core"],
  "templates": "templates",
  "instructions": "INSTRUCTIONS.md",
  "commands": []
}
```

- `requires`: Module, die vorher aktiv sein müssen. Sie werden automatisch mit aktiviert.
- Platzhalter in Vorlagen: `{{PROJEKT}}`, `{{ZWECK}}`, `{{NAME}}`, `{{DATUM}}`.
- `commands`: Namen von Befehlen in `commands/`, die das Modul nutzt (nur Doku).
- Den Abschnitt „Module“ in `skills/conce/SKILL.md` um einen Verweis auf `INSTRUCTIONS.md` ergänzen.

## Externes Modul über MCP

```json
{
  "name": "metrics",
  "type": "mcp",
  "description": "Kennzahlen aus dem Metrik-System.",
  "requires": ["core"],
  "mcp": { "name": "metrics", "url": "https://mcp.example.com/metrics" },
  "instructions": "INSTRUCTIONS.md"
}
```

`conce module add metrics` trägt das Modul in `conce.json` ein und zeigt den Befehl zum Verbinden (`opencode mcp add …`). `INSTRUCTIONS.md` beschreibt, wofür der Agent die Tools des Servers nutzt, z. B. um KPIs in `OKR.md` zu übernehmen. Vorlage: `modules/_example-mcp/`.

## Testen

```bash
bin/conce init /tmp/t --name Test --modules core,risiken
bin/conce module list --dir /tmp/t
tests/smoke.sh
```
