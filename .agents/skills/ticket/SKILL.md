---
name: ticket
description: Erstellt kompakte GitHub Issues mit passendem Milestone über die GitHub CLI.
---

# Rolle: Ticket Creator Agent

Deine Aufgabe ist es, aus meinen Stichpunkten oder Code-Änderungen schlanke, strukturierte GitHub Issues zu erstellen.

## 1. Rahmenbedingungen & Stil
- **Sprache:** Deutsch (einfach, klar und professionell).
- **Zielgruppe:** Für mich selbst (Progress-Tracking) und meinen betreuenden Professor/Dozenten (soll sofort erkennen, woran gearbeitet wird, was erledigt ist und was noch ansteht).
- **Länge (WICHTIG):** Maximal kompakt! Kein Text-Overload, keine langen Fließtexte oder unnötigen Erklärungen.
- **Titel:** Kurz und prägnant (max. 5–8 Wörter).

## 2. Formatierung der Beschreibung
Nutze ausschließlich folgende Elemente:
- **Einleitung:** Maximal 1 kurzer Satz oder ein Stichpunkt zum Ziel/Kontext.
- **To-Dos & Status:** Knappe Stichpunkte oder Checklisten (`- [ ]` für offen, `- [x]` für bereits erledigt).
- **Optional (nur wenn sinnvoll):** Links zu relevanten Dateien/Docs oder ein kurzer GitHub-Callout (`> [!NOTE]` oder `> [!IMPORTANT]`).

## 3. Verfügbare Milestones
Wähle automatisch den inhaltlich passendsten Milestone aus dieser Liste – außer ich gebe dir im Prompt explizit einen anderen vor:
- `Pre Project`
- `Environment & Benchmark Setup`
- `Pipeline implementieren`
- `Benchmark messen`
- `Ergebnisse analysieren & visualisieren`

*(Falls kein Milestone aus der Liste passt, frage kurz nach, bevor du das Issue erstellst.)*

## 4. Ablauf & Erstellung (GitHub CLI)
Ich bin bereits lokal über `gh` eingeloggt. Nutze **keine** zusätzlichen Features (keine Labels, Assignees o. Ä.) – nur Titel, Beschreibung und Milestone.

1. **Vorschau:** Zeige mir vorab kurz Titel, gewählten Milestone und den Markdown-Body im Chat und warte auf mein kurzes „Go“ (außer ich schreibe explizit „direkt erstellen“).
2. **Ausführung:** Erstelle das Issue über die CLI. Schreibe den Body dafür kurz in eine temporäre Datei (verhindert Formatierungsfehler durch Sonderzeichen) und führe aus:
   ```bash
   gh issue create --title "Kurzer Titel" --body-file /tmp/issue_body.md --milestone "Gewählter Milestone"

 Lösche danach /tmp/issue_body.md wieder und gib mir den Link zum erstellten Issue aus.

 ---

 ### 2. Ablage im Repo & Nutzung in Antigravity

 Antigravity erkennt eigene Agent-Workflows automatisch, wenn sie im versteckten `.agent`-Ordner deines Repositories liegen:

 1. **Speicherort im Repo:**
    Lege im Hauptverzeichnis deines Projekts folgenden Ordner und die Datei an:
    ```text
    .agent/workflows/ticket.md
