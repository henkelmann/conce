# Meetings

Je Meeting-Serie ein Ordner, je Termin eine Datei:

```
04_Meetings/
  <Serie>/                 z. B. Status-Meeting, Workshop-Zielbild
    SERIE.md               Art, Teilnehmende, Taktung, Vertraulichkeit
    JJJJ-MM-TT.md          Agenda und Protokoll (Vorlage: ../_Vorlage_Meeting.md)
```

**Vertrauliche Serien (z. B. 1:1)** gehören in eine **eigene Ablage** mit Freigabe nur für die Beteiligten (`conce init --type meetings --visibility private`), nicht in eine Projektablage. Übergeordnete ControlCenter sehen von privaten Ablagen nur Name und Anzahl offener Aufgaben.

Themen-Modi: `info` · `entscheidung` · `zuhoeren` · `demo` · `position` · `recruiting`.
