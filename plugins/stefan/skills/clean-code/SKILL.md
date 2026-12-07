---
name: clean-code
description: Regeln für Code und Tests – TDD-Zyklus für Spec-Aufgaben und Bugfixes, Testqualität, Einfachheit, sparsames Arbeiten, dazu Terraform, PowerShell (Skripte, Module, Runbooks) und Windows-Desktop (WinUI, WPF). Verwenden beim Schreiben, Refaktorieren oder Reviewen von Code oder Tests.
---

# Code und Tests

Commit-Messages ohne Co-Authored-By-Zeile (der Schutz-Hook lehnt sie ab).

## TDD (Spec-Aufgaben und Bugfixes)
1. **Red:** Tests aus den Testfällen schreiben (bei Befund oder Bug: ein Test, der ihn zeigt), ausführen, Fehlschlag aus dem richtigen Grund bestätigen. Commit `test(Txx): …` bzw. `test(fix): …`.
2. **Green:** minimal implementieren bis grün. Tests dabei nicht ändern.
3. **Refactor:** aufräumen; gesamte Suite, Lint, Typecheck grün. Commit `feat(Txx): …` bzw. `fix: …`.

## Sparsam arbeiten (jede Runde liest den ganzen Kontext neu)
- Mehrere Lese- bzw. Edit-Schritte und die anschließende Prüfung in einem Shell-Aufruf bündeln; unabhängige Aufrufe (Skill laden, Dateien lesen, Status prüfen) in einer Antwort parallel stellen.
- Gezielt lesen (`grep -n`, `sed -n a,bp` bzw. `Select-String`, Read mit offset/limit) statt ganzer Dateien; Gelesenes und Screenshots nicht erneut lesen.
- Tests mit knapper Ausgabe starten: grüne Tests unsichtbar oder als Zusammenfassung, Fehlschläge mit vollständiger Meldung, damit kein zweiter Lauf nur zum Lesen nötig ist. Vitest `--reporter=dot --silent=passed-only`, Playwright `--reporter=line`, Pester `-Output Normal`, .NET mit Microsoft.Testing.Platform `dotnet test --no-progress` (zeigt grüne Tests ohnehin nicht). Ein Projektskript, das den Reporter fest setzt, damit aufrufen bzw. ergänzen. Nur ohne knappen Reporter mit `2>&1 | tail -40` kürzen, nie `tail -3` (PowerShell: `Select-Object -Last 40`).
- Keine Testläufe neben einer noch laufenden Suite dieser Session: die Last verfälscht Laufzeiten und Timeouts. Hintergrundläufe erst abwarten.
- Für Hintergrundläufe keinen zusätzlichen Wecker (Wakeup, `send_later`) stellen: ihr Ende weckt die Session ohnehin.

## Prüfstufen
- Lint, Formatierung, statische und Security-Analyse ohne ausdrücklichen Wunsch nur für neue und geänderte Dateien (bzw. deren Module), nie fremde Altdateien; Tests und Typecheck laufen wie unten beschrieben. Formatierung (Formatter des Projekts, z. B. `prettier --check`) vor jedem Commit, nicht erst am Ende.
- Während der Arbeit nur betroffene Tests, E2E dabei auf einem Test-Gerät (z. B. `--project`).
- Ende einer Aufgabe bzw. eines Fixes: Unit- und Integrationssuite, Lint, Typecheck sowie eigene und betroffene E2E-Dateien auf allen Test-Geräten, in einem Aufruf (Prüfskript des Projekts mit Dateifilter, sonst mit `&&` verkettet). Gesamte E2E-Suite nur, wenn gemeinsamer Code geändert wurde (Layout, Navigation, geteilte Komponenten, Test-Helfer, Konfiguration, Migrationen an bestehenden Tabellen bzw. Daten), sonst einmal im Abschluss; ohne Spec ist das Ende der Arbeit der Abschluss. Rein hinzufügende Migrationen (nur neue Tabellen, neue Spalten nullable oder mit Default) zählen nicht; Fremdschlüssel neuer Tabellen auf bestehende ändern deren Löschverhalten und zählen, wenn kein Integrationstest das Löschen bestehender Datensätze abdeckt. Schlägt etwas fehl: nur die fehlgeschlagenen Tests bis grün (`--last-failed` bzw. Dateifilter), dann den letzten Lauf ein letztes Mal.
- Screenshots, Traces und Testberichte, die du anlegst (Fehlersuche, Sichtprüfung), in ein temporäres Verzeichnis außerhalb des Repos schreiben und nach Gebrauch löschen; Ausgabeordner des Test-Werkzeugs (z. B. `test-results/`, `playwright-report/`) nie committen, fehlen sie in `.gitignore`, ergänzen.
- Testumgebung (Ausführungsort, Test-DB, Dienste) nach Projekt-`CLAUDE.md` bzw. der dort verwiesenen Datei; nie Test-Datenbanken oder Compose-Projekte anderer Branches bzw. Sessions nutzen. Unerklärliche Fehlschläge in Integrations- bzw. E2E-Tests: zuerst die Umgebung prüfen (eigene Test-DB, Dienste antworten, Variablen gesetzt), dann den Code. Compose-Dienste mit Bind-Mounts nach einem Branchwechsel im selben Checkout neu erzeugen (`up -d --force-recreate`).

