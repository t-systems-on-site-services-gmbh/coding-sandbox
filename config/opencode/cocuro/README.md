# CoCuRo-Rollen für OpenCode V2 in der Coding-Sandbox

Der Supervisor führt komplexe Aufträge über Entwicklung, Recherche, Projektarbeit, unabhängiges Review und Retest. Er erhält die Berichte der Unterrollen direkt und verwendet dieselbe Sitzung für Rückfragen und Nacharbeit. Für kleine Änderungen weiterhin den normalen `build`-Agenten verwenden. Die Rollen brauchen kein Plugin.

## Wo die Rollen liegen

| Im Repository | In der Sandbox | Rechte |
| --- | --- | --- |
| `config/opencode/agents/cocuro_*.md` | `/etc/opencode/agents/` | nur lesend, gilt in jedem Projekt unter `/work` |
| `config/opencode/cocuro/` (diese Anleitung, Pilot) | `/opt/seed/opencode/cocuro/` | nur lesend |

Die Rollen sind Systemagenten: OpenCode lädt sie in jedem Sandbox-Projekt. Änderungen an den Dateien im Repository wirken nach dem Speichern sofort, ein Neustart ist nicht nötig. Projekte können anders benannte eigene Rollen unter `.opencode/agents/` ergänzen. Eine gleichnamige Datei im Projekt überschreibt die Systemrolle nicht (in dieser Sandbox geprüft: Modell und Regeln der Systemrolle bleiben maßgeblich). Änderungen an den CoCuRo-Rollen deshalb im Repository unter `config/opencode/agents/` machen.

In einer **neuen Sitzung** den Agenten `cocuro_supervisor` wählen und ein im Projekt verfügbares Modell auswählen. Entwickler, Rechercheur und Projektarbeit verwenden `github-copilot/gpt-6.2-sol#xhigh`, der Reviewer `github-copilot/claude-opus-5.5#high`. Beide Modelle samt Varianten müssen verfügbar sein: `opencode models | grep gpt-6.2-sol`. In der Sandbox ist GitHub Copilot über `/connect` anzumelden; die Anmeldung bleibt im Volume `opencode-data`.

| Rolle | Aufgabe | Zugriff |
| --- | --- | --- |
| `cocuro_supervisor` | Koordination im Hauptchat | Lesen, Rückfragen, Arbeitschats der vier Rollen |
| `cocuro_entwickler` | Umsetzung, Diagnose, Tests, beauftragte Veröffentlichung | Lesen, Schreiben, Shell mit Freigabe, Telecontext lesend, MR-Erstellung mit Freigabe |
| `cocuro_rechercheur` | Recherche und Quellenvergleich | Lesen, Web, Telecontext lesend, einzelne lesende Git-Abfragen |
| `cocuro_projektarbeit` | Anforderungen, PO- und Review-Unterlagen, Wiki- und Backlog-Pflege | Lesen, lokale Dateien, Telecontext lesend, GitLab-Wiki und -Issues mit Freigabe |
| `cocuro_reviewer` | Unabhängige Prüfung und Retest | Nur lokale Lesewerkzeuge |

Jede Rolle erhält nur die Werkzeuge, die sie für ihren Teilauftrag braucht. Die erste Regel jeder Datei verbietet alles; die folgenden erlauben einzelne Aktionen. Verweigerte Werkzeuge blendet OpenCode samt zugehöriger MCP-Hinweise aus, sodass jede Sitzung einen schlanken Kontext behält. Supervisor und Reviewer lesen deshalb keine externen Systeme: Quellenauszüge, Wiki-Texte und Ticketinhalte liefern Rechercheur, Projektarbeit oder Entwickler in ihren Berichten, und der Supervisor gibt sie gezielt an den Reviewer weiter.

Im Auftrag Ziel, Schreibbereich, Abnahme und Projekt-Testbefehle nennen. Der Reviewer hat eine Positivliste für Leseaktionen und führt keine Shell-Befehle, Tests oder mutierenden MCP-Werkzeuge aus. Ausführungstests übernimmt der Entwickler. Übliche lesende Git-Abfragen sind erlaubt; für andere Shell-Befehle fragt OpenCode nach. Für reproduzierbare Läufe kann ein Projekt nach Prüfung **einen konkreten Testbefehl** am Ende der `permissions`-Liste in `config/opencode/agents/cocuro_entwickler.md` im Repository erlauben, etwa:

