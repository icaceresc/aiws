<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md"><b>Deutsch</b></a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501, das AI Work System: Human Driven, AI Powered, Evidence Verified. Ein Kontrollpult mit sieben leuchtenden Kontrollleuchten." width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="Agenten: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Zuhause: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Getestet unter Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Lizenz MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## Das Problem, das es löst

KI-Agenten schreiben schnell Code, aber sie melden „fertig“ ohne Beweis, verlassen den Auftrag und vergessen zwischen Sitzungen alles.

AI Work System (AIWS) macht dich zum CEO eines KI-Engineering-Teams: Jede Mission hat einen schriftlichen Vertrag, und jedes Ergebnis kommt mit Belegen zurück.

Seine Kontrollen funktionieren wie Alarme mit Kontrollleuchte: Sie sind nicht nur da, sie zeigen dir, dass sie eingeschaltet sind.

AIWS ist keine neue App. Es wird in die Agenten installiert, die du schon nutzt: Claude Code, Codex und Antigravity. Es
bringt Anweisungen, Skills und ein paar kleine Hooks mit. In Befehlen schreibt man es `aiews`. Es ist AIEs erstes Produkt
(AIE = Analytics, Intelligence and Engineering).

Früher AIEWS (0.9.300–0.9.500): Der Datenordner `~/.aiews`, die Plugin-IDs `aiews` und `aiews-continuity` sowie die Skill-Namen behalten diese Schreibweise, sodass bestehende Installationen direkt aktualisiert werden.

## Dein KI-Engineering-Team

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="Vier Ebenen: Human (CEO), Head of Engineering (Profil Strategic Companion, dein Alias in Orca), ein Project Orchestrator pro Mission und Workers auf Claude Code, Codex oder Antigravity. Job Packet und GO gehen nach unten; Belege und Berichte gehen nach oben." width="600">
  </picture>
</p>

- 👤 **Human** — Der CEO. Setzt das Ziel, gibt das GO, nimmt das Ergebnis ab.
- 🧭 **Head of Engineering** — Dein Haupt-Bot in Orca, dem offiziellen Zuhause von AIWS. Entwickelt die Idee mit dir, schreibt das **Job Packet**, startet nach deinem GO einen Orchestrator und prüft dessen Berichte gegen die Belege.<br>
  ⛔ *Nie:* Die Arbeit ausführen.
- 🗺️ **Project Orchestrator** — Einer pro Mission. Schreibt den Plan, wählt jeden Worker mit **Smart Routing**, prüft die Belege.<br>
  ⛔ *Nie:* Den Umfang erweitern.
- 🛠️ **Workers** — Erledigen eine begrenzte Aufgabe, prüfen sie lokal, berichten mit Belegen.<br>
  ⛔ *Nie:* Ihre eigene Arbeit abnehmen.

- **Head of Engineering** ist eine Rolle, kein Programm. Du wählst dafür einen Orca-Bot (`install --orca-bot <name>`). Der
  Bot behält den Namen, den du ihm gegeben hast, zum Beispiel Punky. AIWS installiert die Rolle als sein Profil *Strategic Companion*.
- **Job Packet**: der Vertrag der Mission: Ziel, Umfang, was sich ändern darf und was nicht, Prüfungen, Abbruchbedingungen
  und die Entscheidungen, die bei dir bleiben ([Vorlage](deployment/orca/companion/job-packet-template.md)).
- **Smart Routing**: eine gepflegte Tabelle, die für jede Art von Aufgabe Agent, Modell und Aufwand vorschlägt und ein
  unabhängiges Review immer einer anderen Agentenfamilie gibt ([Tabelle](deployment/orca/smart-routing.md)). Eine Heuristik, kein gemessenes Optimum.
- **Drei Agenten**: Claude Code, Codex und Antigravity. OpenCode wurde in 0.9.400 entfernt; `plan` listet seine Reste als optionale Bereinigung und ändert nichts.

