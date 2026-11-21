<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md"><b>Русский</b></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.300, первый продукт AIE: Human, Orchestrator и Workers, а под ними Project Persistence, Agent Memory и Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS — первый продукт AIE (AIE = Analytics, Intelligence and Engineering): рабочая система с ИИ, дающая надёжные и
проверяемые результаты. Это способ работы с ИИ-агентами, не привязанный к поставщику. Вы задаёте цель и оставляете
решения за собой; оркестрирующий агент превращает цель в чётко ограниченную работу; агенты-исполнители (Claude Code,
Codex, Antigravity, OpenCode) выполняют её и возвращают доказательства. AIEWS устанавливается в агенты, которыми вы
уже пользуетесь: инструкции, Skills и несколько небольших хуков. Это не новое приложение и не сервис.

## Как это работает

```text
Human ──цель, границы, решения──▶ Orchestrator ──ограниченные Job Packet──▶ Workers
  ▲                                                                         │
  └────────────── результаты с доказательствами: тесты, диффы, отчёты ◀─────┘
```

В Orca сторона Orchestrator делится на две роли: **Strategic Companion** (бот Orca) вызревает ваши идеи вместе с вами
и пишет Job Packet, а по одному **Project Orchestrator** на миссию её выполняет (см. [Дом в Orca](deployment/orca/README.md)).

Три возможности работают под каждой сессией и каждым агентом (**Software Garden**):

| | Что это даёт вам |
|---|---|
| **Project Persistence** | Каждый репозиторий хранит контекст и активный план в `project/`. Новая сессия любого агента сразу знает, что решено и что дальше. |
| **Agent Memory** *(экспериментально)* | Одно локальное хранилище SQLite на компьютер. Агенты вспоминают опыт проекта в начале сессии, сохраняют новый после реальной работы и поддерживают порядок: объединяют дубликаты, исправляют или забывают устаревшее. Всё записывается в журнал и обратимо; окончательно удалять можете только вы. |
| **Evidence Loop** | Проверяющий, который запускает доверенные тесты в отдельном процессе и отклоняет изменение, возвращающее зафиксированный дефект, даже если агент изменил тесты. |

В основе — два фундамента: **Orchestration** (планировать, выбирать подходящего агента, модель и усилие,
проверять) и **Worker Core** (изучить, реализовать, проверить, отчитаться), а также десять специализированных Skills
для разработки, инфраструктуры, безопасности, данных и презентаций.

## Поддерживаемые агенты

Что работало в реальных сессиях 0.9.202 (0.9.300 сохраняет возможности и переименовывает плагины):

| Агент | Worker Core и Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Да | Автоматически | Автоматически |
| Codex (включая учётные записи под управлением Orca) | Да | Автоматически после однократного доверия хукам через `/hooks` | Автоматически после `/hooks` |
| Antigravity | Да | Автоматически | Автоматически (из-за песочницы сохранение идёт через небольшую очередь) |
| OpenCode | Да | Автоматически (проверки конца хода приходят на следующем ходу) | Только через командную строку |

## Дом в Orca

