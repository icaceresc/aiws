# A.I.W.S.

**Vom Menschen geführt. Von KI unterstützt.**

Eine portable Methode für die Arbeit mit KI: Menschen geben die Richtung vor und behalten die Entscheidungsgewalt; Agenten helfen, Ideen in klar begrenzte, überprüfbare Arbeit umzusetzen.

**Mehr Signal. Weniger Rauschen.**

**Erst entstehen lassen. Dann zum Laufen bringen. Dann verbessern.**

Sorgfalt ohne Bürokratie · Autonomie ohne Verantwortungslosigkeit · Exzellenz ohne Perfektion

[Loslegen](#loslegen) · [Stabile Version v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Dokumentation](#dokumentation)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## So funktioniert es

Der **Mensch** legt Ziel und Grenzen fest, trifft wichtige Entscheidungen und nimmt das Ergebnis ab.

**AIWS Orchestration** hilft, die Arbeit zu gestalten und zu koordinieren, prüft die Nachweise und kann selbst arbeiten oder Aufgaben delegieren. **AIWS Worker** leitet einen Agenten bei einer begrenzten Aufgabe und deren Ergebnisbericht an; ein Mensch kann auch direkt mit einem Worker arbeiten. **Skills** stellen Methoden für verschiedene Aufgaben bereit. Orca ist optional.

![Architektur: Der Mensch steuert die Arbeit; Orchestration, Worker, Skills und optionale Erweiterungen unterstützen sie.](assets/aiws-architecture.svg)

1 Mensch · 2 AIWS Orchestration · 3 Skills · 4 AIWS Worker · 5 optionale Erweiterungen · 6 Environment Adapter

## Missionsablauf

Ein Agent kann koordinieren und selbst arbeiten oder begrenzte Aufgaben delegieren. Menschen können auch direkt mit einem Worker arbeiten.

![Missionsablauf: Der Mensch setzt das Ziel; Orchestration delegiert oder arbeitet selbst, prüft Nachweise und liefert Ergebnisse. Menschen können auch direkt mit einem Worker arbeiten.](assets/mission-flow.svg)

1 Mensch · 2 Orchestration · 3 Worker · 4 direkte Arbeit · 5 Orchestration prüft

## Fachgebiete

Die 0.9-Kandidatenversion zielt auf zwei sich ergänzende Dreiergruppen:

| Daten | IT |
| --- | --- |
| Data Engineering: zuverlässige Datenpipelines | [Entwicklung](skills/aiws-development/SKILL.md) (`aiws-development`): Software erstellen und prüfen |
| Data Analysis: Daten verstehen und vermitteln | [Infrastruktur](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): Systeme, Betrieb und Zuverlässigkeit |
| Data Science: Statistik, Experimente und Vorhersagemodelle | [Cybersicherheit](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): defensive Sicherheit und Prüfung |

Weitere Fachgebiete sind Datenwörterbücher, Präsentationsdesign und Skill Engineering. Orchestration ist ebenfalls ein Skill; die Worker-Anweisungen sind getrennt davon. Dies sind angestrebte Fähigkeiten der Kandidatenversion, die noch implementiert und überprüft werden. In diesem Checkout heißt Data Science `data-science`; die stabile Version hat eigene Namen und Inhalte.

## Loslegen

Die veröffentlichte stabile Version ist **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**. Benötigt werden Git, Python 3.9 oder neuer, Zugriff auf dieses private Repository und ein eingerichteter kompatibler Agent.

1. Stabile Version beziehen: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`
2. Das geklonte Repository mit dem Agenten öffnen und ihn bitten, A.I.W.S. nach der [Installationsanleitung für v0.8.3](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) zu installieren.
3. Den Plan prüfen und der Anleitung zur Installation und Überprüfung folgen. ChatGPT erfordert einen manuellen Upload; die tatsächliche Verfügbarkeit hängt vom Agenten und seinen Fähigkeiten ab.

Das Klonen allein installiert AIWS nicht. Diese Seite beschreibt die noch unveröffentlichte 0.9-Kandidatenversion; die Installation von v0.8.3 installiert diese Kandidatenversion nicht.

## Dokumentation

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment-Adapter-Beispiel](worker/environment_adapter.example.md) · [Distributionen](distribution/README.md) · [Plan und Grenzen der Kandidatenversion](project/plans/aiws-090-human-driven-evolution.md) · [MIT-Lizenz](LICENSE)