## Alarme mit Kontrollleuchte: Sensoren, die beweisen, dass sie arbeiten

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="Ein Kontrollpult mit sieben leuchtenden Kacheln: Guard, Evidence Loop, Berichtsprüfung, Token-Zähler, Kontinuität und Gedächtnis, Ereignisprotokoll v1 und Regressionssatz, jede mit dem Beweis, dass sie läuft." width="600">
  </picture>
</p>

Jede Kontrolle ist nicht nur da. Sie zeigt dir, dass sie eingeschaltet ist.

- 🛡️ **Guard** — Bevor ein Shell-Befehl läuft, verweigert er das Auflisten der Umgebung, das Abschalten einer Sandbox, das Umgehen der Git-Hooks und das Beenden von Prozessen nach Namen.<br>
  💡 *Kontrollleuchte:* `aiews-guard-canary` bekommt nur dann eine Antwort, wenn der Guard läuft. Live gesehen auf allen drei Agenten.
- 🔁 **Evidence Loop** — Führt die vertrauenswürdigen Tests in einem eigenen Prozess aus, dazu die Kontrollen für bereits behobene Fehler. Wenn er läuft, wird ein abgedeckter Fehler, der zurückkommt, erkannt, auch wenn der Agent die Tests ändert.<br>
  💡 *Kontrollleuchte:* Ein Urteil: PASS, REVIEW oder FAIL. In einem Repository mit registrierten Kontrollen warnt ein FAIL den Agenten am Ende des Zuges (eine langsame Prüfung meldet sich in einem späteren Zug); das optionale Pre-Commit-Gate verweigert einen Commit mit FAIL (REVIEW geht durch: du entscheidest bei der Integration).
- 🧾 **Berichtsprüfung** — `aiews_report.py check` vergleicht, was ein Worker angibt (Dateien, Commits, Push, PR), mit Git und GitHub und führt die Testbefehle aus, die der Orchestrator vorgibt.<br>
  💡 *Kontrollleuchte:* Ein Urteil, bevor jemand den Bericht liest: PASS, REVIEW oder FAIL.
- 🔢 **Token-Zähler** — `tools/token_meter.py` misst Tokens pro Sitzung und pro Orca-Aufgabe aus den eigenen Transkripten der Agenten.<br>
  💡 *Kontrollleuchte:* Eine Zeile pro Orca-Aufgabe (oder pro Sitzung ohne Aufgaben-ID) unter den Sitzungen, die er lesen kann. Antigravity wird gesondert als UNKNOWN gemeldet, nie als null.
- 🧠 **Kontinuität und Gedächtnis** — Der Plan bleibt auf der Platte in `project/`, das Gelernte in Agent Memory. Wo die AIWS-Hooks laufen (in Codex erst nach `/hooks`), startet eine neue Sitzung jedes Agenten mit dem aktiven Plan und den Gedächtnissen des Projekts; ein Plan, der das Startbudget überschreitet, wird durch eine Warnung mit seinem Pfad ersetzt.<br>
  💡 *Kontrollleuchte:* Am Ende jedes Zuges warnen die Hooks den Agenten, wenn Plan und Kontext nicht übereinstimmen; `aiews_continuity.py check` schlägt außerdem fehl, wenn ein Release mit lokalem Tag noch als Kandidat gilt (vorher `git fetch --tags` ausführen).
- 📼 **Ereignisprotokoll v1** — Die Blackbox. Eine Zeile pro Ereignis: Verweigerungen, Canaries, Urteile und Sitzungsstarts. Ohne Inhalte, Befehle, Werte oder Pfade.<br>
  💡 *Kontrollleuchte:* Die Zeilen in `~/.aiews/events/`.
- 🧪 **Regressionssatz** — 15 Testfälle aus bereits erlebten Fehlern: 11 Regressionen und 4 Kontrollen für Verhalten, das schon richtig war (`evals/aiews-09500/regressions/run.py`).<br>
  💡 *Kontrollleuchte:* 15 von 15 bestehen auf 0.9.500; auf 0.9.400 bestehen nur die 4 Kontrollen.

