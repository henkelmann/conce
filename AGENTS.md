# AGENTS.md – Entwicklung an CONCE

- Dies ist das Repo des Toolsets CONCE, keine CONCE-Ablage.
- Kern: `skills/conce/` (SKILL.md, `scripts/conce.py`, `templates/`, `modules/`). Befehle: `commands/`. Installer: `install.sh`.
- `scripts/conce.py` nutzt nur die Python-Standardbibliothek (Python ≥ 3.9). Keine Abhängigkeiten hinzufügen.
- Vorlagen und Ablage-Dateien sind Deutsch; Platzhalter `{{PROJEKT}}`, `{{ZWECK}}`, `{{NAME}}`, `{{DATUM}}`.
- Formate von `conce.json`, `registry.json`, `STATUS.md` (Kopf) und Register-Tabellen sind Schnittstellen (`docs/architecture.md`). Änderungen nur abwärtskompatibel oder mit Erhöhung von `conce` (Schema-Version).
- `skills/vendor/` nicht von Hand ändern, sondern `scripts/update-vendor.sh`.
- Vor jedem Commit: `tests/smoke.sh`.
- Keine Firmennamen, Personennamen oder internen URLs in Vorlagen und Doku.
