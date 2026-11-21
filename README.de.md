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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.203, The Software Garden: Human, Orchestrator und Workers, darunter Project Persistence, Agent Memory und Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS ist eine anbieterunabhängige Arbeitsweise mit KI-Agenten. Sie setzen das Ziel und behalten
die Entscheidungen; ein orchestrierender Agent macht daraus abgegrenzte Arbeit; ausführende Agenten
(Claude Code, Codex, Antigravity, OpenCode) erledigen sie und liefern Belege zurück. AIEWS wird in
die Agenten installiert, die Sie bereits nutzen: Anweisungen, Skills und wenige kleine Hooks. Es
ist keine neue App und kein neuer Dienst.

## So funktioniert es

```text
Human ──Ziel, Grenzen, Entscheidungen──▶ Orchestrator ──abgegrenzte Job Packets──▶ Workers
  ▲                                                                                 │
  └──────────────── Ergebnisse mit Belegen: Tests, Diffs, Berichte ◀────────────────┘
```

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

In echten Sitzungen mit 0.9.202 beobachtet:

| Agent | Worker Core und Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Ja | Automatisch | Automatisch |
| Codex (auch von Orca verwaltete Konten) | Ja | Automatisch, nachdem Sie die Hooks einmal mit `/hooks` als vertrauenswürdig bestätigt haben | Automatisch nach `/hooks` |
| Antigravity | Ja | Automatisch | Automatisch (Speichern läuft wegen der Sandbox über eine kleine Warteschlange) |
| OpenCode | Ja | Automatisch (Hinweise zum Zugende kommen im nächsten Zug) | Nur über die Kommandozeile |

[Orca](https://github.com/stablyai/orca) ist optional: Es ergänzt Workspaces und verwaltete Worker. ChatGPT kann dieselben
Skills über das AIWS-Plugin nutzen, das Sie selbst in ChatGPT hochladen.

## Schnellstart

Sie brauchen Git, Python 3.9 oder neuer (3.13 für den Evidence Loop) und mindestens einen der
obigen Agenten mit aktiver Anmeldung. Das Repository ist privat; Sie brauchen Zugriff.

```text
git clone --branch v0.9.203 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
```

`plan` ändert nichts und zeigt, was pro Agent installiert würde. `apply` legt zuerst ein Backup an
und gibt eine Rollback-ID aus. Starten Sie danach neue Agentensitzungen. In Codex einmal `/hooks`
eingeben und den `aiws-continuity`-Hooks vertrauen. Oder bitten Sie Ihren Agenten:
*„Installiere AIEWS nach INSTALL.md“*. Details: [INSTALL.md](INSTALL.md).

Ein Repository übernehmen: `python -B deployment/setup/aiws_setup.py init --repo <Pfad>`.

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
  Codex-Home und erneut nach jeder Änderung der Hook-Datei.
- Erinnerungen werden nie zwischen Rechnern synchronisiert: exportieren und importieren. Bereiche pro
  Projekt sind eine Konvention für einen Benutzer, keine Sicherheitsgrenze.
- Kein Versprechen korrekter Ergebnisse, voller Autonomie oder gemessener Einsparungen. Agenten können
  sich irren; AIEWS macht ihre Arbeit abgegrenzt, sichtbar und überprüfbar. Ein echter Lauf pro
  Validierungsszenario, keine Statistik. Getestet unter Windows 11.

## Wiederherstellen und zurückrollen

- **Agent Memory pausieren**: `python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py disable` (`enable` macht es rückgängig).
- **Eine Speicheränderung rückgängig machen**: `aiews_memory.py history`, dann `restore <id>`, oder `import` einer der
  automatischen Sicherungen in `~/.aiws/memory/backups/`.
- **Auf einen anderen Rechner umziehen**: `aiews_memory.py export --out <Datei>`, dort `import <Datei>`.
- **Eine Installation rückgängig machen**: `python -B deployment/setup/aiws_setup.py rollback` (einmal pro apply).
- **Zurück zu 0.9.202**: `git checkout v0.9.202`, dann `python -B deployment/setup/aiws_setup.py apply --yes`. Ihre Erinnerungen bleiben in `~/.aiws/memory/`.

Mehr in den [Release Notes](distribution/RELEASE-0.9.203.md) und unter [deployment/continuity](deployment/continuity/README.md).

## Im Repository

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) ·
[Project Persistence und Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distributionen](distribution/README.md)

## Mitwirkende und Lizenz

- AIEWS: [MIT-Lizenz](LICENSE). Die technische Kennung bleibt `ai-work-system`, bestehende Plugins und
  Installationen funktionieren weiter.
- Flaggen-Icons: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT-Lizenz](docs/flags/LICENSE).
- Project Persistence übernimmt Ideen aus [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); siehe [deployment/continuity](deployment/continuity/README.md#provenance).
