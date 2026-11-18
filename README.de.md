# A.I.W.S. 0.9.201 — Project Persistence

**Human Driven. AI Powered.**

Menschen bestimmen die Richtung und behalten die Entscheidungsgewalt. Agenten setzen Ideen als klar begrenzte Arbeit mit überprüfbaren Nachweisen um. AIWS bietet eine gemeinsame Methode für Umfang, Befugnisse, Prüfung und Übergaben. Entscheidungen müssen dadurch nicht in jeder Sitzung neu rekonstruiert werden. Korrekte Ergebnisse sind damit nicht garantiert.

[English](README.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [日本語](README.ja.md)

## Zwei kanonische Grundlagen, vier wesentliche Fähigkeiten

1. **AIWS Orchestration** klärt den Auftrag, koordiniert die Arbeit und prüft das Ergebnis am Ziel.
2. **AIWS Worker Core** führt durch begrenzte Ausführung: untersuchen, umsetzen, prüfen und Nachweise innerhalb der Befugnisse liefern.
3. **Intelligent Routing** wählt direkte Arbeit oder Workers sowie Agent, Modell und Denkaufwand nach Aufgabe, verfügbaren Optionen und Ressourcen. Angeforderte und beobachtete Einstellungen werden getrennt dokumentiert.
4. **Project & Scratch / Persistence** bewahrt Ziele, Entscheidungen und Fortschritt in `project/` über Sitzungen hinweg. Wegwerfversuche gehören in das von Git ignorierte `scratch/`. Git erhält überprüfbare Änderungen.

Orchestration und Worker Core bilden die zwei Grundlagen. Routing und Persistence machen sie über Aufgaben und Sitzungen hinweg nutzbar. Fachliche Skills liefern bei Bedarf Methoden, ohne eine weitere Koordinationsebene einzuführen.

```mermaid
flowchart LR
    H[Human] --> O[AIWS Orchestration]
    O --> W[Workers]
    W --> V[Verified results]
    V --> H
    R[Intelligent Routing] -.-> O
    P[Project Persistence] -.-> O
    P -.-> W
    S[Specialist Skills] -.-> W
```


Der Mensch genehmigt den Umfang und nimmt Ergebnisse ab. Ein Orchestrator arbeitet selbst oder delegiert ein **Job Packet**: einen begrenzten Arbeitsvertrag mit Ziel, Kontext, erlaubten Änderungen, Befugnissen, Abnahmekriterien und Bericht.

## Agenten und Orca

Codex, Claude Code, Antigravity und OpenCode können mit ihren nativen Anweisungen und Skills koordinieren oder ausführen. Orca ist eine optionale Laufzeit für Arbeitsbereiche, verwaltete Workers und Nachweise, kein fünfter Agent und keine Voraussetzung. ChatGPT kann über das bestehende AIWS Plugin Aufträge vorbereiten; die tatsächliche Aktualisierung wird in ChatGPT geprüft.

## Installation und Einstieg

Benötigt werden Git, Python 3.9+ und ein eingerichteter kompatibler Agent. Dieses Repository erfordert derzeit privaten Zugriff. Ausgangspunkt ist [v0.9.201](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.201):

```text
git clone --branch v0.9.201 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
```


Den Agenten bitten, AIWS nach [INSTALL.md](INSTALL.md) zu installieren oder zu aktualisieren. Den ermittelten Plan prüfen, anwenden und mit neuen Sitzungen verifizieren. Klonen allein installiert AIWS nicht. Für die Arbeit Ziel und Grenzen beschreiben; ein Job Packet verwenden, wenn Delegation hilft. Native Anmeldung und Einstellungen bleiben erhalten; das Installationswerkzeug bietet Sicherungen und Rollback.

## Bekannte Grenzen

Der historische Gesamttest bleibt **FAIL**. Die nachfolgenden genehmigten Korrekturen werden ohne Wiederholung dieses Tests übernommen. Routing ist eine kontextabhängige Heuristik, kein mathematisch bewiesener Optimierer. Verbesserte Zuverlässigkeit sowie Kontingent- oder Kosteneinsparungen wurden nicht gemessen. Der Spurendetektor liefert falsche positive und negative Befunde und benötigt semantische Prüfung; fehlende Treffer beweisen keine Sicherheit.

[Historisches FAIL](evals/four-pillars/jp092-fire-evidence/REPORT.md) · [Detektorbefunde](evals/four-pillars/jp092-corrective/review-2.md) · [Release und Rollback](distribution/RELEASE-0.9.201.md)

## Quellen

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) · [Distributionen](distribution/README.md) · [MIT-Lizenz](LICENSE)

**Make it exist. Make it work. Make it better.**
