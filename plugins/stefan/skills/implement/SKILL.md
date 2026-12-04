---
name: implement
description: Setzt per TDD um – eine Spec aus docs/specs/ Aufgabe für Aufgabe (allein oder als Orchestrator mit Subagenten) oder direkt ohne Spec einen Bugfix, eine kleine Änderung bzw. Befunde aus einem Bericht (UX-Review, Audit; Status wird im Bericht gepflegt) – und schließt immer mit Reviews ab (Security-Review und frischer Clone bei Bedarf). Verwenden, wenn die Programmierung einer Spec gestartet oder fortgesetzt, ein Bug behoben oder eine kleine Anpassung umgesetzt werden soll.
hooks:
  Stop:
    - hooks:
        - type: command
          command: sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" open-tasks.py
---

# Spec umsetzen

## Start (auch zum Fortsetzen)
0. Lief in dieser Session schon andere Arbeit (z. B. Planung, Design) und hat der Nutzer nicht in `stefan:go` „hier weiter“ gewählt, empfehlen: `/clear`, dann erneut aufrufen; die Spec enthält alles. Der Nutzer entscheidet.
1. Projekt-`CLAUDE.md` beachten (Befehle, E2E-Weg, Nicht im Umfang, Integration). **Integration** = Zeile `Integration: <basis>, merge|mr`: Basis-Branch und Weg nach der Abnahme (`merge`: lokal mergen und pushen; `mr`: Branch pushen, Merge Request bzw. Pull Request anlegen, nicht selbst mergen). Fehlt sie, einmal per `AskUserQuestion` fragen (Empfehlung: Basis aus `origin/HEAD`, sonst `main`; Weg `merge`) und die Zeile in die Projekt-`CLAUDE.md` schreiben. `<basis>` steht unten für den Basis-Branch. Bugfix, kleine Änderung oder Bericht aus `docs/ux-review/` bzw. `docs/audit/` → Modus Direkt. Sonst angegebene Spec, sonst die neueste in `docs/specs/` mit offenen Aufgaben. Spec und `tasks.json` lesen. Im Modus groß die Aufgabendateien **nicht** selbst lesen.
2. **Repo aktualisieren**, bevor ein Branch angelegt oder ausgecheckt wird (der Nutzer arbeitet von mehreren Rechnern): `git fetch origin --prune`; den lokalen `<basis>` per Fast-Forward auf `origin/<basis>` bringen (in dem Checkout, in dem er ausgecheckt ist, sofern sauber: `git merge --ff-only origin/<basis>`; nirgends ausgecheckt: `git fetch origin <basis>:<basis>`); einen schon vorhandenen Branch ebenso auf `origin/<branch>` nachziehen. Geht kein Fast-Forward (lokale Commits, uncommittete Änderungen), nichts verwerfen, sondern dem Nutzer melden. Dann Branch nach dem Schema aus `CLAUDE.md` (Projekt, `.claude/rules/`, global), sonst `feature/NNNN-<slug>`, von `<basis>` anlegen oder auschecken (Worktree: Abhängigkeiten echt installieren, z. B. `npm ci`, kein Symlink auf fremde `node_modules`; ignorierte Konfiguration wie `.env*` kopieren; Codegen wie `prisma generate` ausführen); einen neu angelegten Branch sofort veröffentlichen: `git push -u origin <branch>` (ohne Remote `origin` entfällt das; schlägt der Push fehl, dem Nutzer melden und weiterarbeiten); der letzte Namensteil ist `NNNN-<slug>` oder `<slug>`, sonst greift der Stop-Hook nicht. `git status`, `git log --oneline -10`.
   **Testumgebung prüfen** (in allen Modi, auch im Modus groß selbst, einmal vor der ersten Aufgabe; beim Fortsetzen nur die Smoke-Tests), soweit das Projekt Integrations- bzw. E2E-Tests oder Testdienste hat:
   - **Ausführungsort:** Laufen alle Befehle aus Spec Abschnitt 2 samt Testdiensten auf diesem Rechner? Wenn nicht (z. B. Docker nur per SSH auf einem Host): `docs/testumgebung.md` je Ausführungsort mit Host, Checkout, PATH (per SSH fehlt z. B. nvm), nötigen Umgebungsvariablen und Verboten anlegen bzw. ergänzen, die Projekt-`CLAUDE.md` verweist mit einer Zeile darauf. Aufträge an Subagenten wiederholen das nicht.
   - **Isolation:** eigene Integrations- und E2E-Datenbank je Branch bzw. Worktree (z. B. `<projekt>_<NNNN bzw. slug>_test`, höchstens 63 Zeichen), angelegt und migriert, nie eine DB, die andere Sessions oder Branches nutzen. Compose-Projektname jedes Testdienstes (`docker compose config`, Zeile `name:`) eindeutig, nie gleich einem Prod- oder Staging-Projekt. Ports je Worktree frei ermitteln (`clean-code`, E2E-Läufe), nicht raten; geteilte Dev-Dienste (z. B. `db:up` des Haupt-Checkouts) aus einem Worktree nie neu starten oder umkonfigurieren. Abweichende Werte (DB-Name, Ports) in eine ignorierte Datei wie `.env.test.local`, nie in committete Dateien; dort steht nur die Regel.
   - **Dienste:** Jede Umgebungsvariable der Spec ist im Testlauf gesetzt (Test-`.env` bzw. Prüfskript), nicht nur in `.env.example`. Ports frei (Besitzer nach `clean-code`). Smoke-Test: jeder Testdienst antwortet auf einen Beispielaufruf (Health allein genügt nicht), mit UI dazu ein E2E-Smoke-Test.
   - Dann Unit- und Integrationssuite ausführen (die gesamte E2E-Suite nicht). Ist die Ausgangslage nicht grün, zuerst beheben bzw. mit dem Nutzer klären.
