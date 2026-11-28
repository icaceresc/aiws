<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md"><b>Deutsch</b></a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500, das AIE Work System: Human Driven, AI Powered, Evidence Verified" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Zuhause: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Agenten: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Zehn Skills" src="https://img.shields.io/badge/Skills-10-0338E0?style=flat-square">
  <img alt="Getestet unter Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Lizenz MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIE-WS ist das erste Produkt von AIE (AIE = Analytics, Intelligence and Engineering): eine
Arbeitsweise mit KI-Agenten, die verlässliche, überprüfbare Ergebnisse liefert. Du legst das Ziel
fest und behältst die Entscheidungen; Agenten erledigen abgegrenzte Aufgaben und belegen sie mit
Evidenz. AIE-WS wird in die Agenten installiert, die du ohnehin nutzt (Claude Code, Codex,
Antigravity), als Anweisungen, Skills und ein paar kleine Hooks. Es ist keine neue App
und kein neuer Dienst. In Befehlen und Dateinamen heißt es `aiews`; das Repository heißt `aie-ws`.

**In einer Minute:**

- **Du entscheidest.** Nichts Wichtiges geschieht ohne dein GO, und du nimmst das Ergebnis ab.
- **Agenten arbeiten in abgegrenzten Aufgaben.** Jede Mission hat einen schriftlichen Vertrag: Ziel, Grenzen, Prüfungen.
- **Evidenz statt Versprechen.** Jedes Ergebnis kommt mit Tests, Diffs und einem Bericht zurück, die du überprüfen kannst.

## Wer macht was

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="Vier Ebenen: Human (CEO, entscheidet, trägt die Verantwortung), Strategic Companion (ein Orca-Bot, der das Job Packet schreibt und nie ausführt), ein Project Orchestrator pro Mission und die Workers. Berichte mit Evidenz fließen nach oben zurück." width="680">
  </picture>
</p>

| Rolle | Was sie tut | Was sie nie tut |
|---|---|---|
| **Human** | Der CEO. Legt das Ziel fest, entscheidet, gibt das GO und nimmt das Ergebnis ab. Trägt die Verantwortung. | — |
| **Strategic Companion** | Ein Orca-Bot, den du konfigurierst. Reift deine Idee mit dir aus, schreibt das **Job Packet** (den Vertrag der Mission), fragt dich jede Entscheidung mit Buttons, startet nach deinem GO einen Orchestrator, prüft dessen Berichte anhand der Evidenz und sagt dir das Ergebnis. | Die Arbeit ausführen. |
| **Project Orchestrator** | Einer pro Mission. Schreibt den Plan, wählt für jede Aufgabe den passenden Worker, beaufsichtigt ihn und prüft die Evidenz. Fragt bei jedem Gate den Companion. | Den Umfang erweitern. Direkt mit dir sprechen. |
| **Workers** | Claude Code, Codex oder Antigravity. Erledigen eine abgegrenzte Aufgabe, prüfen sie lokal und berichten mit Evidenz. | Die eigene Arbeit abnehmen. |

**Head of Engineering, mit deinem eigenen Namen in Orca.** Der Haupt-Bot hat die Rolle Head of Engineering und nutzt das AIEWS-Profil Strategic Companion. Orca zeigt ihn unter dem Namen, den du wählst, zum Beispiel Punky: Es ist der Bot, den du bei `install --orca-bot <name>` angibst, keine neue Einstellung. Name, Persönlichkeit und Einstellungen gehören dir; AIE-WS liefert die Rolle, keine Identität. Eine breitere Hierarchie (Fach-Leads) ist weiterhin eine offene Entscheidung des Human und nicht Teil dieser Version.

## Wie eine Mission abläuft

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="Ein Kreislauf aus vier Schritten: 1 Job Packet, 2 GO, 3 Orchestrierung, 4 Bericht; danach beginnt die nächste Mission wieder bei 1." width="680">
  </picture>
</p>

1. **Job Packet.** Du und der Companion macht aus einer Idee einen Vertrag: Ziel, Umfang, was sich
   ändern darf und was nicht, Prüfungen und welche Entscheidungen bei dir bleiben.
2. **GO.** Du entscheidest. Vorher läuft nichts.
3. **Orchestrierung.** Der Orchestrator hält den Plan im Repository fest, startet Workers, prüft
   ihre Evidenz und bringt jede wesentliche Entscheidung als Frage zurück nach oben.