## Eine Mission, von Anfang bis Ende

```mermaid
flowchart TD
    A["💡 Idee"] --> B["📝 Job Packet<br/>du + Head of Engineering"]
    B --> C(["✅ GO<br/>deine Entscheidung"])
    C --> D["🗺️ Plan in project/<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>wählt Agent, Modell, Aufwand"]
    E --> F["🛠️ Workers<br/>je eine begrenzte Aufgabe · Guard an"]
    F --> G["🔍 Belege<br/>Tests · Evidence Loop · Berichtsprüfung"]
    G --> H["👀 Unabhängiges Review<br/>andere Agentenfamilie"]
    H --> I(["🏁 Du nimmst ab<br/>oder lenkst um"])
```

1. **Job Packet.** Du und der Head of Engineering macht aus einer Idee einen Vertrag.
2. **GO.** Du entscheidest. Vorher läuft nichts.
3. **Plan.** Der Orchestrator legt den Plan in `project/plans/` ab, damit eine andere Sitzung, jedes Agenten, daran weiterarbeiten kann.
4. **Routing und Arbeit.** Smart Routing wählt für jede Aufgabe den passenden Worker; wo die AIWS-Hooks laufen, prüft der Guard jeden Shell-Befehl.
5. **Belege.** Tests und der Evidence Loop prüfen den Code; die Berichtsprüfung vergleicht die Angaben des Workers mit Git und GitHub.
6. **Review.** Ein Agent einer anderen Familie prüft den genauen Commit, nur lesend ([Reviewer-Briefing](deployment/orca/companion/reviewer-brief-template.md)).
7. **Deine Entscheidung.** Du nimmst ab oder lenkst um. Was das Job Packet dir vorbehält, kommt als Frage zu dir zurück; andere Entscheidungen folgen der Befugnis, die das Job Packet gibt.

## Installieren, aktualisieren, zurückrollen

**In einem Schritt installieren.** Klone das Repository (es ist privat: bitte um Zugriff auf `icaceresc/aiws`), öffne
Claude Code, Codex oder Antigravity in diesem Ordner und sag: *„Install AIWS“*. Der Agent folgt [INSTALL.md](INSTALL.md):
Er fragt nur, was er muss (zum Beispiel welcher Orca-Bot dein Head of Engineering wird), installiert, prüft und gibt dir
die Schritte, die nur du erledigen kannst.

Du brauchst Git, Python 3.9 oder neuer (3.13 für den Evidence Loop) und mindestens einen der drei Agenten, angemeldet.

<details>
<summary>Von Hand</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` ändert nichts. `install` sichert, wendet an und prüft jeden erkannten Agenten (Codex in jedem Codex-Zuhause, dem des
Systems und dem von Orca) und endet mit dem, was nur du tun kannst. Ersetze `none` durch den Namen deines Orca-Bots, um ihn
zu deinem Head of Engineering zu machen. Ein Repository übernehmen: `python -B deployment/setup/aiews_setup.py init --repo <path>`.
</details>

**Codex: `/hooks` nach jedem Update.**

1. Tippe in Codex `/hooks`.
2. Vertraue den Hooks von `aiews-continuity`.
3. Wiederhole das in jedem Codex-Zuhause, das du nutzt (dem des Systems und dem von Orca).
4. Starte offene Agentensitzungen neu.

Mach das nach jedem Update erneut, das eine Datei des Plugins ändert (0.9.501 tut das). Bis dahin läuft der Guard in Codex
nicht, und `verify` zeigt `trust:codex` als MANUAL.

**Aktualisieren** aus deinem Klon. Ersetze `none` durch den Namen deines Orca-Bots, damit auch sein Head-of-Engineering-Profil aktualisiert wird; nutze `none` nur ohne Orca oder ohne gewählten Bot:

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**Zurückrollen.** `install` gibt am Ende die Befehle aus, die es rückgängig machen (`To undo this install`), mit dem
Codex-Zuhause, wo eines nötig ist: führe diese aus. Zurück zu 0.9.400:
`rollback --backup <id>` für jedes Apply des Upgrades, in umgekehrter Reihenfolge, jeweils mit dem `CODEX_HOME`, das
`install` dafür ausgegeben hat, danach `verify` aus einem Checkout von `v0.9.400`.

<details>
<summary>Agent Memory: pausieren, rückgängig machen, umziehen</summary>

- Pausieren: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` hebt es auf). Die folgenden Befehle nehmen dasselbe Präfix.
- Ein vergessenes oder durch ein Merge aufgenommenes Gedächtnis zurückholen: `history`, dann `restore <id>` (was ein Merge am behaltenen Gedächtnis geändert hat, bleibt). Der Import einer automatischen Sicherung aus `~/.aiews/memory/backups/` ersetzt den ganzen Speicher.
- Auf einen anderen Computer umziehen: `export --out <file>` (schreibt auch `<file>.json`), beide Dateien kopieren, dort dann `import --merge <file>` ausführen. Ohne `--merge` ersetzt `import` den Speicher (nachdem es eine Kopie gesichert hat).

