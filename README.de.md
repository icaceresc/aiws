# A.I.W.S.

**Vom Menschen geführt. Von KI unterstützt.**

Eine portable Methode für die Arbeit mit KI: Menschen geben die Richtung vor und behalten die Entscheidungsgewalt; Agenten helfen, Ideen in klar begrenzte, überprüfbare Arbeit umzusetzen.

**Mehr Signal. Weniger Rauschen.**

**Erst entstehen lassen. Dann zum Laufen bringen. Dann verbessern.**

Sorgfalt ohne Bürokratie · Autonomie ohne Verantwortungslosigkeit · Exzellenz ohne Perfektion

[Loslegen](#loslegen) · [Stabile Version v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0) · [Dokumentation](#dokumentation)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## So funktioniert es

Der **Mensch** legt Ziel und Grenzen fest, trifft wichtige Entscheidungen und nimmt das Ergebnis ab.

**AIWS Orchestration** hilft, die Arbeit zu gestalten und zu koordinieren, prüft die Nachweise und kann selbst arbeiten oder Aufgaben delegieren. **AIWS Worker** leitet einen Agenten bei einer begrenzten Aufgabe und deren Ergebnisbericht an; ein Mensch kann auch direkt mit einem Worker arbeiten. **Skills** stellen Methoden für verschiedene Aufgaben bereit. Optionale **DLC** sind externe Skills, die ein Mensch oder Orchestration für eine Mission auswählen kann; sie bleiben außerhalb des kanonischen Pakets und verleihen keine Befugnisse. Orca ist optional.

![Architektur: Der Mensch steuert Orchestration oder einen Worker; kanonische Skills und optionale DLC liefern beiden Methoden, der optionale Environment Adapter liefert dem Worker Kontext.](assets/aiws-architecture.svg)

## Missionsablauf

Ein Agent kann koordinieren und selbst arbeiten oder begrenzte Aufgaben delegieren. Menschen können auch direkt mit einem Worker arbeiten.

![Missionsablauf: Zwei Wege beginnen beim Menschen. Direkt: Ein Worker führt die Aufgabe aus und liefert Ergebnis und Nachweise. Koordiniert: Orchestration plant, arbeitet selbst oder kann an einen Worker delegieren und prüft die Nachweise. Beide enden an einem Human Gate.](assets/mission-flow.svg)

## Fachgebiete

A.I.W.S. 0.9 umfasst zwei sich ergänzende Dreiergruppen:

| Daten | IT |
| --- | --- |
| Data Engineering: zuverlässige Datenpipelines | [Entwicklung](skills/aiws-development/SKILL.md) (`aiws-development`): Software erstellen und prüfen |
| Data Analysis: Daten verstehen und vermitteln | [Infrastruktur](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): Systeme, Betrieb und Zuverlässigkeit |
| Data Science: Statistik, Experimente und Vorhersagemodelle | [Cybersicherheit](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): defensive Sicherheit und Prüfung |

Weitere Fachgebiete sind Datenwörterbücher, Präsentationsdesign und Skill Engineering. Orchestration ist ebenfalls ein Skill; die Worker-Anweisungen sind getrennt davon. Vergleichende Verhaltens- und Ergebnisevaluationen stehen noch aus; technische Prüfungen belegen keine Überlegenheit im Verhalten.

## Loslegen

Die angenommene Version ist **[v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0)**. Benötigt werden Git, Python 3.9 oder neuer, Zugriff auf dieses private Repository und ein eingerichteter kompatibler Agent.

1. Stabile Version beziehen: `git clone --branch v0.9.0 https://github.com/icaceresc/ai-work-system.git`
2. Das geklonte Repository mit dem Agenten öffnen und ihn bitten, A.I.W.S. nach der [Installationsanleitung für v0.9.0](https://github.com/icaceresc/ai-work-system/blob/v0.9.0/INSTALL.md) zu installieren.
3. Den Plan prüfen und der Anleitung zur Installation und Überprüfung folgen. ChatGPT erfordert einen manuellen Upload; die tatsächliche Verfügbarkeit hängt vom Agenten und seinen Fähigkeiten ab.

Das Klonen allein installiert AIWS nicht. Vor einem Update die Migrationshinweise prüfen.

## Dokumentation

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment-Adapter-Beispiel](worker/environment_adapter.example.md) · [Distributionen](distribution/README.md) · [Missionsverlauf und Grenzen](project/plans/aiws-090-human-driven-evolution.md) · [MIT-Lizenz](LICENSE)