4. **Bericht.** Die Evidenz fließt nach oben: Workers → Orchestrator → Companion → du. Du nimmst
   ab oder steuerst um, und die nächste Mission beginnt mit einem neuen Job Packet.

## Der Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca ist das offizielle Zuhause und der Hauptkanal; die Agenten Claude Code, Codex und Antigravity funktionieren auch ohne Orca. Darunter der portable AIE-WS Core: Project Persistence, Agent Memory, Evidence Loop, Orchestration, Smart Routing und zehn Skills." width="680">
  </picture>
</p>

Der Software Garden ist alles, was unter jeder Sitzung und jedem Agenten wächst. Es ist in jedem
Agenten derselbe Core, und er hängt weder von Orca noch von einem Modell oder Anbieter ab.

| Teil | Was er für dich tut |
|---|---|
| **Project Persistence** | Jedes Repository hält seinen Kontext und seinen aktiven Plan in `project/`. Eine neue Sitzung, egal welchen Agenten, beginnt mit dem Wissen, was entschieden wurde und was als Nächstes kommt. |
| **Agent Memory** *(experimentell)* | Ein lokaler Speicher pro Computer. Agenten rufen beim Start einer Sitzung die Erkenntnisse des Projekts ab, speichern nach echter Arbeit neue und halten den Speicher aufgeräumt. Alles wird protokolliert und ist umkehrbar; nur du kannst endgültig löschen. |
| **Evidence Loop** | Ein Verifizierer, der die vertrauenswürdigen Tests in einem getrennten Prozess ausführt und eine Änderung ablehnt, die einen dokumentierten Fehler zurückbringt, selbst wenn der Agent die Tests bearbeitet hat. |
| **Orchestration** | Macht aus einer Idee abgegrenzte Missionen: planen, delegieren, prüfen. Wird vom Companion und vom Orchestrator genutzt. |
| **Smart Routing** | Eine gepflegte Tabelle, die für jede Art von Aufgabe Agent, Modell, Aufwand und Sitzung vorschlägt. Eine Heuristik, kein gemessenes Optimum. |
| **Worker Core** | Die gemeinsamen Regeln, denen jeder Agent folgt: untersuchen, umsetzen, prüfen, berichten und bei Entscheidungen anhalten, die nicht seine sind. |
| **Zehn Skills** | Spezialwissen, das geladen wird, wenn eine Aufgabe es braucht (unten). |

| Skill | Wofür |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | Aus einer Idee abgegrenzte, geprüfte Missionen machen |
| [aiews-development](skills/aiews-development/SKILL.md) | Software bauen, debuggen, reviewen und testen |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | Betrieb, Deployment und Zuverlässigkeit |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | Defensive Sicherheit: Bedrohungsmodelle, Zugriffsprüfung, Hardening |
| [data-analysis](skills/data-analysis/SKILL.md) | Kennzahlen, Dashboards und BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | Was Quelldaten bedeuten: Granularität, Zeit, Herkunft |
| [data-engineering](skills/data-engineering/SKILL.md) | Pipelines, Datenmodelle und Datenqualität |
| [data-science](skills/data-science/SKILL.md) | Experimente, statistische Inferenz und Vorhersagemodelle |
| [presentation-design](skills/presentation-design/SKILL.md) | Präsentationen auf Basis von Evidenz |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Skills erstellen und pflegen |

## Zuhause in Orca

