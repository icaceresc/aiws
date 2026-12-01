<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md"><b>Русский</b></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501, AI Work System: Human Driven, AI Powered, Evidence Verified. Пульт управления с семью горящими контрольными лампами." width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Версия 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="Агенты: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Дом: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Проверено на Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="Лицензия MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## Какую проблему решает

ИИ-агенты быстро пишут код, но говорят «готово» без доказательств, выходят за рамки задачи и забывают всё между сессиями.

AI Work System (AIWS) делает вас CEO команды ИИ-инженеров: у каждой миссии есть письменный контракт, и каждый результат возвращается с доказательствами.

Его проверки работают как сигнализация с контрольной лампой: они не просто существуют, они показывают вам, что включены.

AIWS — не новое приложение. Он устанавливается в агентов, которыми вы уже пользуетесь: Claude Code, Codex и Antigravity.
Он добавляет инструкции, Skills и несколько небольших хуков. В командах пишется `aiews`. Это первый продукт AIE (AIE =
Analytics, Intelligence and Engineering).

Ранее AIEWS (0.9.300–0.9.500): папка данных `~/.aiews`, идентификаторы плагинов `aiews` и `aiews-continuity` и названия Skills сохраняют это написание, поэтому существующие установки обновляются на месте.

## Ваша команда ИИ-инженеров

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="Четыре уровня: Human (CEO), Head of Engineering (профиль Strategic Companion, ваш псевдоним в Orca), один Project Orchestrator на миссию и Workers на Claude Code, Codex или Antigravity. Job Packet и GO идут вниз; доказательства и отчёты идут вверх." width="600">
  </picture>
</p>

- 👤 **Human** — CEO. Ставит цель, даёт GO, принимает результат.
- 🧭 **Head of Engineering** — Ваш главный бот в Orca, официальном доме AIWS. Развивает идею вместе с вами, пишет **Job Packet**, после вашего GO запускает одного Orchestrator и сверяет его отчёты с доказательствами.<br>
  ⛔ *Никогда:* Выполнять работу.
- 🗺️ **Project Orchestrator** — Один на миссию. Пишет план, выбирает каждого Worker через **Smart Routing**, проверяет доказательства.<br>
  ⛔ *Никогда:* Расширять рамки.
- 🛠️ **Workers** — Выполняют одну ограниченную задачу, проверяют её локально, отчитываются с доказательствами.<br>
  ⛔ *Никогда:* Принимать собственную работу.

- **Head of Engineering** — это роль, а не программа. Вы выбираете для неё одного бота Orca (`install --orca-bot <name>`).
  Бот сохраняет имя, которое вы ему дали, например Punky. AIWS устанавливает роль как его профиль *Strategic Companion*.
- **Job Packet**: контракт миссии: цель, рамки, что можно и что нельзя менять, проверки, условия остановки и решения,
  которые остаются за вами ([шаблон](deployment/orca/companion/job-packet-template.md)).
- **Smart Routing**: поддерживаемая таблица, которая предлагает агента, модель и уровень усилий для каждого вида задач и
  всегда отдаёт независимое ревью другому семейству агентов ([таблица](deployment/orca/smart-routing.md)). Эвристика, а не измеренный оптимум.
- **Три агента**: Claude Code, Codex и Antigravity. OpenCode удалён в 0.9.400; `plan` перечисляет его остатки как необязательную очистку и ничего не меняет.

## Сигнализация с контрольной лампой: датчики, которые доказывают, что работают

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="Пульт управления с семью горящими плитками: guard, Evidence Loop, проверка отчётов, счётчик токенов, непрерывность и память, журнал событий v1 и набор регрессий, у каждой — доказательство, что она работает." width="600">
  </picture>
</p>

Каждая проверка не просто существует. Она показывает вам, что включена.

- 🛡️ **Guard** — До запуска команды оболочки запрещает выводить окружение целиком, отключать песочницу, обходить хуки Git и завершать процессы по имени.<br>
  💡 *Контрольная лампа:* `aiews-guard-canary` получает ответ, только когда guard работает. Видели вживую на всех трёх агентах.