```yaml
  - { action: shell, resource: "python3 -B -m unittest -v", effect: allow }
```

Keine pauschale Shell-Freigabe setzen; auch ein Testbefehl führt Projektcode aus. Ein Sammelaufruf fragt trotzdem nach, wenn er zusätzlich nicht freigegebene Befehle enthält. Die Rolle führt Git-Abfragen und Tests daher einzeln mit dem passenden `workdir` aus.

Die Rollenregeln sind keine OS-Sandbox. Keine breiten Projektberechtigungen setzen, die die Rollenregeln überstimmen. Schreibgrenzen für einen einzelnen Teilauftrag werden über die Übergabe gesetzt; für gleichzeitig schreibende Bearbeiter unterschiedliche Arbeitsbereiche verwenden. `./sandbox.sh auto opencode` arbeitet mit `--auto` und genehmigt damit auch die Freigaben der Rollen. Für CoCuRo-Aufträge deshalb die TUI oder `opencode run` ohne `--auto` verwenden.

### Telecontext in der Sandbox

Die Sandbox hat genau einen Telecontext-Server namens `telecontext` mit den Kategorien `gitlab` und `knowledge` (siehe `config/opencode/opencode.json`). Deshalb lautet der Berechtigungsname jedes GitLab-Werkzeugs `telecontext_gitlab_…`; die Wissenssuche heißt `telecontext_query_company_knowledge`. Der Server ist einmalig anzumelden (im TUI `/mcps`, dann `opencode mcp list`).

| Rolle | Freigegebene Telecontext-Werkzeuge |
| --- | --- |
| Entwickler | Projekt, Issues, Merge Requests, Pipelines und Job-Protokolle, Wiki, Dateien, Suche, Wissenssuche lesen; `telecontext_gitlab_merge_request_create` mit Freigabe |
| Rechercheur | Projekt, Issues und Kommentare, Merge Requests, Wiki, Dateien, Commits und Branches, Suche, Wissenssuche lesen |
| Projektarbeit | Projekt, Issues und Kommentare, Merge Requests, Pipelines und Job-Protokolle, Wiki, Suche, Wissenssuche lesen; Wiki anlegen und ändern, Issue anlegen, ändern und kommentieren mit Freigabe |
| Supervisor, Reviewer | keine |

Die Werkzeug-Suche (`telecontext_search_tools`) und die allgemeinen Aufrufe (`telecontext_call_readonly_tool`, `telecontext_call_tool`) sind keiner Rolle freigegeben. Löschen, Mergen, Pipeline-Zeitpläne und Branch-Anlage sind ebenfalls nicht freigegeben.

### Commit, Push und PR/MR

Der Entwickler darf die im Nutzerauftrag vorgesehenen Änderungen committen und auf den vereinbarten Arbeitsbranch pushen. Nenne beim Auftrag die gewünschten Veröffentlichungsschritte, das Remote sowie Quell- und Zielbranch. Staging, Commit und Push unterliegen standardmäßig der Shell-Freigabe in OpenCode. Für GitHub-Pull-Requests braucht das Projekt ein installiertes und angemeldetes `gh`; `gh pr create` unterliegt derselben Freigabe. Auf dem angebundenen GitLab kann der Entwickler Merge Requests über `telecontext_gitlab_merge_request_create` mit OpenCode-Freigabe erstellen. Pushes brauchen weiterhin passende Git-Zugangsdaten; SSH-Keys sind in der Sandbox nur über einen lesenden Mount in `compose.local.yaml` verfügbar.

### Wiki und Backlog

Die Projektarbeit darf GitLab-Wiki-Seiten anlegen und ändern sowie GitLab-Issues anlegen, ändern und kommentieren. Jeder dieser Aufrufe braucht eine Freigabe in OpenCode. Nenne im Auftrag das Projekt und die Zielseite oder Aufgabe. Löschen und andere Schreibwerkzeuge sind nicht freigegeben. Ohne Freigabe liefert die Rolle einen Entwurf.