## E2E-Läufe (Server, Dauer, Last)
- **Server:** Start und Stopp über den Weg des Projekts (Projekt-`CLAUDE.md`: Test-Werkzeug, z. B. Playwright `webServer`, bzw. Projektskript), nicht von Hand. Neu bauen und neu starten nur, wenn sich Produktivcode seit dem letzten Build geändert hat, nicht nach reinen Teständerungen; mehrere Korrekturen sammeln, dann einmal bauen. Hat das Projekt keinen solchen Weg: Server mit eigenem Befehl starten, PID merken, am Ende genau diese PID beenden und das Fehlen im Bericht nennen. Prozesse nie nach Namen suchen oder beenden (`pkill`, `pgrep`): der Schutz-Hook lehnt dann den ganzen verketteten Befehl ab.
- **Port:** Vor dem Start prüfen, wem er gehört (Linux: `ss -ltnp`, dann `/proc/<pid>/cwd`). Eigener alter Server aus diesem Verzeichnis → per PID beenden, sonst liefert er den alten Build. Fremde Server (anderer Checkout bzw. Worktree, andere Session) nie beenden, sondern einen freien Port ermitteln (nicht raten, kein fester Ausweichport) und abhängige Werte (z. B. `APP_URL`) mitsetzen.
- **Smoke-Test zuerst:** vor einem Lauf auf allen Geräten bzw. der gesamten Suite ein Test je Gerät; eine kaputte Umgebung (Port, Daten, Variablen) fällt so nach Sekunden auf. Den vollen Lauf dann ohne `--max-failures`.
- **Sperre:** Läufe auf allen Geräten und die gesamte Suite rechnerweit nacheinander, auch gegenüber anderen Sessions und Worktrees: `flock "${TMPDIR:-/tmp}/e2e.lock" <befehl>` (ohne `flock`, z. B. Windows, entfällt das). Gezielte Läufe auf einem Gerät brauchen sie nicht.
- **Läufe über ~8 min** bzw. unbekannter Dauer (ein Shell-Aufruf endet nach 10 min): losgelöst starten, Ausgabe ungefiltert in eine Logdatei im Temp-Verzeichnis, am Ende eine Marke: `setsid sh -c '<befehl> > "$0" 2>&1; echo "EXIT $?" >> "$0"' "$LOG" & echo $!`. Kein `timeout` unter der Laufdauer, kein `| tail` am Lauf. Warten mit einem Aufruf je Runde, ohne `sleep`-Schleife: `timeout 580 tail --pid=<pid> -f /dev/null; tail -5 "$LOG"`, bis die Marke da ist (PowerShell: `Start-Process` mit `-RedirectStandardOutput`, `Wait-Process -Timeout 580`). Als Subagent nie mit laufendem Lauf zurückkehren.
- **Rote Tests:** zuerst Fehlerkontext, Screenshot bzw. Trace des Laufs lesen; Debug-Spec-Dateien nur, wenn das nichts erklärt; `--repeat-each` nur bei konkretem Verdacht auf instabile Tests. Berührt der eigene Diff den Test nicht: Abschnitt „Bekannte Fehlschläge“ in `docs/testumgebung.md` lesen; was dort steht, weder untersuchen noch wiederholen, nur nennen. Sonst die Ursache belegen (Port, Konfiguration, Testreste in der Datenbank).
- **Gegenprobe gegen die Basis** nur, wenn sich die Ursache anders nicht belegen lässt, und nie per `git checkout` im Arbeitsverzeichnis (Codegen, Build und Test-DB blieben im falschen Stand): Wegwerf-Worktree (`git worktree add --detach <temp> origin/<basis>`) mit eigener Test-DB und eigenem Port, nur die betroffenen Tests, danach samt DB entfernen.
- Frischer Clone nur im Abschluss.