- 🔁 **Evidence Loop** — Запускает доверенные тесты в отдельном процессе вместе с контролями, записанными для уже исправленных дефектов. Когда он запускается, вернувшийся покрытый дефект обнаруживается, даже если агент изменил тесты.<br>
  💡 *Контрольная лампа:* Вердикт: PASS, REVIEW или FAIL. В репозитории с зарегистрированными контролями FAIL предупреждает агента в конце хода (медленная проверка сообщает в одном из следующих ходов); необязательный pre-commit-шлюз отклоняет коммит с FAIL (REVIEW проходит: решаете вы при интеграции).
- 🧾 **Проверка отчётов** — `aiews_report.py check` сравнивает то, что заявляет Worker (файлы, коммиты, push, PR), с Git и GitHub и запускает тестовые команды, которые даёт Orchestrator.<br>
  💡 *Контрольная лампа:* Вердикт до того, как кто-то прочтёт отчёт: PASS, REVIEW или FAIL.
- 🔢 **Счётчик токенов** — `tools/token_meter.py` считает токены по сессиям и по задачам Orca из собственных транскриптов агентов.<br>
  💡 *Контрольная лампа:* Одна строка на задачу Orca (или на сессию без id задачи) среди сессий, которые он может прочитать. Antigravity указывается отдельно как UNKNOWN, никогда как ноль.
- 🧠 **Непрерывность и память** — План хранится на диске в `project/`, выводы — в Agent Memory. Там, где работают хуки AIWS (в Codex — только после `/hooks`), новая сессия любого агента начинается с активным планом и памятью проекта; план, не помещающийся в стартовый бюджет, заменяется предупреждением с его путём.<br>
  💡 *Контрольная лампа:* В конце каждого хода хуки предупреждают агента, если план и контекст расходятся; кроме того, `aiews_continuity.py check` падает, если релиз с локальным тегом всё ещё назван кандидатом (сначала выполните `git fetch --tags`).
- 📼 **Журнал событий v1** — Чёрный ящик. Одна строка на событие: запреты, канарейки, вердикты и запуски сессий. Без содержимого, команд, значений и путей.<br>
  💡 *Контрольная лампа:* Строки в `~/.aiews/events/`.
- 🧪 **Набор регрессий** — 15 тестовых случаев из уже встреченных сбоев: 11 регрессий и 4 контроля поведения, которое уже было правильным (`evals/aiews-09500/regressions/run.py`).<br>
  💡 *Контрольная лампа:* 15 из 15 проходят на 0.9.500; на 0.9.400 проходят только 4 контроля.

## Миссия от начала до конца

```mermaid
flowchart TD
    A["💡 Идея"] --> B["📝 Job Packet<br/>вы + Head of Engineering"]
    B --> C(["✅ GO<br/>ваше решение"])
    C --> D["🗺️ План в project/<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>выбирает агента, модель, усилия"]
    E --> F["🛠️ Workers<br/>по одной ограниченной задаче · guard включён"]
    F --> G["🔍 Доказательства<br/>тесты · Evidence Loop · проверка отчётов"]
    G --> H["👀 Независимое ревью<br/>другое семейство агентов"]
    H --> I(["🏁 Вы принимаете<br/>или меняете курс"])
```

1. **Job Packet.** Вы и Head of Engineering превращаете идею в контракт.
2. **GO.** Решаете вы. До этого ничего не запускается.
3. **План.** Orchestrator записывает план в `project/plans/`, чтобы другая сессия любого агента могла продолжить с этого места.
4. **Маршрутизация и работа.** Smart Routing выбирает подходящего Worker для каждой задачи; там, где работают хуки AIWS, guard проверяет каждую команду оболочки.
5. **Доказательства.** Тесты и Evidence Loop проверяют код; проверка отчётов сравнивает заявления Worker с Git и GitHub.
6. **Ревью.** Агент другого семейства проверяет точный коммит, только на чтение ([памятка ревьюера](deployment/orca/companion/reviewer-brief-template.md)).
7. **Ваше решение.** Вы принимаете или меняете курс. То, что Job Packet оставляет за вами, возвращается к вам вопросом; остальные решения следуют полномочиям, которые даёт Job Packet.

## Установка, обновление, откат