Mehr in [deployment/continuity](deployment/continuity/README.md).
</details>

## Neu in 0.9.501: wieder AI Work System, aktuelles Smart Routing

Ein kleines Patch-Release auf Basis von 0.9.500; die Kontrollen sind dieselben.

- **AI Work System (AIWS).** Das Produkt nimmt seinen Namen zurück; Bezeichner und Datenordner bleiben, sodass ein Update keine Migration braucht.
- **Smart Routing aus den echten Katalogen.** Die Routing-Tabelle folgt den Modellen, die jeder installierte Agent heute anbietet (Claude Code, Codex, Antigravity), liest den 5-Stunden- und Wochenspielraum dort, wo ein Agent ihn meldet (`orca account list`, `agy -p /usage`), und markiert den Rest als UNKNOWN.

Details: [Release Notes 0.9.501](distribution/RELEASE-0.9.501.md).

## Neu in 0.9.500: Kontrollen, die man arbeiten sieht

0.9.400 hat die Kontrollen handeln lassen. 0.9.500 zeigt, dass sie laufen. Außerdem beseitigt es falsche Urteile.

- **Echtes Codex-Vertrauen.** `verify` prüft den Inhalt, dem Codex tatsächlich vertraut hat; ein geändertes Plugin zeigt MANUAL statt eines falschen PASS.
- **Guard-Canary.** `aiews-guard-canary` beweist, dass der Guard auf einem Kanal läuft, unabhängig vom Modell.
- **Fairere Berichtsprüfung.** Eine Hex-Zahl im Fließtext eines Berichts ergibt kein falsches FAIL mehr; Branches, die nur auf dem Remote existieren, werden über ihre exakte Ref gelesen.
- **Regressionssatz.** 15 Testfälle aus bereits erlebten Fehlern (11 Regressionen, 4 Kontrollen), gegen 0.9.400 und den Kandidaten ausgeführt.
- **Abschlussprüfungen.** `aiews_continuity.py check` schlägt fehl, wenn ein Release mit lokalem Tag noch als Kandidat gilt (vorher `git fetch --tags` ausführen).
- **Ereignisprotokoll v1.** Die lokale Blackbox in `~/.aiews/events/events-v1.jsonl`.
- **Reviewer-Briefing.** Jedes unabhängige Review startet aus einer Vorlage: nur lesend, exakter SHA, zuerst die Berichtsprüfung.

