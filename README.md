# Coding-Sandbox: Codex und opencode im Container

Ein abgeschotteter Docker-Container für KI-gestütztes Programmieren. Darin
laufen zwei Coding-Agenten – beide oder nur einer davon, siehe
[Nur ein Werkzeug](#nur-ein-werkzeug):

* **Codex** (OpenAI), angemeldet mit dem eigenen ChatGPT-Abo
* **opencode** in der Telekom-Variante (`@telekom/opencode-cli`), eingerichtet
  für AI Foundation Services / LLM Hub und für Telecontext (GitLab und Doku
  zur Entwicklungsinfrastruktur); API-Keys trägt man selbst im TUI ein

Der Quellcode bleibt auf dem eigenen Rechner. Der Container sieht nur den
Projektordner, nicht das restliche Home-Verzeichnis, keine SSH-Keys und keine
Zugangsdaten des Hosts.

Unterstützt: **macOS** (Apple Silicon und Intel) und **Windows über WSL2**.
Natives Linux funktioniert genauso wie WSL2.

---

## Inhalt

1. [Voraussetzungen](#voraussetzungen)
2. [Schnellstart](#schnellstart)
3. [Nur ein Werkzeug](#nur-ein-werkzeug)
4. [Codex anmelden](#codex-anmelden)
5. [opencode einrichten](#opencode-einrichten)
6. [Täglicher Gebrauch](#täglicher-gebrauch)
7. [Autonom arbeiten lassen](#autonom-arbeiten-lassen)
8. [CoCuRo-Agenten](#cocuro-agenten)
9. [Firmenproxy und Zertifikate](#firmenproxy-und-zertifikate)
10. [Projekte und Dateien](#projekte-und-dateien)
11. [Aktualisieren](#aktualisieren)
12. [Was isoliert ist und was nicht](#was-isoliert-ist-und-was-nicht)
13. [Fehlersuche](#fehlersuche)
14. [Aufbau des Repos](#aufbau-des-repos)

---

## Voraussetzungen

Gebraucht wird eine Docker-Engine mit `docker compose`, sonst nichts. Node,
Codex und opencode müssen auf dem Rechner **nicht** installiert sein.

### macOS

Eine der folgenden Varianten:

| Variante | Hinweis |
|---|---|
| Docker Desktop | Lizenzpflichtig für größere Unternehmen – prüfen, ob eine Firmenlizenz besteht |
| [Colima](https://github.com/abiosoft/colima) | Frei: `brew install colima docker docker-compose && colima start --cpu 4 --memory 8` |
| Rancher Desktop | Frei, Einstellung „dockerd (moby)“ wählen |

Unter Colima nach der Installation einmal `docker compose version` prüfen.
Fehlt das Plugin: `mkdir -p ~/.docker/cli-plugins && ln -sfn "$(brew --prefix)/opt/docker-compose/bin/docker-compose" ~/.docker/cli-plugins/docker-compose`.

### Windows (WSL2)

1. WSL2 mit Ubuntu einrichten (PowerShell als Admin): `wsl --install -d Ubuntu`
2. Docker bereitstellen, **eine** der beiden Varianten:
   * **Docker Desktop** mit aktivierter WSL-Integration für die Ubuntu-Distribution
     (*Settings → Resources → WSL integration*), oder
   * **Docker Engine direkt in WSL2** (ohne Docker Desktop, keine Lizenzfrage):
     ```bash
     curl -fsSL https://get.docker.com | sh
     sudo usermod -aG docker "$USER"     # danach WSL neu starten: wsl --shutdown
     ```
     Läuft systemd in WSL nicht, die Engine mit `sudo service docker start` starten.
3. **Alles Weitere in der WSL-Shell.** Das Repo gehört ins Linux-Dateisystem
   (`~/…`), nicht nach `/mnt/c/…` – dort ist es langsam und Dateirechte gehen
   kaputt.

PowerShell- oder `cmd`-Skripte gibt es bewusst nicht: unter Windows ist WSL2
der Weg.

---

## Schnellstart

```bash
git clone <repo-url> ~/coding-sandbox
cd ~/coding-sandbox
./sandbox.sh doctor        # prüft Docker, Netz, Proxy – legt beim ersten Mal .env an
./sandbox.sh               # baut das Image (einige Minuten) und öffnet eine Shell
```

Hinter dem Firmenproxy vorher [Firmenproxy und Zertifikate](#firmenproxy-und-zertifikate)
erledigen, sonst scheitert schon der Build.

Beim ersten Start passiert automatisch:

* Codex bekommt die Vorlage `config/codex/config.toml`.
* opencode holt die AIE-Konfiguration – das entspricht
  `opencode auth login https://plugins.dev.aie.ai.t-systems.net`.
  Die AIE-Registry (`npm config set @aie:registry …`) ist bereits im Image
  hinterlegt. Ein noch unverändertes `opencode.json` aus einem Start mit
  opencode V1 wird durch die V2-Vorlage ersetzt; die alte Datei bleibt als
  `opencode.json.v1.bak` daneben.
* Git-Name und -E-Mail werden vom Host übernommen (oder aus der `.env`).

Danach fehlen nur noch die persönlichen Anmeldungen, siehe die nächsten
Abschnitte. Wer nur eines der Werkzeuge nutzt, braucht auch nur dessen
Anmeldung.

---

## Nur ein Werkzeug

Standardmäßig kommen beide Agenten ins Image. Wer nur einen braucht, schaltet
den anderen in der `.env` ab:

```
INSTALL_CODEX=true
INSTALL_OPENCODE=false
```

Danach `./sandbox.sh rebuild`. Das Image wird kleiner, und Begrüßung,
`status` und `doctor` zeigen nur noch das installierte Werkzeug. Ruft man das
fehlende trotzdem auf (`./sandbox.sh opencode`), sagt das Skript, welchen
Schalter man umlegen muss. Mindestens eines der beiden muss an sein.

Ohne Rebuild geht es auch: beide installiert lassen und die Anmeldung des
ungenutzten Werkzeugs einfach weglassen. Die Werkzeuge hängen nicht
voneinander ab; `doctor` meldet die fehlende Anmeldung dann nur als Hinweis.

---

## Codex anmelden

Einmalig, die Anmeldung bleibt im Volume `codex-home` erhalten:

```bash
./sandbox.sh login codex
```

Es erscheint ein Link zu `auth.openai.com`. Diesen **im Browser auf dem
eigenen Rechner** öffnen (unter WSL2: im Windows-Browser) und mit dem
ChatGPT-Konto anmelden. Der Browser leitet danach auf `localhost:1455` zurück;
das Skript reicht diese Rückleitung in den Container durch.

**Alternative ohne Rückleitung** (falls der Browser „Seite nicht erreichbar“
meldet):

```bash
./sandbox.sh login codex --device
```

Dafür muss in ChatGPT unter *Einstellungen → Sicherheit* die
Gerätecode-Anmeldung erlaubt sein; bei Workspace-Konten aktiviert das ein
Admin.

**Bereits auf dem Host angemeldet?** Dann lässt sich die vorhandene Datei
übernehmen:

```bash
./sandbox.sh import-codex-auth            # nimmt ~/.codex/auth.json
```

Starten:

```bash
./sandbox.sh codex          # oder in der Sandbox-Shell: codex
```

Prüfen: `codex login status`.

### Codex-Voreinstellungen

`config/codex/config.toml` wird beim ersten Start nach `~/.codex/config.toml`
im Container kopiert und gehört danach dem Nutzer. Die wichtigsten Punkte:

* `sandbox_mode = "danger-full-access"` – klingt drastisch, gilt aber nur
  **innerhalb** des Containers. Codex' eigene Linux-Sandbox (Landlock/seccomp)
  läuft in unprivilegierten Containern nicht zuverlässig; die Isolation
  übernimmt hier der Container.
* `approval_policy = "on-request"` – das Modell entscheidet selbst, wann es
  um Erlaubnis bittet, und wartet dann auf dich. Codex 0.177 kennt nur noch
  diesen Wert und `never` (nie fragen); `never` steckt im Profil `auto` für
  unbeaufsichtigte Läufe, siehe [Autonom arbeiten lassen](#autonom-arbeiten-lassen).
* `forced_login_method = "chatgpt"` – Anmeldung über das Abo, nicht per API-Key.

Zum Vergleich: Ganz ohne Konfiguration startet Codex hier mit `read-only` und
`on-request` – dann scheitert fast jeder schreibende Befehl.

Vorlagen nach Änderungen neu einspielen (überschreibt eigene Anpassungen):
`./sandbox.sh reseed`.

---

## opencode einrichten

Die AIE-Konfiguration (Provider, Modelle, Voreinstellungen) ist nach dem
ersten Start schon da. Es fehlt nur der eigene API-Key:

```bash
./sandbox.sh opencode       # oder in der Sandbox-Shell: opencode
```

Im TUI:

1. `/connect` eingeben
2. Provider wählen, z. B. **AI Foundation Services**
3. API-Key einfügen
4. Modell mit `/models` wählen

Die Keys und Anmeldungen (GitHub Copilot, Telecontext) liegen danach im Volume
`opencode-data` und überstehen Neustarts und Rebuilds. Weitere Provider (auch
eigene, etwa ein OpenAI-kompatibler Endpunkt) lassen sich jederzeit auf
demselben Weg ergänzen.

**Telecontext (GitLab, Doku zur Entwicklungsinfrastruktur)** ist als einziger
MCP-Server eingerichtet:

```
https://telecontext.telekom.net/mcp?toolCategories=gitlab,knowledge
```

Der Name `telecontext` ist absichtlich derselbe wie in der AIE-Grundkonfiguration,
die nur die Werkzeugsuche bringt. Der Eintrag in `config/opencode/opencode.json`
ersetzt ihn, damit es nicht zwei Verbindungen zum selben Dienst gibt. Nach der
ersten Einrichtung einmalig anmelden: im TUI `/mcps`, `telecontext` wählen und
den Link im Browser öffnen. Prüfen: `opencode mcp list` zeigt
`telecontext connected`. Weitere Kategorien (etwa `jira`, `confluence`) hängt
man bei Bedarf an die URL; sie belegen dann in jeder Anfrage Kontext.

Berechtigungen: opencode führt Werkzeuge standardmäßig ohne Rückfrage aus.
Gefragt wird beim Lesen von `.env`-Dateien und bei allem, was ein Projekt oder
eine Rolle in `permissions` ausdrücklich auf `ask` setzt. Die Vorlage
`config/opencode/opencode.json` erlaubt Zugriffe außerhalb des Projektordners
(`external_directory`), weil Werkzeuge im Container oft `/tmp` brauchen, und
setzt die Verdichtungsschwelle (`compaction.buffer`) auf 450.000 Tokens. Sie
wird beim ersten Start nach `~/.config/opencode/opencode.json` kopiert.

Hat das automatische Holen der AIE-Konfiguration beim Start nicht geklappt
(zum Beispiel weil der Proxy noch fehlte):

```bash
./sandbox.sh login opencode
```

Prüfen: `opencode auth list`, `opencode models` und `opencode mcp list`.

---

## Täglicher Gebrauch

```bash
./sandbox.sh                   # hineinspringen (Shell, siehe DEFAULT_ENTRY)
./sandbox.sh codex             # direkt Codex
./sandbox.sh opencode          # direkt opencode
./sandbox.sh run npm test      # einzelner Befehl im Container
./sandbox.sh status            # läuft er? welche Versionen?
./sandbox.sh doctor            # Selbsttest
./sandbox.sh stop              # anhalten (Anmeldungen bleiben)
./sandbox.sh help              # alle Befehle
```

Ruft man `./sandbox.sh` aus einem Unterordner des Workspaces auf, landet man
im passenden Ordner unter `/work`:

```bash
cd ~/coding-sandbox/workspace/mein-projekt
../../sandbox.sh codex         # startet in /work/mein-projekt
```

Tipp: ein Alias in `~/.zshrc` bzw. `~/.bashrc` spart Tipparbeit:
`alias sbx="$HOME/coding-sandbox/sandbox.sh"`.

Der Container läuft im Hintergrund weiter und startet nach einem Neustart von
Docker automatisch. Mehrere Shells gleichzeitig sind kein Problem.

### Sandbox für das Projekt im aktuellen Ordner: `sbx`

`./sbx` startet die Sandbox für den Ordner, in dem man steht – egal, wo das
Projekt liegt. Einmalig als Befehl `sbx` verfügbar machen:

```bash
ln -s ~/coding-sandbox/sbx ~/.local/bin/sbx
```

Dann im Projektordner aufrufen, mit denselben Befehlen wie `sandbox.sh`:

```bash
cd ~/irgendein-projekt
sbx opencode                # opencode in diesem Projekt
sbx run npm test            # Befehl im Projekt
sbx auto opencode -t 2h "Auftrag"
sbx                         # Shell (siehe DEFAULT_ENTRY)
```

Jedes Projekt bekommt einen eigenen Container `sbx-<ordner>` mit dem Projekt
als `/work`. Mehrere Projekte lassen sich damit gleichzeitig offen haben.

* **Sitzungen:** Jedes Projekt hat eigene opencode-Sitzungen und
  Hintergrund-Läufe. `opencode --continue` setzt nur eine Sitzung desselben
  Projekts fort.
* **Anmeldungen:** Codex, GitHub CLI und die opencode-Konfiguration teilen
  sich alle Sandboxes. Die opencode-Anmeldungen (API-Keys, Telecontext) werden
  beim ersten Start eines Projekts aus der Standard-Sandbox übernommen. Einen
  später geänderten Key überträgt man mit `sbx sync-auth` im betreffenden
  Projekt; es gewinnt jeweils der neuere Stand.
* **Standard-Workspace:** Liegt der Ordner im `WORKSPACE_DIR` der `.env`,
  gilt die Standard-Sandbox `coding-sandbox` wie bisher. Aufrufe aus einem
  Unterordner landen im passenden Verzeichnis unter `/work`.
* **Abgrenzung:** `~` und `/` werden als Projektordner abgelehnt, weil die
  Sandbox sonst das gesamte Home inklusive `.ssh` sehen würde. In der
  Projekt-Sandbox ist Codex' Browser-Anmeldung ohne feste Portnummer:
  dort `sbx login codex --device` verwenden.
* **Aufräumen:** `sbx destroy` löscht nur die Sandbox dieses Projekts samt
  Sitzungen; die Anmeldungen bleiben.

---

## Autonom arbeiten lassen

Für lange Aufgaben ohne Aufsicht – etwa „setze den Plan in `PLAN.md` um, bis
alle Tests grün sind“ – startet man einen Lauf im Hintergrund:

```bash
cd ~/coding-sandbox/workspace/mein-projekt
../../sandbox.sh auto codex "Setze PLAN.md Schritt für Schritt um. Nach jedem Schritt Tests ausführen und committen. Fertig, wenn alle Tests grün sind."
../../sandbox.sh auto opencode -f auftrag.md -t 4h
```

Der Lauf läuft in einer tmux-Sitzung im Container weiter, auch wenn das
Terminal geschlossen wird. Optionen:

| Option | Bedeutung |
|---|---|
| `-f datei` | Auftrag aus einer Datei statt von der Kommandozeile |
| `-t 4h` | Zeitgrenze (auch `90m`); Standard aus `AUTO_TIMEOUT` in der `.env`, leer = keine |
| `-m modell` | anderes Modell, bei opencode z. B. `aifs/claude-sonnet-4.6` |

Beobachten und steuern:

```bash
./sandbox.sh jobs              # alle Läufe: läuft / fertig (Exit-Code) / abgebrochen
./sandbox.sh log [lauf]        # Protokoll live verfolgen (Strg-C beendet nur das Zuschauen)
./sandbox.sh attach [lauf]     # in die Sitzung schalten, abkoppeln mit Strg-b, dann d
./sandbox.sh kill-job <lauf>   # abbrechen
```

Ohne Angabe nehmen `log` und `attach` den neuesten Lauf. Alles landet im
Workspace unter `.sandbox-logs/`: der Auftrag (`*.prompt.md`), das Protokoll
(`*.log`), der Exit-Code (`*.exit`) und bei Codex die letzte Antwort des
Modells (`*.result.md`). Liegt der Workspace selbst in einem Git-Repository,
`.sandbox-logs/` dort in die `.gitignore` aufnehmen.

### Was dabei eingestellt wird

**Codex** läuft mit `codex exec` und dem Profil `auto`
(`~/.codex/auto.config.toml`, Vorlage in `config/codex/`):
`approval_policy = "never"` und `sandbox_mode = "danger-full-access"`. Codex
fragt also nie nach; schlägt ein Befehl fehl, bekommt das Modell den Fehler
zurück und macht selbst weiter. Das Profil lässt sich auch interaktiv nutzen:
`codex -p auto`.

**opencode** läuft mit `opencode run --auto`. Das genehmigt alles, was sonst
eine Rückfrage auslösen würde. Ausdrückliche Verbote (`deny`) bleiben
bestehen, auch die der CoCuRo-Rollen.

### Damit ein langer Lauf gelingt

* **Im Git-Repository und auf einem eigenen Branch arbeiten.** Dann lässt sich
  alles prüfen und zurücknehmen. Außerhalb eines Repos warnt `auto`.
* **Ein klares Ende formulieren.** Das Modell hört auf, wenn es sich fertig
  glaubt. „Bis alle Tests grün sind“ oder eine Checkliste in einer Plandatei
  trägt weiter als eine offene Aufgabe.
* **Eine Zeitgrenze setzen.** Ein Lauf, der sich im Kreis dreht, verbraucht
  sonst stundenlang Kontingent.
* **Das ChatGPT-Abo hat Nutzungsfenster.** Ist das Kontingent erschöpft, endet
  der Codex-Lauf mit Fehler. Fortsetzen in der Sandbox-Shell mit
  `codex exec -p auto resume --last "Mach weiter"`.
* **Rechner wach halten.** Schläft der Laptop, pausiert auch Docker; wird
  Docker beendet oder der Container neu gestartet, enden laufende Läufe.
  Auf dem Mac hilft `caffeinate -i` in einem zweiten Terminal.

---

## CoCuRo-Agenten

Unter `config/opencode/agents/` liegen fünf Rollen für opencode. Sie gelten
schreibgeschützt unter `/etc/opencode/agents` in jedem Sandbox-Projekt:

| Rolle | Aufgabe |
|---|---|
| `cocuro_supervisor` | Koordiniert Entwicklung, Recherche, Projektarbeit und Review im Hauptchat |
| `cocuro_entwickler` | Setzt abgegrenzte Aufgaben um und testet; committet und pusht nur auf Auftrag |
| `cocuro_rechercheur` | Recherchiert lesend in Projekt, GitLab und Doku |
| `cocuro_projektarbeit` | Bereitet Anforderungen vor und pflegt beauftragt Wiki und Issues |
| `cocuro_reviewer` | Prüft unabhängig, ohne etwas zu ändern |

Jede Rolle bekommt nur die Werkzeuge, die sie braucht. Alles andere ist in
ihrer Datei verboten und wird dem Modell nicht einmal angeboten. In einer
neuen Sitzung `cocuro_supervisor` wählen und im Auftrag Ziel, Schreibbereich,
Abnahme und Testbefehle nennen. Für kleine Änderungen weiter den normalen
`build`-Agenten verwenden. Freigaben und den Pilotfall beschreibt
[`config/opencode/cocuro/README.md`](config/opencode/cocuro/README.md).

## Firmenproxy und Zertifikate

### Proxy

In der `.env` eintragen – gilt für den Build (apt, npm) und zur Laufzeit
(Codex, opencode, git, curl):

```
HTTP_PROXY=http://proxy.example.com:8080
HTTPS_PROXY=http://proxy.example.com:8080
NO_PROXY=localhost,127.0.0.1,.intern.example.com
```

Läuft auf dem Rechner ein lokaler Proxy-Helfer (px, cntlm o. Ä.) auf
`127.0.0.1:3128`, im Container stattdessen
`http://host.docker.internal:3128` verwenden. Der Helfer muss dann auch auf
Verbindungen aus dem Docker-Netz hören.

Docker Desktop holt das Basis-Image selbst; dafür den Proxy zusätzlich unter
*Settings → Resources → Proxies* eintragen. Bei der Docker Engine unter WSL2
gehört er in die Daemon-Konfiguration
(`/etc/systemd/system/docker.service.d/http-proxy.conf`).

### Zertifikate (TLS-Inspektion)

Bricht der Proxy TLS auf, braucht der Container das Firmen-Stammzertifikat.
Die PEM-Dateien (`*.crt` oder `*.pem`) nach `certs/` legen, danach
`./sandbox.sh rebuild`. Sie gelten dann für apt, npm, Codex, opencode, git,
curl und Python. Dateien in `certs/` werden nicht eingecheckt.

Export unter **macOS** (alle Stammzertifikate des System-Schlüsselbunds):

```bash
security find-certificate -a -p /Library/Keychains/System.keychain > certs/macos-system.pem
```

Export unter **Windows** (aus WSL heraus, Name des Zertifikats anpassen):

```bash
powershell.exe -NoProfile -Command \
  "Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -like '*Firmenname*' |
   ForEach-Object { '-----BEGIN CERTIFICATE-----'; [Convert]::ToBase64String(\$_.RawData, 'InsertLineBreaks'); '-----END CERTIFICATE-----' }" \
  | tr -d '\r' > certs/firma-root.crt
```

Ob es klappt, zeigt `./sandbox.sh doctor` (Abschnitt „Netz“).

---

## Projekte und Dateien

Standardmäßig ist `./workspace` im Repo der Projektordner; im Container heißt
er `/work`. Woanders liegende Projekte in der `.env` eintragen:

```
WORKSPACE_DIR=~/projekte
```

Danach `./sandbox.sh restart`. Nur dieser Ordner ist für den Container
sichtbar.

Repositories klont man am einfachsten in der Sandbox-Shell. Für GitHub ist
`gh` installiert (`gh auth login`, Zustand bleibt im Volume `gh-config`).
SSH-Keys sind bewusst nicht eingehängt; wer sie braucht, nimmt in
`compose.local.yaml` (siehe unten) einen nur lesenden Mount auf.

Persönliche Ergänzungen an `compose.yaml` – zusätzliche Mounts, Ports für
Dev-Server – gehören in eine eigene `compose.local.yaml` (nicht im Git), die
`sandbox.sh` automatisch mitlädt:

```yaml
services:
  sandbox:
    ports:
      - "127.0.0.1:5173:5173"
    volumes:
      - ${HOME}/.ssh:/home/dev/.ssh:ro
```

### Wo was liegt

| Was | Wo | Überlebt `rebuild`? | Überlebt `destroy`? |
|---|---|---|---|
| Quellcode | Host, `WORKSPACE_DIR` | ja | ja |
| Codex-Anmeldung und -Einstellungen | Volume `codex-home` | ja | nein |
| opencode-Keys und Sitzungen | Volumes `opencode-data`, `opencode-state`, `opencode-config` | ja | nein |
| gh-Anmeldung | Volume `gh-config` | ja | nein |
| selbst installierte npm-Tools | Volume `npm-global` | ja | nein |
| opencode-Sitzungen eines Projekts (`sbx`) | Volumes `sbx-<ordner>_opencode-*` | ja | ja (`sbx destroy` löscht sie) |

---

## Aktualisieren

```bash
git pull                   # neue Version dieses Repos
./sandbox.sh update        # neuestes Basis-Image, Codex und @telekom/opencode-cli
```

Feste Versionen lassen sich in der `.env` vorgeben, etwa
`CODEX_VERSION=0.177.4` und `OPENCODE_VERSION=2.4.4-aie`, danach
`./sandbox.sh rebuild`. Die Selbstaktualisierung von opencode ist im Container
abgeschaltet, damit alle denselben Stand haben. Frühere Sandbox-Versionen
nutzten `@aie/opencode` (V1) und die Variable `AIE_OPENCODE_VERSION`.

---

## Was isoliert ist und was nicht

Isoliert:

* Der Container sieht nur `WORKSPACE_DIR` (und die Vorlagen unter `config/`,
  nur lesend). Home-Verzeichnis, SSH-Keys und Schlüsselbund des Hosts sind
  nicht erreichbar.
* Er läuft als unprivilegierter Nutzer `dev`, `sudo` ist abgeschaltet
  (`ENABLE_SUDO=true` in der `.env` schaltet es ein – betrifft nur den
  Container).
* Kein Docker-Socket: aus der Sandbox lassen sich keine Container auf dem Host
  starten.
* CPU-, Speicher- und Prozessgrenzen (`SANDBOX_CPUS`, `SANDBOX_MEMORY`).
* Der einzige veröffentlichte Port ist `127.0.0.1:1455` für die
  Codex-Anmeldung, nur lokal erreichbar.

Nicht isoliert:

* **Ausgehendes Netz ist offen.** Die Agenten brauchen es für ihre Modelle, und
  Paketinstallationen sollen funktionieren. Ein Agent kann also grundsätzlich
  alles erreichen, was der Rechner erreicht – auch interne Dienste im
  Firmennetz.
* **Alles im Workspace ist les- und schreibbar** für die Agenten. Mit Git
  arbeiten und Änderungen vor dem Commit ansehen.
* Anmeldetoken liegen im Container (in Volumes). Ein Agent im Container kann
  sie lesen. Deshalb gehören keine produktiven Geheimnisse (Kunden-Zugangsdaten,
  Produktions-Keys) in den Workspace oder die `.env`.

Für Experimente mit fremdem oder nicht vertrauenswürdigem Code reicht das
nicht – dafür braucht es zusätzlich einen Netzfilter.

---

## Fehlersuche

Immer zuerst: `./sandbox.sh doctor`.

| Symptom | Ursache und Abhilfe |
|---|---|
| `Docker laeuft nicht` | Docker Desktop/Colima starten; WSL2 mit Engine: `sudo service docker start` |
| Build bricht bei `apt-get update` oder `npm install` ab | Proxy in `.env` fehlt, oder Firmenzertifikat fehlt in `certs/` |
| `certificate verify failed`, `self-signed certificate in chain` | Firmenzertifikat nach `certs/`, dann `./sandbox.sh rebuild` |
| `/work nicht beschreibbar` | Image mit anderer UID gebaut: `./sandbox.sh rebuild` |
| Codex-Login: Browser zeigt „Seite nicht erreichbar“ | Port 1455 auf dem Host belegt oder durch Sicherheitssoftware blockiert: `./sandbox.sh login codex --device` |
| opencode zeigt keine AIE-Modelle | `./sandbox.sh login opencode`, danach `opencode models` |
| `telecontext needs authentication` | Im TUI `/mcps`, `telecontext` wählen und im Browser anmelden; danach `opencode mcp list` |
| `exec format error` beim Start | Zeilenenden: Dateien wurden mit CRLF ausgecheckt. Repo in WSL (nicht unter Windows) klonen |
| Alles sehr langsam unter WSL2 | Repo bzw. `WORKSPACE_DIR` liegt unter `/mnt/c/…` – nach `~/…` verschieben |

Kompletter Neuanfang (löscht Anmeldungen und Einstellungen, nicht den Code):

```bash
./sandbox.sh destroy && ./sandbox.sh
```

---

## Aufbau des Repos

```
coding-sandbox/
├── sandbox.sh               Start- und Steuerskript (macOS, Linux, WSL2)
├── sbx                      Sandbox für den Ordner, in dem man steht (siehe oben)
├── compose.yaml             Dienst, Mounts, Volumes, Grenzen
├── compose.sbx.yaml         Ergänzung für Projekt-Sandboxes (sbx), nur gemeinsame Volumes
├── .env.example             Vorlage für die persönliche .env
├── docker/
│   ├── Dockerfile           Debian 13 + Node 24 + Codex und/oder @telekom/opencode-cli
│   ├── entrypoint.sh        Startlogik: Vorlagen, Git, AIE-Konfiguration
│   └── bashrc.sh            Prompt und Begrüßung
├── config/
│   ├── codex/config.toml      Vorlage für Codex (interaktiv)
│   ├── codex/auto.config.toml Codex-Profil für unbeaufsichtigte Läufe
│   ├── opencode/opencode.json Vorlage für opencode (Berechtigungen, MCP)
│   ├── opencode/agents/       CoCuRo-Rollen, nur lesend unter /etc/opencode/agents
│   └── opencode/cocuro/      CoCuRo: Anleitung und Pilotfall
├── certs/                   Firmenzertifikate (nicht im Git)
└── workspace/               Standard-Projektordner (nicht im Git)
```

Mit eingebaut: git, GitHub CLI, Python 3, build-essential, ripgrep, fd, jq,
tmux. Zusätzliche Debian-Pakete über `EXTRA_APT_PACKAGES` in der `.env`.