**Установка в один шаг.** Клонируйте репозиторий (он приватный: запросите доступ к `icaceresc/aiws`), откройте в этой
папке Claude Code, Codex или Antigravity и скажите: *«Install AIWS»*. Агент следует [INSTALL.md](INSTALL.md): спрашивает
только необходимое (например, какой бот Orca станет вашим Head of Engineering), устанавливает, проверяет и передаёт вам
шаги, которые можете сделать только вы.

Нужны Git, Python 3.9 или новее (3.13 для Evidence Loop) и хотя бы один из трёх агентов с выполненным входом.

<details>
<summary>Вручную</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` ничего не меняет. `install` делает резервную копию, применяет и проверяет каждого найденного агента (Codex — в каждом
доме Codex, системном и Orca) и заканчивает тем, что можете сделать только вы. Замените `none` именем своего бота Orca,
чтобы он стал вашим Head of Engineering. Подключить репозиторий: `python -B deployment/setup/aiews_setup.py init --repo <path>`.
</details>

**Codex: `/hooks` после каждого обновления.**

1. В Codex введите `/hooks`.
2. Доверьтесь хукам `aiews-continuity`.
3. Повторите в каждом доме Codex, которым пользуетесь (системном и Orca).
4. Перезапустите открытые сессии агентов.

Делайте это снова после каждого обновления, которое меняет файл плагина (0.9.501 меняет). До этого guard в Codex не
работает, а `verify` показывает `trust:codex` как MANUAL.

**Обновление** из вашего клона. Замените `none` именем своего бота Orca, чтобы обновился и его профиль Head of Engineering; используйте `none` только без Orca или без выбранного бота:

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**Откат.** В конце `install` печатает команды, которые его отменяют (`To undo this install`), с домом Codex там, где он
нужен: выполните их. Чтобы вернуться к 0.9.400, выполните `rollback --backup <id>`
для каждого apply обновления в обратном порядке, каждый с тем `CODEX_HOME`, который `install` для него напечатал, затем
`verify` из checkout `v0.9.400`.

<details>
<summary>Agent Memory: пауза, отмена, перенос</summary>

- Пауза: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` отменяет её). Команды ниже используют тот же префикс.
- Вернуть забытую или поглощённую при merge память: `history`, затем `restore <id>` (то, что merge изменил в сохранённой памяти, остаётся). Импорт автоматического снимка из `~/.aiews/memory/backups/` заменяет всё хранилище.
- Перенести на другой компьютер: `export --out <file>` (он также пишет `<file>.json`), скопируйте оба файла, затем там выполните `import --merge <file>`. Без `--merge` `import` заменяет хранилище (сначала сохранив копию).

Подробнее в [deployment/continuity](deployment/continuity/README.md).
</details>

## Новое в 0.9.501: снова AI Work System, актуальный Smart Routing

Небольшой патч-релиз поверх 0.9.500; проверки те же.

- **AI Work System (AIWS).** Продукт возвращает своё имя; идентификаторы и папка данных остаются прежними, поэтому обновление не требует миграции.
- **Smart Routing из реальных каталогов.** Таблица маршрутизации следует моделям, которые каждый установленный агент предлагает сегодня (Claude Code, Codex, Antigravity), читает 5-часовой и недельный запас там, где агент его сообщает (`orca account list`, `agy -p /usage`), и помечает остальное как UNKNOWN.

Подробности: [заметки к релизу 0.9.501](distribution/RELEASE-0.9.501.md).

## Новое в 0.9.500: проверки, работу которых видно

0.9.400 заставил проверки действовать. 0.9.500 показывает, что они работают. Кроме того, он убирает ложные вердикты.

- **Настоящее доверие Codex.** `verify` проверяет содержимое, которому Codex действительно доверился, поэтому изменённый плагин показывает MANUAL, а не ложный PASS.
- **Канарейка guard.** `aiews-guard-canary` доказывает, что guard работает в канале, независимо от модели.
- **Более честная проверка отчётов.** Шестнадцатеричное число в тексте отчёта больше не даёт ложный FAIL; ветки, которые есть только на удалённом репозитории, читаются по точному ref.
- **Набор регрессий.** 15 тестовых случаев из уже встреченных сбоев (11 регрессий, 4 контроля), запускаемых на 0.9.400 и на кандидате.
- **Проверки закрытия.** `aiews_continuity.py check` падает, если релиз с локальным тегом всё ещё назван кандидатом (сначала выполните `git fetch --tags`).
- **Журнал событий v1.** Локальный чёрный ящик в `~/.aiews/events/events-v1.jsonl`.
- **Памятка ревьюера.** Каждое независимое ревью начинается с одного шаблона: только чтение, точный SHA, сначала проверка отчётов.