[Orca](https://github.com/stablyai/orca) ist das offizielle Zuhause und der Hauptkanal von AIE-WS.
Orca startet die Agenten-CLIs, und jede lädt die AIE-WS-Plugins und den Worker Core, die der
Installer bereitgestellt hat; so erhält jeder Orca-Bot, -Orchestrator und -Worker AIE-WS ohne
Orca-spezifischen Code. Der Companion nutzt Orca-Bot-Items für deine Entscheidungen und
Orca-Workers für Missionen.

Der Core bleibt portabel: Ohne Orca arbeiten dieselben Agenten genauso, und jeder Agent kann in
dem Kanal, den du hast, die Rolle des Companion oder Orchestrator übernehmen.

Anleitungen: [Orca](deployment/orca/README.md) · [Companion-Profil](deployment/orca/companion/README.md) ·
[Job-Packet-Vorlage](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Orchestrator-Schleife](skills/aiews-orchestration/references/orca-loop.md)

## Unterstützte Agenten

Was in echten Sitzungen für 0.9.202 funktionierend beobachtet wurde (0.9.300 behält die Fähigkeiten und benennt die Plugins um):

| Agent | Worker Core und Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Ja | Automatisch | Automatisch |
| Codex (auch von Orca verwaltete Konten) | Ja | Automatisch, nachdem du den Hooks mit `/hooks` vertraut hast (erneut nach jedem Update, das eine Datei des Plugins ändert) | Automatisch nach `/hooks` |
| Antigravity | Ja | Automatisch | Automatisch (Speichern läuft wegen seiner Sandbox über eine kleine Warteschlange) |

## Ein Arbeitstag

1. Du sagst Claude Code: *„Bring die Testsuite zum Laufen. Kein Commit."*
2. Es liest den aktiven Plan aus `project/` und die Memories dieses Projekts, korrigiert den Code, führt die Tests aus und berichtet.
3. Bevor es fertig ist, speichert es, was die nächste Sitzung sonst neu herausfinden müsste:
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`.
4. Morgen bekommt eine Codex-Sitzung in Orca eine Aufgabe zu Rückerstattungen. Sie findet dieses
   Memory und eine offene Geschäftsregel, die ein anderer Agent festgehalten hat, und fragt dich,
   statt die fehlenden Details zu erfinden.
5. Nachdem jemand `SHOP_DB_DSN` umbenannt hat, bemerkt der nächste Agent, dass das Memory nicht mehr
   zum Code passt. Er ersetzt das Memory, führt ein Duplikat zusammen und sagt das in seinem Bericht.
6. Bringt eine spätere Änderung einen dokumentierten Fehler zurück, lehnt der Evidence Loop sie ab, auch wenn die Tests mitbearbeitet wurden.

Die Schritte 1–5 stammen aus echten Sitzungen der Validierung von 0.9.202 ([Bericht](evals/aiews-09202-13/REPORT.md)); Schritt 6 wird
von der Testsuite des Verifizierers selbst und einer Release-Prüfung abgedeckt.

## Neu in 0.9.500: Kontrollen, die man arbeiten sieht

0.9.400 ließ die Kontrollen handeln; 0.9.500 zeigt, dass sie laufen, und lässt sie richtig urteilen.

- **Echtes Vertrauen in Codex.** `verify` prüft den Inhalt, dem Codex vertraut hat: Nach einem Update, das eine Datei des Plugins ändert, meldet es, dass in jedem Codex-Home `/hooks` nötig ist, statt eines falschen PASS.
- **Lebenszeichen des Guards.** Der Befehl `aiews-guard-canary` beweist, dass der Guard auf einem Kanal läuft; live gesehen in Claude Code, Codex und Antigravity.
- **Fairere Berichtsprüfung.** Eine Hex-Zahl im Fließtext eines Berichts ergibt kein falsches FAIL mehr: ein Inhalts-Hash besteht, eine unbekannte ID, die der Text Commit nennt, ergibt REVIEW, und deklarierte Commits (`--commits`), Push, PR und Tests ergeben weiterhin FAIL, wenn sie falsch sind; nur entfernt vorhandene Branches werden über die exakte Ref gelesen.
- **Regressionssatz.** Die bereits aufgetretenen Fehler laufen als Tests gegen 0.9.400 und den Kandidaten.
- **Abschlussprüfungen.** `aiews_continuity.py check` schlägt fehl, wenn ein getaggtes Release noch als Kandidat gilt; `plan` listet alte OpenCode-Reste als optionale Bereinigung.
- **Lokales Ereignisprotokoll.** Was die Kontrollen taten (Sperren, Kanarienvögel, Urteile, Sitzungsstarts), landet in `~/.aiews/events/` als geschlossene Metadaten, ohne Inhalte, Befehle oder Werte.
- **Review-Brief.** Unabhängige Reviews starten aus einer Vorlage: nur lesen, exakter SHA, Berichtsprüfung zuerst.

Details und Messungen: [Release Notes](distribution/RELEASE-0.9.500.md).

## Neu in 0.9.400: Kontrollen, die selbst greifen

Von starken Leitfäden zu funktionierenden Sensoren; deine Arbeitsweise ändert sich nicht.

- **Sicherheitswächter.** Ein Befehl, der die Umgebung auflistet, eine Sandbox abschaltet, Git-Hooks umgeht oder Prozesse nach Namen beendet, wird vor der Ausführung abgelehnt, in Claude Code, Codex und Antigravity. Ein auf anderem Weg ausgegebenes Zugangsdatum wird am Ende der Runde gemeldet.
- **Kosten pro Aufgabe.** `tools/token_meter.py` misst Tokens pro Sitzung und pro Orca-Aufgabe aus den eigenen Transkripten der Agenten, mit einer Basislinie.
- **Live-Evidence-Loop.** Ein in eine Kontrolle verwandelter Fehler stoppt jetzt den Commit, der ihn zurückbringt (Pre-Commit-Gate), und warnt am Ende der Runde, nicht nur in der CI.
- **Geprüfte Berichte.** `aiews_report.py check` vergleicht, was ein Worker angibt (Dateien, Commits, Push, PR, Checks), mit Git und GitHub, bevor jemand den Bericht liest.
- **Leichtere Sitzungen.** Weniger Text beim Sitzungsstart; was nur Orca beheben kann, ist als Anfragen festgehalten ([orca-requests.md](deployment/orca/orca-requests.md)).

Details und Messungen: [Release Notes](distribution/RELEASE-0.9.400.md).

## Installation: sag es deinem Agenten

1. **Zugriff besorgen.** Das Repository ist privat: Bitte um Zugriff auf `icaceresc/aie-ws` und klone es:

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **Öffne deinen Agenten in diesem Ordner** (Claude Code, Codex oder Antigravity) und sag: *„Installiere AIEWS"*.
3. **Den Rest erledigt er.** Er fragt nur, was er muss (zum Beispiel, welcher Orca-Bot dein Strategic Companion wird), installiert, prüft und gibt dir eine kurze Liste dessen, was nur du tun kannst (etwa den Hooks in Codex zu vertrauen). Dem folgt der Agent: [INSTALL.md](INSTALL.md).

## Installation

Du brauchst Git, Python 3.9 oder neuer (3.13 für den Evidence Loop) und mindestens einen
unterstützten Agenten, bereits angemeldet. Das Repository ist privat, du brauchst also Zugriff.

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` ändert nichts und listet auf, was es für jeden Agenten installieren würde. `install` sichert,
wendet an und prüft jeden erkannten Agenten, und Codex in jedem Codex-Home (dem des Systems und dem von Orca), gibt
für jede Anwendung eine Rollback-ID aus und endet mit dem, was nur du tun kannst. Starte danach neue
Agentensitzungen. Gib in Codex `/hooks` ein und vertraue den `aiews-continuity`-Hooks in jedem Codex-Home, das
du nutzt, erneut nach jedem AIEWS-Update, das eine Datei dieses Plugins ändert (dieses tut es). Du kannst auch einfach deinen Agenten bitten: *„Install AIEWS following INSTALL.md"*. Ersetze in den Befehlen `none` durch den Namen deines Orca-Bots, damit er dein Head of Engineering wird.
Details: [INSTALL.md](INSTALL.md).

Um ein Repository zu übernehmen: `python -B deployment/setup/aiews_setup.py init --repo <path>`.

## Aktualisieren

Aus deinem bestehenden Klon (ein älterer heißt womöglich `ai-work-system`; GitHub leitet den alten Namen weiter):

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

Ab 0.9.203 kopiert `apply` deinen Agent Memory einmalig in das neue Zuhause und zieht die alten Plugins zurück.
Mit Codex: Vertraue den umbenannten Hooks mit `/hooks` und führe dann `apply --agents codex --yes` erneut aus,
um das Codex-Plugin von 0.9.203 zurückzuziehen. Mit Orca gibt es zwei Codex-Homes (das des Systems und das von Orca);
[INSTALL.md](INSTALL.md#what-install-does-manual-fallback) enthält die genaue Reihenfolge. Starte danach alte Sitzungen neu und führe
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge` aus.

## Wiederherstellen und zurückrollen

- **Agent Memory pausieren**: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` macht es rückgängig).
- **Eine Memory-Änderung rückgängig machen**: `aiews_memory.py history`, dann `restore <id>`, oder `import` eines der
  automatischen Snapshots in `~/.aiews/memory/backups/`.
- **Auf einen anderen Computer umziehen**: `aiews_memory.py export --out <file>`, dort dann `import <file>`.
- **Eine Installation rückgängig machen**: `python -B deployment/setup/aiews_setup.py rollback` (einmal pro apply).
- **Zurück zu 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` für jedes apply, in umgekehrter Reihenfolge, alle (der Rollback des apply im Orca-Home mit demselben `CODEX_HOME`), dann `verify`. Setup lehnt einen Rollback in falscher Reihenfolge ab und gibt `NEXT` mit der nächsten Sicherung und ihrem `CODEX_HOME` aus. Eine Neuinstallation aus einem v0.9.203-Checkout macht 0.9.300 **nicht** rückgängig: Dieser Installer verwaltet nur `aiws-local`, beide Plugin-Sätze blieben also aktiv. Der 0.9.203-Speicher in `~/.aiws` bleibt unberührt; um unter 0.9.300 geschriebene Memories zurückzuholen, führe `aiews_memory.py export --out <file>` und dann `import --merge <file>` aus (nie ein einfaches `import`, das den Speicher ersetzt). `~/.aiws` zu entfernen ist deine Entscheidung.

Mehr in [den Release Notes](distribution/RELEASE-0.9.500.md) und in [deployment/continuity](deployment/continuity/README.md).

## Wie wir arbeiten

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**
>
> *Strenge ohne Bürokratie · Exzellenz ohne Perfektionismus · Autonomie ohne Verantwortungslosigkeit*

## Einschränkungen

- **Der Wächter ist eine Heuristik, keine Sandbox.** Er stoppt die bekannten Befehle und ihre üblichen Varianten, kein entschlossenes Skript; Zugangsdaten aus der Umgebung der Agenten herauszuhalten ist Sache von Orca (Anfrage ORCA-1). Jeder Shell-Befehl kostet unter Windows etwa 200 ms.
- **Live-Prüfungen sind unvollständig.** Der Guard-Kanarienvogel wurde live in Claude Code, Antigravity und Codex (in einem isolierten Home) gesehen; die Abschlussprüfungen und das Ereignisprotokoll von 0.9.500 sind durch Tests belegt, noch nicht in einer Live-Sitzung jedes Agenten.
- **Agent Memory ist experimentell.** Ob ein Agent speichert, wie fein er Erkenntnisse aufteilt und
  ob er ein Memory nutzt, hängt vom Modell ab. Ein falsches Vergessen wird protokolliert und ist
  umkehrbar, verbirgt das Memory aber, bis jemand es wiederherstellt. Memories werden nie zwischen
  Computern synchronisiert: exportiere und importiere sie. Scopes pro Projekt sind eine Konvention
  für einen einzelnen Nutzer, keine Sicherheitsgrenze.
- **Smart Routing ist eine Heuristik.** Keine gemessene Optimalität und keine gemessenen Einsparungen.
- **Codex braucht das `/hooks`-Vertrauen** in jedem Codex-Home, das du nutzt, und erneut nach jedem AIEWS-Update,
  das eine Datei des Plugins `aiews-continuity` ändert (0.9.500 tut es; 0.9.300 hat die Hooks umbenannt).
- **Nur Windows 11 wurde erprobt.** Agentensitzungen unter macOS und Linux nicht.
- Die Orca-Details wurden mit Orca 1.4.265 überprüft und können sich mit ihm ändern. Keine Zusage korrekter Ergebnisse,
  voller Autonomie oder gemessener Einsparungen: Agenten können weiterhin irren; AIE-WS macht ihre Arbeit abgegrenzt,
  sichtbar und überprüfbar.

## Im Repository

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence und Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distributionen](distribution/README.md) · [Installations-Runbook](INSTALL.md) · [Release Notes](distribution/RELEASE-0.9.500.md)

## Danksagung und Lizenz

- AIE-WS: [MIT-Lizenz](LICENSE). Bis 0.9.203 hießen das Repository und das Plugin
  `ai-work-system`; 0.9.300 benennt sie um (siehe die [Release Notes](distribution/RELEASE-0.9.300.md)).
- Flaggen-Icons: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT-Lizenz](docs/flags/LICENSE).
- Project Persistence übernimmt Ideen aus [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); siehe [deployment/continuity](deployment/continuity/README.md#provenance).
- Agent Memory wurde von [Engram](https://github.com/Gentleman-Programming/engram) (MIT) inspiriert, persistentem Speicher für KI-Coding-Agenten mit SQLite + FTS5. Nur Inspiration: AIEWS hängt nicht von Engram ab und enthält keinen Code daraus.