## Tests
- Verhalten an öffentlichen Schnittstellen (Seams) prüfen, nicht Interna.
- Erwartete Werte aus unabhängiger Quelle (Testfall, festes Beispiel), nie so berechnet wie im Code.
- Mocks nur an Systemgrenzen (externe APIs, Zeit, Zufall).
- Ohne UI ist E2E der Test auf oberster Ebene, z. B. `terraform test` oder Pester-Integrationstests (siehe Referenzen); Test-Geräte gibt es dann nicht.

## Code
- Allgemeingültig lösen, keine Sonderfälle nur für Testdaten.
- Einfachste Lösung, die das Verlangte erfüllt; mehr nur mit Beleg (Test, Messung). Keine „für später“-Parameter, Flags, Abstraktionen oder Konfigurierbarkeit.
- Keine Performance-Maßnahme (Memo, Deferred, Cache, Debounce) ohne Messung, die das Problem zeigt – auch nicht als Vorgabe in Spec oder Aufgabe. Fachlich begründetes Drosseln (z. B. API-Limit, Suche beim Tippen) zählt nicht als Performance-Maßnahme.
- Keinen Zustand anlegen (State, Ref, Puffer), der sich aus vorhandenem Zustand oder Eingaben ableiten lässt.
- Vor dem Neubauen vorhandene Komponenten und Hilfsfunktionen suchen und wiederverwenden.
- Dieselbe Fachregel (Bedeutung einer Einstellung, Auswahl betroffener Datensätze, Validierung) steht nur an einer Stelle, schon ab dem zweiten Vorkommen. Bloß ähnliche Struktur erst ab drei Vorkommen extrahieren; nur zufällig Gleiches nicht zusammenlegen. Identischen Code, auch Test-Helfer, importieren statt kopieren.
- Ein bestehendes Muster übernehmen heißt, es wie neuen Code zu prüfen: Mängel darin mit beheben oder melden, nicht mitkopieren.
- Braucht ein Fix einen Folgefix: zurückbauen und den einfacheren Weg suchen statt weiterflicken.
- Kommentare nur für das Warum, das der Code nicht zeigt; knapp, keine Spec-Wiederholung.
- Vor jedem Commit: Was kann weg, ohne dass sich Verhalten ändert (Code, Zustand, Kommentare, Kopien)?
- Je Modul bzw. Klasse eine eigene Datei.
- Bewusste Abweichung von einer Regel kurz begründen.
- Terraform (`*.tf` im Projekt oder in der Aufgabe): zusätzlich [references/terraform.md](references/terraform.md) lesen.
- PowerShell (`*.ps1`, `*.psm1`, `*.psd1` im Projekt oder in der Aufgabe): zusätzlich [references/powershell.md](references/powershell.md) lesen.
- Windows-Desktop (WinUI 3 oder WPF, `*.xaml` mit `*.csproj` im Projekt oder in der Aufgabe): zusätzlich [references/windows-desktop.md](references/windows-desktop.md) lesen.

## UI (bedienbar wie für einen Nutzer)
- Legt der Tech-Stack eine UI-Komponentenbibliothek fest, kommt jedes Bedienelement aus ihr (z. B. deren Datumsauswahl statt eines nativen Datumsfelds); Eigenes nur für das, was sie nicht bietet. Jeder Zustand passt zum Theme, auch geöffnete Menüs, Popover und Auswahlfelder im Dunkelmodus.
- Was etwas öffnet (Karte, Zeile, Kachel), reagiert auf Klick bzw. Tap auf seiner ganzen Fläche, außer auf eigenen Bedienelementen darin; Hover und Zeiger zeigen das an.
- Drag & Drop: Das Ziel reagiert, sobald der Zeiger darüber ist (Erkennung nach Zeigerposition, nicht nach Flächenüberlappung). Ein Klick ohne Bewegung bleibt ein Klick; auf Touch-Geräten wird per Halten gezogen.
- Mobile Zielplattformen: eigene Bedienung statt verkleinerter Desktop (Touch-Ziele ≥ 44 px, nichts nur per Hover, kein seitliches Scrollen der Seite).
- UI-Tests mit realistischen Gesten statt Idealfall: neben die Beschriftung klicken, beim Ziehen nur knapp (≈ ¼) ins Ziel, mobil per Tap im Geräteprofil. Ein UI-Test muss bei schlechter Bedienung rot werden.