Подробности и измерения: [заметки к релизу 0.9.500](distribution/RELEASE-0.9.500.md). Ранние версии: [релизы](https://github.com/icaceresc/aiws/releases) и [distribution/](distribution/).

## Честные ограничения

- **Guard — эвристика, а не песочница.** Он останавливает известные команды и их обычные варианты, но не целеустремлённый
  скрипт. Каждая команда оболочки в Windows стоит около 200 мс.
- **Codex нужен `/hooks`** в каждом доме Codex, снова после каждого обновления, которое меняет файл плагина.
- **Живые проверки частичны.** Канарейку видели вживую на всех трёх агентах (Codex — в изолированном доме); проверки
  закрытия и журнал событий доказаны тестами, но ещё не вживую на каждом агенте.
- **Журнал событий может потерять событие** (занята блокировка, ошибка диска, нет дома AIWS). AIWS никогда его не читает,
  и он никогда не блокирует проверку.
- **Agent Memory экспериментальна.** Сохранит ли агент память и воспользуется ли ей, зависит от модели. Память никогда не
  синхронизируется между компьютерами.
- **Smart Routing — эвристика.** Измеренной экономии нет.
- **Проверялась только Windows 11.** Сессии на macOS и Linux — нет.
- Никаких обещаний правильных результатов или полной автономии: агенты всё ещё могут ошибаться. AIWS делает их работу ограниченной, видимой и проверяемой.

## Ссылки

- **Начните здесь:** [INSTALL.md](INSTALL.md) · [Заметки к релизу 0.9.501](distribution/RELEASE-0.9.501.md)
- **Как работает команда:** [Worker Core](worker/aiews-worker.md) · [Оркестрация](skills/aiews-orchestration/SKILL.md) ·
  [Профиль Head of Engineering](deployment/orca/companion/README.md) · [Шаблон Job Packet](deployment/orca/companion/job-packet-template.md) ·
  [Smart Routing](deployment/orca/smart-routing.md) · [Памятка ревьюера](deployment/orca/companion/reviewer-brief-template.md)
- **Проверки:** [Guard, непрерывность, память и журнал событий](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
  [Набор регрессий](evals/aiews-09500/regressions/README.md) · [Счётчик токенов](tools/token_meter.py)
- **Orca, официальный дом:** [Orca](https://github.com/stablyai/orca) · [AIWS в Orca](deployment/orca/README.md) · [Запросы к Orca](deployment/orca/orca-requests.md)

<details>
<summary>Десять Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — Превращать идею в ограниченные, проверенные миссии
- [aiews-development](skills/aiews-development/SKILL.md) — Создание, отладка, ревью и тестирование ПО
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — Эксплуатация, развёртывание и надёжность
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — Защитная безопасность: модели угроз, ревью доступа, усиление защиты
- [data-analysis](skills/data-analysis/SKILL.md) — Метрики, дашборды и BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — Что значат исходные данные: гранулярность, время, происхождение
- [data-engineering](skills/data-engineering/SKILL.md) — Конвейеры, модели данных и качество данных
- [data-science](skills/data-science/SKILL.md) — Эксперименты, статистический вывод и предсказательные модели
- [presentation-design](skills/presentation-design/SKILL.md) — Презентации на основе доказательств
- [skill-engineering](skills/skill-engineering/SKILL.md) — Создание и поддержка Skills
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *Строгость без бюрократии · Совершенство без перфекционизма · Автономия без безответственности*

**Благодарности и лицензия.** AIWS: [лицензия MIT](LICENSE). Иконки флагов: [lipis/flag-icons](https://github.com/lipis/flag-icons) ([MIT](docs/flags/LICENSE)).
Project Persistence заимствует идеи из [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT).
Agent Memory вдохновлена [Engram](https://github.com/Gentleman-Programming/engram) (MIT); AIWS не зависит от неё и не содержит её кода.