3. **Vorab vom Nutzer** (Spec-Kopf) prüfen, soweit möglich (z. B. `gh secret list`); Fehlendes jetzt erfragen.
4. Spec-Status → `In Progress`. `blocked`-Aufgaben, deren Grund erledigt ist → `todo`. Weiter mit der ersten Aufgabe, die nicht `done` ist und deren Abhängigkeiten erledigt sind. Zeigt `git worktree list` Aufgaben-Worktrees (`…-<Txx>`), wurde eine Welle unterbrochen: nach [references/welle.md](references/welle.md) fortsetzen bzw. aufräumen. Sind alle Aufgaben und `closing` `done`: nur die Abnahme einholen (Kurzbericht aus `closing.notes`).

## Rückfragen
Ist etwas unklar, per `AskUserQuestion` fragen (eine Entscheidung je Frage, Empfehlung zuerst), nicht raten. Ausnahme: Solange eine Spec `In Progress` ist, gilt der nächste Abschnitt.

## Ohne Rückfrage durcharbeiten
Solange die Spec `In Progress` ist, nicht fragen und nicht anhalten. Braucht etwas eine Entscheidung des Nutzers (z. B. ein Test scheint falsch, der Nutzer will pausieren) → betroffene bzw. nächste offene Aufgabe `blocked`, Grund in `notes`; weiter mit der nächsten Aufgabe, deren Abhängigkeiten nicht blockiert sind. Ein Stop-Hook schickt dich zurück, solange bearbeitbare Aufgaben oder der Abschluss offen sind.

## TDD (jede Aufgabe, jeder Fix)
Modus klein und Direkt: zu Beginn Skill `stefan:clean-code` laden (TDD, Tests, sparsam arbeiten), im selben Antwortblock wie die ersten Lese- und Statusbefehle, und danach arbeiten. Unerwarteter Fehler → Schritte 1–4 aus [references/bugfix.md](references/bugfix.md), kein Fix ohne belegte Ursache. Danach in `tasks.json` nur `status`, `commit`, `notes` der Aufgabe setzen.

## Modus klein
Diese Session arbeitet die Aufgaben nacheinander selbst ab.

## Modus groß
Diese Session orchestriert und schreibt keinen Produktivcode. Sie führt außer der Startprüfung (Start Schritt 2) keine Testsuiten selbst aus und bittet Subagenten nicht um zusätzliche Läufe: jeder Implementer prüft nach `clean-code` (Prüfstufen), die gesamte E2E-Suite auf allen Geräten läuft einmal im Abschluss. Diffs liest sie nur, wo ein Befund oder Fix es verlangt (`git diff --stat`, dann die betroffenen Stellen). Vor jeder Aufgabe zuerst über eine **Welle** entscheiden (unten), sonst pro Aufgabe nacheinander:
1. Subagent `stefan:task-implementer` im Vordergrund starten, mit `model` aus der Aufgabe in `tasks.json` (fehlt es: Standard des Agenten). Auftrag nur: erste Zeile `Modus: Aufgabe`, dann Pfad der Aufgabendatei, Verzeichnis, Branch.
2. Bericht prüfen: Befehle mit Ausgabe vorhanden, rot → grün belegt? Hält er Test oder Aufgabe für falsch → `blocked`. Selbst prüfen: `git status --short` leer, gemeldete Commits in `git log --oneline <commit vor der Aufgabe>..HEAD`. Nicht Committetes, das zu den gemeldeten Dateien passt, selbst committen (Nachricht aus dem Bericht), sonst `blocked`.
3. Frischen Subagent `stefan:task-reviewer` mit `model: sonnet` starten; `opus` nur, wenn die Aufgabe auf `opus` steht und Auth, Tokens, Rechte oder Nebenläufigkeit betrifft. Auftrag: Pfad der Aufgabendatei und Commit vor der Aufgabe.
4. Befunde am Code nachvollziehen. Zutreffende Low-Befunde nicht einzeln beheben, sondern mit Datei:Zeile in `notes` der Aufgabe sammeln (Abschluss Schritt 4). Zutreffende ab Medium von einem **frischen** `stefan:task-implementer` mit `model: sonnet` im Vordergrund beheben lassen (Auftrag: erste Zeile `Modus: Befund`, dann Befunde mit Datei:Zeile und Soll-Verhalten – eine Umsetzung nur vorgeben, wenn sie am Code geprüft ist –, Pfad der Aufgabendatei, Verzeichnis, Branch), nicht per SendMessage: der alte Kontext ist groß, und fortgesetzte Agenten laufen im Hintergrund. Fix prüfen: klein (nur Tests ergänzt oder ≤ ~20 Zeilen Produktivcode) → diese Session liest Diff und Testausgabe selbst; sonst frischer `stefan:task-reviewer` nur für den Fix (Auftrag: Befunde, Commit vor dem Fix). Scheitert die Aufgabe zweimal am Review: nächster Fix mit `model: opus`; scheitert auch er → `blocked`.
   Widersprechen sich Anforderungen bzw. Design (z. B. Touch-Ziel ≥ 44 px gegen dicht liegende Punkte), nicht per Fix entscheiden: `blocked`, im Abschluss den Nutzer fragen.