[Orca](https://github.com/stablyai/orca) — официальный дом и основной канал AIEWS. Orca запускает CLI агентов, и каждый
из них загружает плагины AIEWS и Worker Core, установленные установщиком, поэтому каждый бот, оркестратор и исполнитель
Orca получает AIEWS без кода, специфичного для Orca. Core остаётся переносимым: без Orca он работает так же.

```text
Human (CEO: решает и отвечает)
  └─ Strategic Companion (бот Orca, который настраиваете вы; подключается коротким блоком SOUL)
       └─ Project Orchestrator (один исполнитель Orca на миссию)
            └─ Workers (Claude Code, Codex, Antigravity, OpenCode)
```

Companion пишет Job Packet, выносит каждое решение в элемент с кнопками Needs-you, после вашего GO делегирует ровно одного
Orchestrator на миссию, отвечает на его вопросы на воротах (gates) и сверяет отчёты с доказательствами. Саму работу он
никогда не выполняет. Таблица **Smart Routing** (поддерживаемая эвристика) предлагает агента, модель, усилие и сессию
для каждого вида задач. Руководство: [deployment/orca](deployment/orca/README.md) ·
[профиль Companion](deployment/orca/companion/README.md) · [Smart Routing](deployment/orca/smart-routing.md).

## Быстрый старт

Нужны Git, Python 3.9 или новее (3.13 для Evidence Loop) и хотя бы один из агентов выше с выполненным входом.
Репозиторий приватный: нужен доступ.

```text
git clone --branch v0.9.300 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B deployment/setup/aiews_setup.py apply --yes
python -B deployment/setup/aiews_setup.py verify
```

`plan` ничего не меняет и показывает, что будет установлено для каждого агента. `apply` сначала делает резервную
копию и выводит идентификатор отката. Затем начните новые сессии агентов. В Codex один раз введите `/hooks` и
доверьтесь хукам `aiews-continuity` в каждом используемом домашнем каталоге Codex. При обновлении с 0.9.203 с Codex: после этого выполните `apply --agents codex --yes` ещё раз, чтобы удалить плагин 0.9.203 (с Orca два домашних каталога Codex; порядок — в INSTALL.md). Можно просто попросить агента: «Установи AIEWS по INSTALL.md». Подробности:
[INSTALL.md](INSTALL.md).

Подключить репозиторий: `python -B deployment/setup/aiews_setup.py init --repo <путь>`.

## Как выглядит рабочий день

1. Вы говорите Claude Code: «Сделай так, чтобы тесты проходили. Не коммить».
2. Он читает активный план из `project/` и память проекта, исправляет код, запускает тесты и отчитывается.
3. Перед завершением он сохраняет то, что следующей сессии иначе пришлось бы выяснять заново:
   `[aa7f238a] Правила магазина: DSN из SHOP_DB_DSN, деньги в центах Decimal, метки времени в UTC`.
4. На следующий день сессия Codex в Orca получает задачу по возвратам. Она находит эту запись и нерешённое
   бизнес-правило, записанное другим агентом, и задаёт вам вопрос вместо того, чтобы выдумывать недостающие детали.
5. После того как кто-то переименовал `SHOP_DB_DSN`, следующий агент замечает, что запись больше не совпадает с
   кодом. Он заменяет её, объединяет дубликат и сообщает об этом в отчёте.
6. Если более позднее изменение возвращает зафиксированный дефект, Evidence Loop отклоняет его, даже если тесты тоже изменены.

Шаги 1–5 взяты из реальных сессий проверки 0.9.202 ([отчёт](evals/aiews-09202-13/REPORT.md)); шаг 6 проверяется
собственным набором тестов проверяющего и проверкой релиза.

## Как мы работаем

> **Make it exist. Make it work. Make it better.**
>
> **Строгость** — без бюрократии · **Совершенство** — без перфекционизма · **Автономия** — без безответственности

## Ограничения

- Agent Memory — **экспериментальная** функция. Сохранит ли агент опыт, насколько мелко его разделит и
  воспользуется ли записью, зависит от модели. Агенты могут забывать записи по собственному решению; это
  журналируется и обратимо, но ошибочное забывание скрывает запись, пока её кто-нибудь не восстановит.
- Codex запускает хуки только после того, как вы доверились им через `/hooks` в каждом используемом домашнем
  каталоге Codex, и заново после каждого изменения файла хуков (0.9.300 переименовал их: доверьтесь им снова).
- Smart Routing — эвристика: оптимальность и экономия не измерены. Сведения об Orca проверены на Orca 1.4.265 и могут
  меняться вместе с ней.
- Память никогда не синхронизируется между компьютерами: экспортируйте и импортируйте её. Области по проектам —
  соглашение для одного пользователя, а не граница безопасности.
- Никаких обещаний правильных результатов, полной автономии или измеренной экономии. Агенты всё ещё ошибаются;
  AIEWS делает их работу ограниченной, видимой и проверяемой. Один реальный прогон на сценарий проверки, без
  статистики. Проверено на Windows 11.

## Восстановление и откат

- **Приостановить Agent Memory**: `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py disable` (`enable` отменяет).
- **Отменить изменение памяти**: `aiews_memory.py history`, затем `restore <id>`, или `import` одного из
  автоматических снимков в `~/.aiews/memory/backups/`.
- **Перенос на другой компьютер**: `aiews_memory.py export --out <файл>`, затем там `import <файл>`.
- **Отменить установку**: `python -B deployment/setup/aiews_setup.py rollback` (по одному разу на каждый apply).
- **Вернуться к 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` для каждого apply, в обратном порядке, для всех (откат apply домашнего каталога Orca — с тем же `CODEX_HOME`), затем `verify`. Setup отклоняет откат вне порядка и выводит `NEXT` со следующей резервной копией и её `CODEX_HOME`. Переустановка из checkout v0.9.203 **не** отменяет 0.9.300: тот установщик управляет только `aiws-local`, поэтому оба набора плагинов остались бы активными. Хранилище 0.9.203 в `~/.aiws` остаётся нетронутым; чтобы перенести обратно записи, сделанные в 0.9.300, выполните `aiews_memory.py export --out <файл>`, затем `import --merge <файл>` (не простой `import`: он заменяет хранилище). Удалять `~/.aiws` или нет — решать вам.

Подробнее — в [примечаниях к выпуску](distribution/RELEASE-0.9.300.md) и в [deployment/continuity](deployment/continuity/README.md).

## Что внутри репозитория

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence и Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Дистрибутивы](distribution/README.md)

## Авторы и лицензия

- AIEWS: [лицензия MIT](LICENSE). До 0.9.203 репозиторий и плагин назывались `ai-work-system`; 0.9.300 их
  переименовывает (см. [примечания к выпуску](distribution/RELEASE-0.9.300.md)).
- Значки флагов: [lipis/flag-icons](https://github.com/lipis/flag-icons), [лицензия MIT](docs/flags/LICENSE).
- Project Persistence использует идеи [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); см. [deployment/continuity](deployment/continuity/README.md#provenance).
