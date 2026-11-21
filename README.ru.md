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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.202, The Software Garden: Human, Orchestrator и Workers, а под ними Project Persistence, Agent Memory и Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS — способ работы с ИИ-агентами, не привязанный к поставщику. Вы задаёте цель и оставляете решения за собой;
оркестрирующий агент превращает цель в чётко ограниченную работу; агенты-исполнители (Claude Code, Codex,
Antigravity, OpenCode) выполняют её и возвращают доказательства. AIEWS устанавливается в агенты, которыми вы уже
пользуетесь: инструкции, Skills и несколько небольших хуков. Это не новое приложение и не сервис.

## Как это работает

```text
Human ──цель, границы, решения──▶ Orchestrator ──ограниченные Job Packet──▶ Workers
  ▲                                                                         │
  └────────────── результаты с доказательствами: тесты, диффы, отчёты ◀─────┘
```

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

Что работало в реальных сессиях 0.9.202:

| Агент | Worker Core и Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Да | Автоматически | Автоматически |
| Codex (включая учётные записи под управлением Orca) | Да | Автоматически после однократного доверия хукам через `/hooks` | Автоматически после `/hooks` |
| Antigravity | Да | Автоматически | Автоматически (из-за песочницы сохранение идёт через небольшую очередь) |
| OpenCode | Да | Автоматически (проверки конца хода приходят на следующем ходу) | Только через командную строку |

[Orca](https://github.com/stablyai/orca) необязательна: она добавляет рабочие пространства и управляемых исполнителей. ChatGPT
может использовать те же Skills через плагин AIWS, который вы загружаете в ChatGPT сами.

## Быстрый старт

Нужны Git, Python 3.9 или новее (3.13 для Evidence Loop) и хотя бы один из агентов выше с выполненным входом.
Репозиторий приватный: нужен доступ.

```text
git clone --branch v0.9.202 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
```

`plan` ничего не меняет и показывает, что будет установлено для каждого агента. `apply` сначала делает резервную
копию и выводит идентификатор отката. Затем начните новые сессии агентов. В Codex один раз введите `/hooks` и
доверьтесь хукам `aiws-continuity`. Можно просто попросить агента: «Установи AIEWS по INSTALL.md». Подробности:
[INSTALL.md](INSTALL.md).

Подключить репозиторий: `python -B deployment/setup/aiws_setup.py init --repo <путь>`.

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
  каталоге Codex, и заново после каждого изменения файла хуков.
- Память никогда не синхронизируется между компьютерами: экспортируйте и импортируйте её. Области по проектам —
  соглашение для одного пользователя, а не граница безопасности.
- Никаких обещаний правильных результатов, полной автономии или измеренной экономии. Агенты всё ещё ошибаются;
  AIEWS делает их работу ограниченной, видимой и проверяемой. Один реальный прогон на сценарий проверки, без
  статистики. Проверено на Windows 11.

## Восстановление и откат

- **Приостановить Agent Memory**: `python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py disable` (`enable` отменяет).
- **Отменить изменение памяти**: `aiews_memory.py history`, затем `restore <id>`, или `import` одного из
  автоматических снимков в `~/.aiws/memory/backups/`.
- **Перенос на другой компьютер**: `aiews_memory.py export --out <файл>`, затем там `import <файл>`.
- **Отменить установку**: `python -B deployment/setup/aiws_setup.py rollback` (по одному разу на каждый apply).
- **Вернуться к 0.9.201**: `git checkout v0.9.201`, затем `python -B deployment/setup/aiws_setup.py apply --yes`. Память остаётся в `~/.aiws/memory/`.

Подробнее — в [примечаниях к выпуску](distribution/RELEASE-0.9.202.md) и в [deployment/continuity](deployment/continuity/README.md).

## Что внутри репозитория

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) ·
[Project Persistence и Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Дистрибутивы](distribution/README.md)

## Авторы и лицензия

- AIEWS: [лицензия MIT](LICENSE). Технический идентификатор остаётся `ai-work-system`, поэтому существующие
  плагины и установки продолжают работать.
- Значки флагов: [lipis/flag-icons](https://github.com/lipis/flag-icons), [лицензия MIT](docs/flags/LICENSE).
- Project Persistence использует идеи [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); см. [deployment/continuity](deployment/continuity/README.md#provenance).
