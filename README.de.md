# A.I.W.S.

**Vom Menschen geführt. Von KI unterstützt.**

A.I.W.S. ist eine portable Methodik für die Arbeit mit KI: Menschen geben die Richtung vor und behalten die Entscheidungsgewalt; Agenten machen daraus klar begrenzte, überprüfbare Arbeit.

[Schnellstart](#schnellstart) · [Aktuelle stabile Version](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Dokumentation](#dokumentation)

[<img src="assets/flags/gb.svg" alt="" width="18" height="9"> EN](README.md) · [<img src="assets/flags/py.svg" alt="" width="18" height="9"> ES](README.es.md) · <img src="assets/flags/de.svg" alt="" width="18" height="9"> DE · [<img src="assets/flags/jp.svg" alt="" width="18" height="9"> JP](README.ja.md)

## So funktioniert es

Der Human bestimmt den Zweck und trifft wesentliche Entscheidungen. AIWS Orchestration koordiniert die Mission und kann begrenzte Aufgaben an Workers delegieren. Canonical Skills liefern gemeinsames Fachwissen, DLC sind optional, und Worker Core mit Environment Adapter gibt der Ausführung Orientierung. Die Komponenten ergänzen sich; sie sind keine Pflichtphasen.

![A.I.W.S.-Architektur](assets/aiws-architecture.svg)

## Missionsablauf

Ein Agent kann die Orchestrator-Rollen kombinieren und selbst arbeiten oder delegieren. Der Human erhält Ergebnis und Nachweise für wesentliche Entscheidungen. Orca ist optional.

![A.I.W.S.-Missionsablauf](assets/mission-flow.svg)

Die Diagramme sind auf Englisch; die editierbaren Mermaid-Quellen stehen im [englischen README](README.md).

## Schnellstart

Die stabile Version ist **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**.

1. Stabile Version beziehen: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`.
2. Das Repository mit einem kompatiblen Agenten öffnen.
3. [INSTALL.md für v0.8.3](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) folgen und die Installation wie beschrieben überprüfen.

Voraussetzungen: Git, Python 3.9 oder neuer, Zugriff auf dieses private Repository und ein eingerichteter kompatibler Agent.

## Dokumentation

[Methodik und Architektur](skills/ai-work-system-orchestrator/SKILL.md) · [Canonical Skills](skills/) · [Worker Core](worker/worker_core.md) · [Environment Adapter](worker/environment_adapter.example.md) · [Distributionen](distribution/README.md) · [Nachweise und Grenzen](project/plans/aiws-084-core-evolution.md)

**Mehr Signal, weniger Rauschen.** Erst entstehen lassen. Dann zum Laufen bringen. Dann verbessern.