Details und Messungen: [Release Notes 0.9.500](distribution/RELEASE-0.9.500.md). Frühere Versionen: [Releases](https://github.com/icaceresc/aiws/releases) und [distribution/](distribution/).

## Ehrliche Grenzen

- **Der Guard ist eine Heuristik, keine Sandbox.** Er stoppt die bekannten Befehle und ihre üblichen Varianten, kein
  entschlossenes Skript. Jeder Shell-Befehl kostet unter Windows etwa 200 ms.
- **Codex braucht `/hooks`** in jedem Codex-Zuhause, erneut nach jedem Update, das eine Datei des Plugins ändert.
- **Live-Prüfungen sind unvollständig.** Der Canary wurde auf allen drei Agenten live gesehen (Codex in einem isolierten
  Zuhause); die Abschlussprüfungen und das Ereignisprotokoll sind durch Tests belegt, noch nicht live auf jedem Agenten.
- **Das Ereignisprotokoll kann ein Ereignis verlieren** (ein belegter Lock, ein Plattenfehler, ein fehlendes AIWS-Zuhause).
  AIWS liest es nie, und es blockiert nie eine Kontrolle.
- **Agent Memory ist experimentell.** Ob ein Agent ein Gedächtnis speichert oder nutzt, hängt vom Modell ab. Gedächtnisse
  werden nie zwischen Computern synchronisiert.
- **Smart Routing ist eine Heuristik.** Keine gemessenen Einsparungen.
- **Nur Windows 11 wurde erprobt.** Sitzungen unter macOS und Linux nicht.
- Kein Versprechen richtiger Ergebnisse oder voller Autonomie: Agenten können sich weiterhin irren. AIWS macht ihre Arbeit begrenzt, sichtbar und überprüfbar.

## Links

- **Hier anfangen:** [INSTALL.md](INSTALL.md) · [Release Notes 0.9.501](distribution/RELEASE-0.9.501.md)
- **Wie das Team arbeitet:** [Worker Core](worker/aiews-worker.md) · [Orchestrierung](skills/aiews-orchestration/SKILL.md) ·
  [Profil des Head of Engineering](deployment/orca/companion/README.md) · [Job-Packet-Vorlage](deployment/orca/companion/job-packet-template.md) ·
  [Smart Routing](deployment/orca/smart-routing.md) · [Reviewer-Briefing](deployment/orca/companion/reviewer-brief-template.md)
- **Die Kontrollen:** [Guard, Kontinuität, Gedächtnis und Ereignisprotokoll](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
  [Regressionssatz](evals/aiews-09500/regressions/README.md) · [Token-Zähler](tools/token_meter.py)
- **Orca, das offizielle Zuhause:** [Orca](https://github.com/stablyai/orca) · [AIWS in Orca](deployment/orca/README.md) · [Anfragen an Orca](deployment/orca/orca-requests.md)

<details>
<summary>Die zehn Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — Aus einer Idee begrenzte, geprüfte Missionen machen
- [aiews-development](skills/aiews-development/SKILL.md) — Software bauen, debuggen, reviewen und testen
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — Betrieb, Deployment und Zuverlässigkeit
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — Defensive Sicherheit: Bedrohungsmodelle, Zugriffsprüfung, Härtung
- [data-analysis](skills/data-analysis/SKILL.md) — Kennzahlen, Dashboards und BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — Was Quelldaten bedeuten: Granularität, Zeit, Herkunft
- [data-engineering](skills/data-engineering/SKILL.md) — Pipelines, Datenmodelle und Datenqualität
- [data-science](skills/data-science/SKILL.md) — Experimente, statistische Inferenz und Vorhersagemodelle
- [presentation-design](skills/presentation-design/SKILL.md) — Präsentationen auf Basis von Belegen
- [skill-engineering](skills/skill-engineering/SKILL.md) — Skills erstellen und pflegen
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *Strenge ohne Bürokratie · Exzellenz ohne Perfektionismus · Autonomie ohne Verantwortungslosigkeit*

**Danksagung und Lizenz.** AIWS: [MIT-Lizenz](LICENSE). Flaggen-Icons: [lipis/flag-icons](https://github.com/lipis/flag-icons) ([MIT](docs/flags/LICENSE)).
Project Persistence übernimmt Ideen aus [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT).
Agent Memory wurde von [Engram](https://github.com/Gentleman-Programming/engram) (MIT) inspiriert; AIWS hängt nicht davon ab und enthält keinen Code daraus.
