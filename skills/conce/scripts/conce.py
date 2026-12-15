#!/usr/bin/env python3
"""CONCE – Hilfsprogramm für Ablagen, Module und Register.

Nur Python-Standardbibliothek. Wird vom Skill `conce` aufgerufen, funktioniert aber auch direkt:

    conce init [ZIEL] --name NAME [--type project|controlcenter|meetings] [--owner NAME]
               [--purpose TEXT] [--modules status,tasks] [--visibility team|private|public]
    conce status [ZIEL]
    conce module list | add NAME | remove NAME   [--dir ZIEL]
    conce register list | add PFAD | remove ID   [--registry DATEI]
    conce collect [--registry DATEI] [--out DATEI]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import uuid
from pathlib import Path

SCHEMA = 1
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_DIR / "templates"
MODULES = SKILL_DIR / "modules"
MANIFEST = "conce.json"
REGISTRY = "registry.json"
DEFAULT_MODULES = {
    "project": ["core", "status", "tasks"],
    "controlcenter": ["core", "status", "tasks", "meetings", "okr"],
    "meetings": ["core", "tasks", "meetings"],
}
AMPEL = {"gruen": "🟢", "gelb": "🟡", "rot": "🔴", "grau": "⚪"}


# --------------------------------------------------------------------------- Hilfen

def today() -> str:
    return dt.date.today().isoformat()


def de_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


def slug(text: str) -> str:
    s = text.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "ablage"


def die(msg: str, code: int = 1):
    print(f"Fehler: {msg}", file=sys.stderr)
    sys.exit(code)


def read_json(p: Path) -> dict:
    with p.open(encoding="utf-8") as f:
        return json.load(f)


def write_json(p: Path, data: dict):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def find_root(start: Path) -> Path | None:
    p = start.resolve()
    for c in [p, *p.parents]:
        if (c / MANIFEST).exists():
            return c
    return None


def load_manifest(d: Path) -> tuple[Path, dict]:
    root = find_root(d)
    if not root:
        die(f"Keine CONCE-Ablage gefunden ({MANIFEST} fehlt) in {d} oder darüber. Erst `conce init` ausführen.")
    return root, read_json(root / MANIFEST)


def module_def(name: str) -> dict:
    p = MODULES / name / "module.json"
    if not p.exists():
        die(f"Unbekanntes Modul '{name}'. Verfügbar: {', '.join(available_modules())}")
    return read_json(p)


def available_modules() -> list[str]:
    return sorted(d.name for d in MODULES.iterdir() if (d / "module.json").exists())


def render(text: str, ctx: dict) -> str:
    for k, v in ctx.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def copy_tree(src: Path, dst: Path, ctx: dict, created: list[str]):
    """Kopiert Vorlagen, überschreibt nie, ersetzt Platzhalter in Textdateien."""
    if not src.exists():
        return
    for f in sorted(src.rglob("*")):
        if f.is_dir() or f.name == ".DS_Store":
            continue
        rel = f.relative_to(src)
        target = dst / rel
        if f.name == ".gitkeep":
            target.parent.mkdir(parents=True, exist_ok=True)
            continue
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix in {".md", ".json", ".txt"}:
            target.write_text(render(f.read_text(encoding="utf-8"), ctx), encoding="utf-8")
        else:
            shutil.copy2(f, target)
        created.append(str(rel))


def resolve_modules(names: list[str]) -> list[str]:
    out: list[str] = []

    def add(n: str):
        if n in out:
            return
        for r in module_def(n).get("requires", []):
            add(r)
        out.append(n)

    for n in names:
        add(n)
    return out


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    data = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip()
    return data


def section(text: str, title: str) -> list[str]:
    m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return []
    return [l[2:].strip() for l in m.group(1).splitlines() if l.startswith("- ") and l[2:].strip() not in ("", "–")]


def table_rows(p: Path) -> list[dict]:
    if not p.exists():
        return []
    lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.startswith("|")]
    if len(lines) < 2:
        return []
    head = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for l in lines[2:]:
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) >= len(head):
            rows.append(dict(zip(head, cells)))
    return rows


MONATE = {"jan": 1, "feb": 2, "mär": 3, "mar": 3, "apr": 4, "mai": 5, "jun": 6, "jul": 7, "aug": 8,
          "sep": 9, "okt": 10, "oct": 10, "nov": 11, "dez": 12, "dec": 12}


def parse_date(text: str) -> dt.date | None:
    """Versteht JJJJ-MM-TT, TT.MM.JJJJ, MM.JJJJ / MM/JJJJ / JJJJ-MM und „Jan 2027“ (Monatsangaben = Monatsende)."""
    t = (text or "").strip()
    try:
        if m := re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t):
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        if m := re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", t):
            return dt.date(int(m[3]), int(m[2]), int(m[1]))
        month = year = None
        if m := re.search(r"(\d{4})-(\d{1,2})\b", t):
            year, month = int(m[1]), int(m[2])
        elif m := re.search(r"\b(\d{1,2})[./](\d{4})", t):
            month, year = int(m[1]), int(m[2])
        elif m := re.search(r"([A-Za-zÄÖÜäöü]{3})[a-zäöü]*\.?\s+(\d{4})", t):
            month, year = MONATE.get(m[1].lower()), int(m[2])
        if month and year:
            nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
            return nxt - dt.timedelta(days=1)
    except ValueError:
        return None
    return None


def fmt_date(text: str) -> str:
    d = parse_date(text)
    return d.strftime("%d.%m.%Y") if d and re.search(r"\d{1,2}\.\d{1,2}\.\d{4}|\d{4}-\d{1,2}-\d{1,2}", text or "") else (text or "–")


def is_open(status: str) -> bool:
    s = status.lower()
    return not any(w in s for w in ("beantwortet", "verworfen", "erledigt", "ersetzt"))


# --------------------------------------------------------------------------- Befehle

def cmd_init(a):
    target = Path(a.target).expanduser().resolve()
    if (target / MANIFEST).exists():
        die(f"{target} ist schon eine CONCE-Ablage. Module ergänzen mit `conce module add`.")
    ttype = a.type
    mods = resolve_modules(a.modules.split(",") if a.modules else DEFAULT_MODULES[ttype])
    name = a.name or target.name
    owner = a.owner or os.environ.get("USER", "")
    purpose = a.purpose or "_Zweck noch offen._"
    iso = today()
    ctx = {"PROJEKT": name, "ZWECK": purpose, "NAME": owner, "DATUM": de_date(iso)}
    target.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    copy_tree(TEMPLATES / "core", target, ctx, created)
    copy_tree(TEMPLATES / ttype, target, ctx, created)
    for m in mods:
        md = module_def(m)
        if md.get("templates"):
            copy_tree(MODULES / m / md["templates"], target, ctx, created)
    manifest = {
        "conce": SCHEMA,
        "id": f"{slug(name)}-{uuid.uuid4().hex[:6]}",
        "name": name,
        "type": ttype,
        "owner": owner,
        "purpose": purpose,
        "visibility": a.visibility,
        "modules": mods,
        "created": iso,
    }
    write_json(target / MANIFEST, manifest)
    if ttype == "controlcenter":
        write_json(target / REGISTRY, {"conce": SCHEMA, "entries": []})
        created.append(REGISTRY)
    ensure_session(target, owner, iso, mods, created)
    print(f"CONCE-Ablage angelegt: {target}")
    print(f"  Typ: {ttype} · Module: {', '.join(mods)} · ID: {manifest['id']}")
    print(f"  {len(created) + 1} Dateien angelegt.")
    print("Nächster Schritt: `/grill-with-docs` zum Zielbild oder `/conce status`.")


def first_heading(p: Path) -> str | None:
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return re.sub(r"\s*[–-]\s*Index\s*$", "", line[2:]).strip()
    return None


def cmd_adopt(a):
    """Nimmt einen bestehenden Ordner in CONCE auf: nur conce.json und fehlende Moduldateien, sonst nichts."""
    target = Path(a.target).expanduser().resolve()
    if not target.is_dir():
        die(f"{target} ist kein Ordner.")
    if (target / MANIFEST).exists():
        die(f"{target} ist schon eine CONCE-Ablage.")
    ttype = a.type
    default = [m for m in DEFAULT_MODULES[ttype] if m != "meetings"] if ttype != "meetings" else DEFAULT_MODULES[ttype]
    mods = resolve_modules(a.modules.split(",") if a.modules else default)
    name = a.name or first_heading(target / "00_INDEX.md") or target.name
    owner = a.owner or os.environ.get("USER", "")
    purpose = a.purpose or "_Zweck siehe 00_INDEX.md._"
    iso = today()
    ctx = {"PROJEKT": name, "ZWECK": purpose, "NAME": owner, "DATUM": de_date(iso)}
    found = [f for f in ("00_INDEX.md", "AGENTS.md", "CLAUDE.md", "05_Arbeitsunterlagen/Register/Offene-Fragen.md",
                         "05_Arbeitsunterlagen/Register/Entscheidungen.md") if (target / f).exists()]
    created: list[str] = []
    if not a.dry_run:
        for m in mods:
            md = module_def(m)
            if md.get("templates"):
                copy_tree(MODULES / m / md["templates"], target, ctx, created)
        write_json(target / MANIFEST, {
            "conce": SCHEMA, "id": f"{slug(name)}-{uuid.uuid4().hex[:6]}", "name": name, "type": ttype,
            "owner": owner, "purpose": purpose, "visibility": a.visibility, "modules": mods,
            "created": iso, "adopted": True,
        })
        created.insert(0, MANIFEST)
    else:
        for m in mods:
            md = module_def(m)
            src = MODULES / m / md.get("templates", "-")
            if src.exists():
                created += [str(f.relative_to(src)) for f in src.rglob("*") if f.is_file() and not (target / f.relative_to(src)).exists()]
        created.insert(0, MANIFEST)
    print(f"{'Probelauf – ' if a.dry_run else ''}Aufnahme in CONCE: {target}")
    print(f"  Name: {name} · Typ: {ttype} · Module: {', '.join(mods)}")
    print(f"  Vorhanden und unverändert: {', '.join(found) or '–'}")
    print(f"  {'Würde anlegen' if a.dry_run else 'Neu angelegt'}: {', '.join(created)}")
    if not a.dry_run:
        print("Nächster Schritt: STATUS.md aus 00_INDEX.md füllen (Agent: „/conce STATUS.md befüllen“), dann im ControlCenter `conce register add <Pfad>`.")


def ensure_session(target: Path, owner: str, iso: str, mods: list[str], created: list[str]):
    who = slug(owner.split()[-1]).capitalize() if owner else "Agent"
    d = target / "06_Work" / "Sessions" / f"{iso}_{who}_Ablage-angelegt"
    d.mkdir(parents=True, exist_ok=True)
    f = d / "SESSION.md"
    if not f.exists():
        f.write_text(
            f"# Session: Ablage angelegt\n\n| | |\n|---|---|\n| **Datum** | {de_date(iso)} |\n"
            f"| **Teilnehmende** | {owner or '_Name_'}, Agent |\n| **Format** | `conce init` |\n\n"
            f"## Verlauf\n\n- Ablage mit CONCE angelegt, Module: {', '.join(mods)}.\n\n"
            "## Entscheidungen\n\n- E-001 (gültig): Ablagestruktur.\n\n## Abschluss\n\nNächster Schritt: Zielbild klären.\n",
            encoding="utf-8",
        )
        created.append(str(f.relative_to(target)))


def read_ablage(root: Path) -> dict:
    """Liest Steckbrief, Status und Register einer Ablage; Grundlage für status und collect."""
    man = read_json(root / MANIFEST) if (root / MANIFEST).exists() else {"name": root.name}
    info: dict = {"path": str(root), "manifest": man, "erreichbar": True}
    st = root / "STATUS.md"
    if st.exists():
        t = st.read_text(encoding="utf-8")
        info["status"] = frontmatter(t)
        info["naechste"] = section(t, "Nächste Schritte")
        info["risiken"] = section(t, "Risiken")
    reg = root / "05_Arbeitsunterlagen" / "Register"
    fr = [r for r in table_rows(reg / "Offene-Fragen.md") if is_open(r.get("Status", ""))]
    en = table_rows(reg / "Entscheidungen.md")
    ta = [r for r in table_rows(reg / "Aufgaben.md") if is_open(r.get("Status", ""))]
    info["fragen_offen"] = len(fr)
    info["fragen_ohne_owner"] = sum(1 for r in fr if r.get("Owner", "") in ("", "_offen_"))
    info["entscheidungen"] = len(en)
    info["letzte_entscheidungen"] = [f"{r.get('ID')}: {r.get('Entscheidung', '')[:90]}" for r in en[-3:]]
    info["aufgaben_offen"] = ta
    return info


def cmd_status(a):
    root, man = load_manifest(Path(a.target))
    i = read_ablage(root)
    s = i.get("status", {})
    print(f"# {man['name']}  ({man['type']}, Module: {', '.join(man.get('modules', []))})")
    if s:
        print(f"{AMPEL.get(s.get('ampel', 'grau'), '⚪')} Stand {s.get('stand', '?')} · Owner {s.get('owner', '?')}")
        print(f"Mission: {s.get('mission', '–')}")
        print(f"Zusammenfassung: {s.get('zusammenfassung', '–')}")
        if s.get("bedarf", "–") != "–":
            print(f"Bedarf: {s['bedarf']}")
    print(f"Offene Fragen: {i['fragen_offen']} (ohne Owner: {i['fragen_ohne_owner']}) · Entscheidungen: {i['entscheidungen']} · offene Aufgaben: {len(i['aufgaben_offen'])}")
    for n in i.get("naechste", [])[:5]:
        print(f"  → {n}")


def cmd_module(a):
    if a.action == "list":
        root = find_root(Path(a.dir))
        active = read_json(root / MANIFEST).get("modules", []) if root else []
        for n in available_modules():
            md = module_def(n)
            mark = "✔" if n in active else " "
            print(f"[{mark}] {n:<14} {md.get('status', ''):<8} {md.get('type', ''):<8} {md.get('description', '')}")
        return
    root, man = load_manifest(Path(a.dir))
    if not a.name:
        die("Modulname fehlt.")
    if a.action == "add":
        mods = resolve_modules(man.get("modules", []) + [a.name])
        created: list[str] = []
        ctx = {"PROJEKT": man["name"], "ZWECK": man.get("purpose", ""), "NAME": man.get("owner", ""), "DATUM": de_date(today())}
        for m in mods:
            if m in man.get("modules", []):
                continue
            md = module_def(m)
            if md.get("templates"):
                copy_tree(MODULES / m / md["templates"], root, ctx, created)
            if md.get("type") == "mcp" and md.get("mcp"):
                mc = md["mcp"]
                print(f"MCP-Modul '{m}': verbinden mit\n  opencode mcp add {mc['name']} --global --url {mc['url']}")
        man["modules"] = mods
        write_json(root / MANIFEST, man)
        print(f"Module jetzt: {', '.join(mods)}. Neu angelegt: {', '.join(created) or 'nichts'}")
    elif a.action == "remove":
        if a.name == "core":
            die("Das Modul core kann nicht entfernt werden.")
        man["modules"] = [m for m in man.get("modules", []) if m != a.name]
        write_json(root / MANIFEST, man)
        print(f"Modul '{a.name}' deaktiviert. Dateien bleiben erhalten.")


def registry_path(a) -> Path:
    if a.registry:
        return Path(a.registry).expanduser().resolve()
    root = find_root(Path.cwd())
    if root and (root / REGISTRY).exists():
        return root / REGISTRY
    die("Kein Register gefunden. Im ControlCenter ausführen oder --registry angeben.")


def cmd_register(a):
    rp = registry_path(a)
    reg = read_json(rp)
    entries = reg.setdefault("entries", [])
    if a.action == "list":
        if not entries:
            print("Register ist leer. Ablage anmelden mit `conce register add <Pfad>`.")
        for e in entries:
            ok = "✔" if Path(e["path"]).expanduser().exists() else "✖ nicht erreichbar"
            print(f"{e['id']:<28} {e.get('type', ''):<14} {e.get('owner', ''):<20} {e['path']}  {ok}")
        return
    if a.action == "add":
        p = Path(a.value).expanduser().resolve()
        if not (p / MANIFEST).exists():
            die(f"{p} ist keine CONCE-Ablage ({MANIFEST} fehlt).")
        man = read_json(p / MANIFEST)
        if any(e["id"] == man["id"] for e in entries):
            die(f"'{man['id']}' ist schon angemeldet.")
        entries.append({"id": man["id"], "name": man["name"], "type": man.get("type"), "owner": man.get("owner", ""),
                        "visibility": man.get("visibility", "team"), "path": str(p), "added": today()})
        write_json(rp, reg)
        print(f"Angemeldet: {man['name']} ({man['id']}) in {rp}")
    elif a.action == "remove":
        n = len(entries)
        reg["entries"] = [e for e in entries if e["id"] != a.value]
        if len(reg["entries"]) == n:
            die(f"'{a.value}' nicht im Register.")
        write_json(rp, reg)
        print(f"Abgemeldet: {a.value}")


def cmd_collect(a):
    rp = registry_path(a)
    reg = read_json(rp)
    out = Path(a.out).expanduser() if a.out else rp.parent / "00_UEBERSICHT.md"
    lines = [f"# Übersicht", "", f"> Erzeugt mit `conce collect` am {de_date(today())}. Nicht von Hand bearbeiten.", ""]
    lines += ["| Ampel | Ablage | Typ | Owner | Stand | Zusammenfassung | Bedarf | F offen | A offen |", "|---|---|---|---|---|---|---|---|---|"]
    details, tasks = [], []
    for e in reg.get("entries", []):
        p = Path(e["path"]).expanduser()
        if not (p / MANIFEST).exists():
            lines.append(f"| ✖ | {e.get('name', e['id'])} | {e.get('type', '')} | {e.get('owner', '')} | – | nicht erreichbar | – | – | – |")
            continue
        i = read_ablage(p)
        s = i.get("status", {})
        private = e.get("visibility") == "private" or i["manifest"].get("visibility") == "private"
        if private:
            lines.append(f"| 🔒 | {e['name']} | {e.get('type', '')} | {e.get('owner', '')} | – | privat | – | – | {len(i['aufgaben_offen'])} |")
            continue
        lines.append(
            f"| {AMPEL.get(s.get('ampel', 'grau'), '⚪')} | {e['name']} | {e.get('type', '')} | {s.get('owner', e.get('owner', ''))} | "
            f"{fmt_date(s.get('stand', '–'))} | {s.get('zusammenfassung', '–')} | {s.get('bedarf', '–')} | {i['fragen_offen']} | {len(i['aufgaben_offen'])} |"
        )
        details.append((e["name"], i))
        for t in i["aufgaben_offen"]:
            tasks.append((e["name"], t))
    if tasks:
        heute = dt.date.today()
        far = dt.date.max

        def key(x):
            return (parse_date(x[1].get("Bis", "")) or far, x[0], x[1].get("ID", ""))

        ueber = sum(1 for _, t in tasks if (parse_date(t.get("Bis", "")) or far) < heute)
        lines += ["", "## Offene Aufgaben", ""]
        if ueber:
            lines += [f"**⏰ Überfällig: {ueber}**", ""]
        lines += ["| | Ablage | ID | Aufgabe | Owner | Delegiert an | Bis | Status |", "|---|---|---|---|---|---|---|---|"]
        for n, t in sorted(tasks, key=key):
            d = parse_date(t.get("Bis", ""))
            mark = "⏰" if d and d < heute else ("❗" if d and (d - heute).days <= 2 else "")
            lines.append(f"| {mark} | {n} | {t.get('ID', '')} | {t.get('Aufgabe', '')} | {t.get('Owner', '')} | {t.get('Delegiert an', '')} | {fmt_date(t.get('Bis', ''))} | {t.get('Status', '')} |")
    for n, i in details:
        lines += ["", f"## {n}", ""]
        s = i.get("status", {})
        if s.get("mission"):
            lines.append(f"**Mission:** {s['mission']}  ")
        if s.get("objective", "–") != "–":
            lines.append(f"**Zahlt ein auf:** {s['objective']}  ")
        for x in i.get("naechste", [])[:5]:
            lines.append(f"- → {x}")
        for x in i.get("risiken", [])[:3]:
            lines.append(f"- ⚠ {x}")
        for x in i.get("letzte_entscheidungen", []):
            lines.append(f"- ✔ {x}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Übersicht geschrieben: {out} ({len(reg.get('entries', []))} Ablagen)")


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(prog="conce", description="CONCE – ControlCenter für Ablagen, Module und Register")
    sub = p.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("init", help="Ablage anlegen")
    i.add_argument("target", nargs="?", default=".")
    i.add_argument("--name")
    i.add_argument("--type", choices=list(DEFAULT_MODULES), default="project")
    i.add_argument("--owner")
    i.add_argument("--purpose")
    i.add_argument("--modules", help="Kommaliste, z. B. status,tasks,meetings")
    i.add_argument("--visibility", choices=["team", "private", "public"], default="team")
    i.set_defaults(fn=cmd_init)

    ad = sub.add_parser("adopt", help="Bestehenden Projektordner aufnehmen (ändert nichts Vorhandenes)")
    ad.add_argument("target", nargs="?", default=".")
    ad.add_argument("--name")
    ad.add_argument("--type", choices=list(DEFAULT_MODULES), default="project")
    ad.add_argument("--owner")
    ad.add_argument("--purpose")
    ad.add_argument("--modules")
    ad.add_argument("--visibility", choices=["team", "private", "public"], default="team")
    ad.add_argument("--dry-run", action="store_true", help="nur anzeigen, was angelegt würde")
    ad.set_defaults(fn=cmd_adopt)

    s = sub.add_parser("status", help="Status einer Ablage anzeigen")
    s.add_argument("target", nargs="?", default=".")
    s.set_defaults(fn=cmd_status)

    m = sub.add_parser("module", help="Module anzeigen, hinzufügen, entfernen")
    m.add_argument("action", choices=["list", "add", "remove"])
    m.add_argument("name", nargs="?")
    m.add_argument("--dir", default=".")
    m.set_defaults(fn=cmd_module)

    r = sub.add_parser("register", help="Ablagen im Register eines ControlCenters an- und abmelden")
    r.add_argument("action", choices=["list", "add", "remove"])
    r.add_argument("value", nargs="?")
    r.add_argument("--registry")
    r.set_defaults(fn=cmd_register)

    c = sub.add_parser("collect", help="Status aller angemeldeten Ablagen einsammeln")
    c.add_argument("--registry")
    c.add_argument("--out")
    c.set_defaults(fn=cmd_collect)

    p.add_argument("--version", action="version", version="conce 0.2.1")
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
