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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.300, das erste Produkt von AIE: Human, Orchestrator und Workers, darunter Project Persistence, Agent Memory und Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS ist das erste Produkt von AIE (AIE = Analytics, Intelligence and Engineering): das KI-Arbeitssystem,
das verlässliche, überprüfbare Ergebnisse liefert. Es ist eine anbieterunabhängige Arbeitsweise mit
KI-Agenten. Sie setzen das Ziel und behalten die Entscheidungen; ein orchestrierender Agent macht
daraus abgegrenzte Arbeit; ausführende Agenten (Claude Code, Codex, Antigravity, OpenCode) erledigen
sie und liefern Belege zurück. AIEWS wird in die Agenten installiert, die Sie bereits nutzen:
Anweisungen, Skills und wenige kleine Hooks. Es ist keine neue App und kein neuer Dienst.

## So funktioniert es

```text
Human ──Ziel, Grenzen, Entscheidungen──▶ Orchestrator ──abgegrenzte Job Packets──▶ Workers
  ▲                                                                                 │
  └──────────────── Ergebnisse mit Belegen: Tests, Diffs, Berichte ◀────────────────┘
```

In Orca hat die Orchestrator-Seite zwei Rollen: Ein **Strategic Companion** (ein Orca-Bot) reift Ihre
Ideen aus und schreibt das Job Packet, und ein **Project Orchestrator** pro Mission führt es aus
(siehe [Zuhause in Orca](#zuhause-in-orca)).

Drei Fähigkeiten laufen in jeder Sitzung und bei jedem Agenten mit (der **Software Garden**):

| | Was es für Sie tut |
|---|---|
| **Project Persistence** | Jedes Repository hält Kontext und aktiven Plan in `project/`. Eine neue Sitzung, egal welches Agenten, weiß sofort, was entschieden wurde und was als Nächstes kommt. |
| **Agent Memory** *(experimentell)* | Ein lokaler SQLite-Speicher pro Rechner. Agenten erinnern sich beim Sitzungsstart an die Erkenntnisse des Projekts, speichern neue nach echter Arbeit und halten den Speicher sauber: Duplikate zusammenführen, Veraltetes korrigieren oder vergessen. Alles wird protokolliert und ist umkehrbar; endgültig löschen können nur Sie. |
| **Evidence Loop** | Ein Prüfer, der die vertrauenswürdigen Tests in einem eigenen Prozess ausführt und eine Änderung ablehnt, die einen erfassten Fehler zurückbringt, selbst wenn der Agent die Tests bearbeitet hat. |

Darunter liegen die zwei Grundlagen: **Orchestration** (planen, passenden Agenten, Modell und
Aufwand wählen, prüfen) und **Worker Core** (untersuchen, umsetzen, prüfen, berichten), dazu zehn
Fach-Skills für Entwicklung, Infrastruktur, Sicherheit, Daten und Präsentationen.

## Unterstützte Agenten

In echten Sitzungen mit 0.9.202 beobachtet (0.9.300 behält die Fähigkeiten und benennt die Plugins um):

| Agent | Worker Core und Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Ja | Automatisch | Automatisch |
| Codex (auch von Orca verwaltete Konten) | Ja | Automatisch, nachdem Sie die Hooks einmal mit `/hooks` als vertrauenswürdig bestätigt haben | Automatisch nach `/hooks` |
| Antigravity | Ja | Automatisch | Automatisch (Speichern läuft wegen der Sandbox über eine kleine Warteschlange) |
| OpenCode | Ja | Automatisch (Hinweise zum Zugende kommen im nächsten Zug) | Nur über die Kommandozeile |

## Zuhause in Orca

[Orca](https://github.com/stablyai/orca) ist das offizielle Zuhause und der Hauptkanal von AIEWS. Orca
startet die Agenten-CLIs, und jede lädt die AIEWS-Plugins und den Worker Core, die das Installationsprogramm
eingerichtet hat. So erhält jeder Orca-Bot, -Orchestrator und -Worker AIEWS ohne Orca-spezifischen Code.
Der Core bleibt portabel: Er funktioniert genauso ohne Orca.

```text
Human (CEO: entscheidet und trägt die Verantwortung)
  └─ Strategic Companion (ein Orca-Bot, den Sie konfigurieren; wird mit einem kurzen SOUL-Block übernommen)
       └─ Project Orchestrator (ein Orca-Worker pro Mission)
            └─ Workers (Claude Code, Codex, Antigravity, OpenCode)
```

Der Companion schreibt das Job Packet, legt jede Entscheidung als Item mit Needs-you-Schaltflächen ab,
delegiert nach Ihrem GO genau einen Orchestrator pro Mission, beantwortet dessen Gate-Fragen und prüft
seine Berichte anhand von Belegen. Er führt die Arbeit nie selbst aus. Eine **Smart-Routing**-Tabelle
(eine gepflegte Heuristik) schlägt Agent, Modell, Aufwand und Sitzung je Aufgabentyp vor. Anleitung:
[deployment/orca](deployment/orca/README.md) · [Companion-Profil](deployment/orca/companion/README.md) ·
[Smart Routing](deployment/orca/smart-routing.md).

## Schnellstart

Sie brauchen Git, Python 3.9 oder neuer (3.13 für den Evidence Loop) und mindestens einen der
obigen Agenten mit aktiver Anmeldung. Das Repository ist privat; Sie brauchen Zugriff.

```text
git clone --branch v0.9.300 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B deployment/setup/aiews_setup.py apply --yes
python -B deployment/setup/aiews_setup.py verify
```

`plan` ändert nichts und zeigt, was pro Agent installiert würde. `apply` legt zuerst ein Backup an
und gibt eine Rollback-ID aus. Starten Sie danach neue Agentensitzungen. In Codex einmal `/hooks`
eingeben und den `aiews-continuity`-Hooks vertrauen, in jedem genutzten Codex-Home. Beim Update von 0.9.203 mit Codex: nach dem Vertrauen noch einmal `apply --agents codex --yes` ausführen, um das 0.9.203-Plugin zu entfernen (mit Orca gibt es zwei Codex-Homes; die Reihenfolge steht in INSTALL.md). Oder bitten Sie Ihren Agenten:
*„Installiere AIEWS nach INSTALL.md“*. Details: [INSTALL.md](INSTALL.md).

Ein Repository übernehmen: `python -B deployment/setup/aiews_setup.py init --repo <Pfad>`.

## Ein Arbeitstag

1. Sie sagen Claude Code: *„Bring die Testsuite zum Laufen. Nicht committen.“*
2. Es liest den aktiven Plan aus `project/` und die Erinnerungen des Projekts, korrigiert den Code, führt die Tests aus und berichtet.
3. Vor dem Ende speichert es, was die nächste Sitzung sonst neu herausfinden müsste:
   `[aa7f238a] Shop-Konventionen: DSN aus SHOP_DB_DSN, Geld in Decimal-Cent, UTC-Zeitstempel`.
4. Am nächsten Tag bekommt eine Codex-Sitzung in Orca eine Erstattungsaufgabe. Sie findet diese Erinnerung
   und eine offene Geschäftsregel, die ein anderer Agent festgehalten hat, und fragt nach, statt fehlende Details zu erfinden.
5. Nachdem jemand `SHOP_DB_DSN` umbenannt hat, bemerkt der nächste Agent, dass die Erinnerung nicht mehr zum
   Code passt. Er ersetzt sie, führt ein Duplikat zusammen und nennt das in seinem Bericht.
6. Bringt eine spätere Änderung einen erfassten Fehler zurück, lehnt der Evidence Loop sie ab, auch wenn die Tests mitgeändert wurden.

Die Schritte 1–5 stammen aus echten Sitzungen der 0.9.202-Validierung ([Bericht](evals/aiews-09202-13/REPORT.md)); Schritt 6
prüfen die Testsuite des Prüfers und eine Release-Prüfung.

## Wie wir arbeiten

> **Make it exist. Make it work. Make it better.**
>
> **Strenge**, ohne Bürokratie · **Exzellenz**, ohne Perfektionismus · **Autonomie**, ohne Verantwortungslosigkeit

## Grenzen

- Agent Memory ist **experimentell**. Ob ein Agent speichert, wie fein er Erkenntnisse aufteilt und ob er
  eine Erinnerung nutzt, hängt vom Modell ab. Agenten dürfen Erinnerungen nach eigenem Urteil vergessen;
  das ist protokolliert und umkehrbar, doch ein falsches Vergessen verbirgt eine Erinnerung, bis jemand sie wiederherstellt.
- Codex führt die Hooks erst aus, nachdem Sie ihnen mit `/hooks` vertraut haben, in jedem genutzten
  Codex-Home und erneut nach jeder Änderung der Hook-Datei (0.9.300 hat sie umbenannt: erneut vertrauen).
- Smart Routing ist eine Heuristik: keine gemessene Optimalität und keine gemessenen Einsparungen.
  Die Orca-Angaben wurden mit Orca 1.4.265 geprüft und können sich mit ihm ändern.
- Erinnerungen werden nie zwischen Rechnern synchronisiert: exportieren und importieren. Bereiche pro
  Projekt sind eine Konvention für einen Benutzer, keine Sicherheitsgrenze.
- Kein Versprechen korrekter Ergebnisse, voller Autonomie oder gemessener Einsparungen. Agenten können
  sich irren; AIEWS macht ihre Arbeit abgegrenzt, sichtbar und überprüfbar. Ein echter Lauf pro
  Validierungsszenario, keine Statistik. Getestet unter Windows 11.

## Wiederherstellen und zurückrollen

- **Agent Memory pausieren**: `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py disable` (`enable` macht es rückgängig).
- **Eine Speicheränderung rückgängig machen**: `aiews_memory.py history`, dann `restore <id>`, oder `import` einer der
  automatischen Sicherungen in `~/.aiews/memory/backups/`.
- **Auf einen anderen Rechner umziehen**: `aiews_memory.py export --out <Datei>`, dort `import <Datei>`.
- **Eine Installation rückgängig machen**: `python -B deployment/setup/aiews_setup.py rollback` (einmal pro apply).
- **Zurück zu 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` für jedes apply, in umgekehrter Reihenfolge, alle (das Rollback des apply für Orcas Home mit demselben `CODEX_HOME`), danach `verify`. Setup lehnt ein Rollback in falscher Reihenfolge ab und gibt `NEXT` mit dem nächsten Backup und dessen `CODEX_HOME` aus. Eine Neuinstallation aus einem v0.9.203-Checkout macht 0.9.300 **nicht** rückgängig: Dieses Installationsprogramm verwaltet nur `aiws-local`, beide Plugin-Sätze blieben also aktiv. Der 0.9.203-Speicher in `~/.aiws` bleibt unangetastet; um mit 0.9.300 geschriebene Erinnerungen zurückzunehmen, führen Sie `aiews_memory.py export --out <Datei>` und danach `import --merge <Datei>` aus (nie ein einfaches `import`, das den Speicher ersetzt). Das Löschen von `~/.aiws` ist Ihre Entscheidung.

Mehr in den [Release Notes](distribution/RELEASE-0.9.300.md) und unter [deployment/continuity](deployment/continuity/README.md).

## Im Repository

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence und Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distributionen](distribution/README.md)

## Mitwirkende und Lizenz

- AIEWS: [MIT-Lizenz](LICENSE). Bis 0.9.203 hießen Repository und Plugin `ai-work-system`; 0.9.300
  benennt sie um (siehe [Release Notes](distribution/RELEASE-0.9.300.md)).
- Flaggen-Icons: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT-Lizenz](docs/flags/LICENSE).
- Project Persistence übernimmt Ideen aus [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); siehe [deployment/continuity](deployment/continuity/README.md#provenance).
