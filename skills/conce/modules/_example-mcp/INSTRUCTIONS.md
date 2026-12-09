# Beispiel-Modul über MCP

Ein MCP-Modul bringt keine Dateien mit, sondern verbindet einen MCP-Server. `conce module add <name>` trägt das Modul in `conce.json` ein und zeigt den Befehl zum Verbinden, z. B.:

```bash
opencode mcp add metrics --global --url https://mcp.example.com/metrics
```

Der Agent nutzt danach die Tools des Servers, z. B. um Kennzahlen in `STATUS.md` oder in die OKR-Tabelle zu übernehmen.