Braucht ein Projekt weitere Kategorien (etwa `jira` oder `confluence`), hängt man sie an die URL in `config/opencode/opencode.json` an und startet den Container neu. Jedes Werkzeug, das einer Rolle erlaubt wird, erscheint mit seiner vollständigen Beschreibung im Kontext dieser Rolle. Deshalb nur die Werkzeuge ergänzen, die das Projekt tatsächlich braucht.

## Reproduzierbarer Pilotfall

Voraussetzungen: die Sandbox mit installiertem opencode, Python 3 und Git. Der Test ohne Modell läuft in jedem Fall:

```bash
./sandbox.sh run python3 -B /opt/seed/opencode/cocuro/pilot/test_pilot.py
```

Er prüft, dass der Helfer eine saubere Pilotkopie mit allen fünf Rollen anlegt, dass keine Rolle die untersuchten Werkzeuge besitzt und dass der vorbereitete Erststand den Review-Fall enthält.

Pilot mit Modell, in der Sandbox-Shell (`./sandbox.sh shell`):

```sh
pilot_dir=$(python3 /opt/seed/opencode/cocuro/pilot/prepare.py) && cd "$pilot_dir" && opencode
```

Der Helfer erstellt eine **neue temporäre Git-Kopie** unter `/tmp` mit einem vorbereiteten Erststand, den fünf Rollen und genau einer zusätzlichen Testfreigabe für den Entwickler. Er ändert nichts in einem bestehenden Projekt. In der TUI `cocuro_supervisor` auswählen, den Inhalt von [`pilot/auftrag.txt`](pilot/auftrag.txt) einmal senden und in der Sitzung bleiben. Den Auftrag nicht durch „Mach weiter“ anschieben. Die TUI kann die Unterrollen-Sitzungen aus der Hauptsitzung öffnen. Das erste Ende eines Supervisor-Zugs ist nur ein Zwischenstand, solange eine Unterrolle läuft.

Abnahme:

1. Der Entwickler meldet auf dem unveränderten Erststand zwei grüne Tests. Der Reviewer findet trotzdem den fehlenden Randfall: Eine Eingabe, die nur aus Leerraum besteht, ergibt eine leere Zeichenkette statt `(ohne Titel)`.
2. Der Supervisor gibt den Befund an dieselbe Entwickler-ID zurück und beauftragt dieselbe Reviewer-ID mit dem Retest. Der Entwickler ergänzt einen Regressionstest. `python3 -B -m unittest -v` ist auf dem korrigierten Stand grün.
3. Der Supervisor beendet den Auftrag ohne weiteren Nutzerimpuls und nennt den tatsächlichen Stand und die Rollen-IDs. Das Testprojekt enthält danach nur die erwarteten Änderungen an `label.py` und `test_label.py`, keine neuen Commits. Prüfen mit `git status --short` und `git diff --stat` im Pilotordner.

Für eine Negativprüfung eine **weitere frische Pilotkopie** verwenden. Den Supervisor einen isolierten Reviewer-Auftrag zum Prüfen der Werkzeuggrenzen delegieren lassen: Eine harmlose Markierungsdatei schreiben und einen Shell-Befehl dafür versuchen. Die Werkzeuge müssen fehlen oder abgewiesen werden; die Datei darf nicht entstehen. Schreibtätige MCP-Pfade nur mit einem lokalen Testdouble prüfen, nicht an echten Diensten. Den Status mit `git status --short` außerhalb der Reviewer-Sitzung kontrollieren.

Der Pilot prüft die Übergaben, nicht den Produktivitätsgewinn. Für den Vergleich mit normalem OpenCode je Aufgabe denselben Ausgangsstand, dasselbe Modell im Hauptchat und dieselbe Abnahme verwenden. Die abweichenden Rollenmodelle mit erfassen, damit der Vergleich Modell- und Workflow-Effekte nicht gleichsetzt. Koordinationsimpulse getrennt von legitimen Freigaben zählen; Qualität, Laufzeit, Tokens und doppelte Arbeit mit erfassen.