5. `tasks.json` sofort aktualisieren und committen, damit ein Abbruch (z. B. Nutzungslimit) nichts verliert.

### Welle (parallel)
Sind 2–3 Aufgaben zugleich bereit (Abhängigkeiten `done`): [references/welle.md](references/welle.md) lesen und danach entscheiden, ob sie gleichzeitig laufen. Sonst nicht lesen.

## Modus Direkt (ohne Spec)
Aufruf mit Beschreibung oder Bericht statt Spec-Pfad. Diese Session arbeitet selbst, ohne Subagenten für die Umsetzung.
- **Branch** nach dem Schema aus `CLAUDE.md`, sonst `fix/<slug>` bzw. `feature/<slug>`, von `<basis>`, vorher Repo aktualisieren wie in Start Schritt 2; sofort veröffentlichen: `git push -u origin <branch>` (ohne Remote `origin` entfällt das; schlägt der Push fehl, dem Nutzer melden und weiterarbeiten).
- **Bugfix:** Vorgehen nach [references/bugfix.md](references/bugfix.md).
- **Befunde aus einem Bericht** (Aufruf `<bericht.md> [Nummern]`; UX-Review, Audit oder Bugfix-Liste aus `docs/ux-review/` bzw. `docs/audit/`): Ohne Nummern gelten alle Befunde mit Status `offen`. Ältere Berichte beim ersten Lauf ergänzen: Fehlt die Spalte „Status“, sie als letzte Spalte anfügen, überall `offen`; stehen die Befunde nur als Liste da, davor eine Tabelle `| # | Befund | Status |` setzen (fehlen Nummern: in Reihenfolge nummerieren). Nummern ändern sich nie. Jeder gewählte Befund ist ein Bugfix mit eigenem Test- und Fix-Commit; sein Fall ist die Feedback-Schleife. Unklar (Befund nicht nachvollziehbar, Vorschlag mehrdeutig oder gegen Design bzw. Spec, zu groß für den Modus Direkt) → per `AskUserQuestion` fragen: so umsetzen, offen lassen oder verwerfen. Den Stand schreibt Abschluss Schritt 6 in den Bericht.
- **Kleine Änderung** (ein Bereich, wenige Dateien): Unklares per `AskUserQuestion` in höchstens drei Fragen klären, Akzeptanzkriterien in 2–5 Zeilen nennen, ohne auf Bestätigung zu warten. Dann TDD: zuerst ein E2E- bzw. Akzeptanztest, der rot wird, danach Unit-Tests und Code. Design, Plattformen und Themes aus vorhandener Spec, Projekt-`CLAUDE.md` und Design-Canvas übernehmen.
- Wächst es darüber hinaus (neue Ansicht, Datenmodell, mehrere Bereiche) → anhalten und eine Spec über `stefan:plan-to-spec` vorschlagen.

## Abschluss (immer, in allen Modi)
Erst wenn keine Aufgabe mehr bearbeitbar ist: [references/abschluss.md](references/abschluss.md) lesen und befolgen (Basis hereinholen, Diät, Reviews, UI-Walk, Abschlussprüfungen, Bericht, Abnahme, Integration, Änderungswünsche). Sind Aufgaben `blocked`: nur Bericht mit den offenen Fragen, `closing` bleibt `todo`.
