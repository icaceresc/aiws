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
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500, AIE Work System: Human Driven, AI Powered, Evidence Verified" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Home: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Agents: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Ten Skills" src="https://img.shields.io/badge/Skills-10-0338E0?style=flat-square">
  <img alt="Tested on Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIE-WS — первый продукт AIE (AIE = Analytics, Intelligence and Engineering): способ работы с
ИИ-агентами, который даёт надёжные, проверяемые результаты. Вы ставите цель и сохраняете за собой
решения; агенты выполняют ограниченную по объёму работу и подтверждают её доказательствами. Он
устанавливается в уже используемые вами агенты (Claude Code, Codex, Antigravity) как
инструкции, Skills и несколько небольших хуков. Это не новое приложение и не сервис. В командах и
именах файлов он пишется `aiews`; репозиторий называется `aie-ws`.

**За одну минуту:**

- **Решаете вы.** Ничего важного не происходит без вашего GO, и результат принимаете вы.
- **Агенты работают над ограниченными задачами.** У каждой миссии есть письменный контракт: цель, границы, проверки.
- **Доказательства, а не обещания.** Каждый результат приходит с тестами, диффами и отчётом, который можно проверить.

## Кто что делает

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="Четыре уровня: Human (CEO, принимает решения и несёт ответственность), Strategic Companion (бот Orca, который пишет Job Packet и никогда не исполняет), по одному Project Orchestrator на миссию и Workers. Отчёты с доказательствами поднимаются обратно вверх." width="680">
  </picture>
</p>

| Роль | Что делает | Чего не делает никогда |
|---|---|---|
| **Human** | CEO. Ставит цель, принимает решения, даёт GO и принимает результат. Несёт ответственность. | — |
| **Strategic Companion** | Бот Orca, который вы настраиваете. Вместе с вами дорабатывает идею, пишет **Job Packet** (контракт миссии), по каждому решению спрашивает вас кнопками, после вашего GO запускает одного Orchestrator, сверяет его отчёты с доказательствами и сообщает вам результат. | Выполнять работу. |
| **Project Orchestrator** | Один на миссию. Пишет план, подбирает подходящего Worker для каждой задачи, контролирует его и проверяет доказательства. На каждом гейте спрашивает Companion. | Расширять границы. Говорить с вами напрямую. |
| **Workers** | Claude Code, Codex или Antigravity. Выполняют одну ограниченную задачу, проверяют её локально и отчитываются с доказательствами. | Принимать собственную работу. |

**Head of Engineering под вашим именем в Orca.** Главный бот занимает роль Head of Engineering и использует профиль Strategic Companion из AIEWS. В Orca он показан под выбранным вами именем, например Punky: это бот, которого вы указываете в `install --orca-bot <name>`, а не новая настройка. Имя, характер и настройки — ваши; AIE-WS поставляет роль, а не личность. Более широкая иерархия (ведущие по направлениям) — по-прежнему нерешённый вопрос Human и не входит в эту версию.

## Как идёт миссия

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="Цикл из четырёх шагов: 1 Job Packet, 2 GO, 3 Orchestration, 4 Report; затем следующая миссия снова начинается с 1." width="680">
  </picture>
</p>

1. **Job Packet.** Вы и Companion превращаете идею в контракт: цель, границы, что можно и что нельзя
   менять, проверки и какие решения остаются за вами.
2. **GO.** Решаете вы. До него ничего не запускается.
3. **Orchestration.** Orchestrator записывает план в репозиторий, запускает Workers, проверяет
   их доказательства и возвращает наверх каждое существенное решение в виде вопроса.
4. **Report.** Доказательства поднимаются вверх: Workers → Orchestrator → Companion → вы. Вы принимаете
   результат или меняете курс, и следующая миссия начинается с нового Job Packet.

## Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca — официальный дом и основной канал; агенты Claude Code, Codex и Antigravity работают и без Orca. Под ними — переносимое ядро AIE-WS Core: Project Persistence, Agent Memory, Evidence Loop, Orchestration, Smart Routing и десять Skills." width="680">
  </picture>
</p>

Software Garden — это всё, что растёт под каждой сессией и каждым агентом. Это одно и то же ядро
в каждом агенте, и оно не зависит ни от Orca, ни от модели, ни от провайдера.

| Часть | Что она делает для вас |
|---|---|
| **Project Persistence** | Каждый репозиторий хранит свой контекст и активный план в `project/`. Новая сессия любого агента начинает с понимания того, что решено и что дальше. |
| **Agent Memory** *(экспериментально)* | Одно локальное хранилище на компьютер. Агенты вспоминают выводы по проекту в начале сессии, сохраняют новые после реальной работы и поддерживают хранилище в порядке. Всё журналируется и обратимо; окончательно удалять может только вы. |
| **Evidence Loop** | Верификатор, который запускает доверенные тесты в отдельном процессе и отклоняет изменение, возвращающее зафиксированный дефект, даже если агент отредактировал тесты. |
| **Orchestration** | Превращает идею в ограниченные миссии: план, делегирование, проверка. Используется Companion и Orchestrator. |
| **Smart Routing** | Поддерживаемая таблица, которая предлагает агента, модель, effort и сессию для каждого вида задач. Это эвристика, а не измеренный оптимум. |
| **Worker Core** | Общие правила, которым следует каждый агент: изучить, реализовать, проверить, отчитаться и остановиться перед решениями, которые не его. |
| **Ten Skills** | Специализированный опыт, подгружаемый, когда он нужен задаче (ниже). |

| Skill | Для чего |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | Превращение идеи в ограниченные, проверенные миссии |
| [aiews-development](skills/aiews-development/SKILL.md) | Разработка, отладка, ревью и тестирование ПО |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | Эксплуатация, развёртывание и надёжность |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | Защитная безопасность: модели угроз, ревью доступа, харденинг |
| [data-analysis](skills/data-analysis/SKILL.md) | Метрики, дашборды и BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | Что означают исходные данные: гранулярность, время, lineage |
| [data-engineering](skills/data-engineering/SKILL.md) | Пайплайны, модели данных и качество данных |
| [data-science](skills/data-science/SKILL.md) | Эксперименты, статистический вывод и предиктивные модели |
| [presentation-design](skills/presentation-design/SKILL.md) | Презентации, построенные на доказательствах |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Создание и сопровождение Skills |

## Дома в Orca

[Orca](https://github.com/stablyai/orca) — официальный дом и основной канал AIE-WS. Orca запускает
CLI агентов, и каждый из них загружает плагины AIE-WS и Worker Core, которые разместил установщик,
поэтому каждый бот, оркестратор и воркер Orca получает AIE-WS без какого-либо кода, специфичного для
Orca. Companion использует элементы ботов Orca для ваших решений и воркеров Orca для миссий.

Ядро остаётся переносимым: без Orca те же агенты работают так же, а любой агент может играть роль
Companion или Orchestrator в том канале, который у вас есть.

Руководства: [Orca](deployment/orca/README.md) · [Профиль Companion](deployment/orca/companion/README.md) ·
[Шаблон Job Packet](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Цикл Orchestrator](skills/aiews-orchestration/references/orca-loop.md)

## Поддерживаемые агенты

То, что было замечено работающим в реальных сессиях для 0.9.202 (0.9.300 сохраняет возможности и переименовывает плагины):

| Агент | Worker Core и Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Да | Автоматически | Автоматически |
| Codex (в том числе аккаунты под управлением Orca) | Да | Автоматически после доверия хукам через `/hooks` (снова после каждого обновления, которое меняет файл плагина) | Автоматически после `/hooks` |
| Antigravity | Да | Автоматически | Автоматически (сохранения идут через небольшую очередь из-за его песочницы) |

## Рабочий день

1. Вы говорите Claude Code: *"Make the test suite pass. Don't commit."*
2. Он читает активный план из `project/` и воспоминания этого проекта, чинит код, запускает тесты и отчитывается.
3. Прежде чем закончить, он сохраняет то, что следующей сессии пришлось бы открывать заново:
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`.
4. Завтра сессия Codex в Orca получает задачу по возврату средств. Она находит это воспоминание и
   нерешённое бизнес-правило, записанное другим агентом, и спрашивает вас, вместо того чтобы
   выдумывать недостающие детали.
5. После того как кто-то переименовал `SHOP_DB_DSN`, следующий агент замечает, что воспоминание больше
   не соответствует коду. Он заменяет воспоминание, объединяет дубликат и сообщает об этом в отчёте.
6. Если позднее изменение вернёт зафиксированный дефект, Evidence Loop его отклонит, даже если тесты тоже были отредактированы.

Шаги 1–5 взяты из реальных сессий валидации 0.9.202 ([отчёт](evals/aiews-09202-13/REPORT.md)); шаг 6
проверяется собственным набором тестов верификатора и проверкой релиза.

## Новое в 0.9.500: проверки, работу которых видно

0.9.400 заставила проверки действовать; 0.9.500 показывает, что они работают, и учит их судить верно.

- **Настоящее доверие в Codex.** `verify` проверяет содержимое, которому доверился Codex: после обновления, меняющего файл плагина, он сообщает, что в каждом домашнем каталоге Codex нужен `/hooks`, а не выдаёт ложный PASS.
- **Признак жизни guard.** Команда `aiews-guard-canary` доказывает, что guard работает в канале; видно вживую в Claude Code, Codex и Antigravity.
- **Более честная проверка отчётов.** Шестнадцатеричное число в тексте отчёта больше не даёт ложный FAIL: хеш содержимого проходит, неизвестный идентификатор, который текст называет коммитом, даёт REVIEW, а заявленные коммиты (`--commits`), push, PR и тесты по-прежнему дают FAIL, если они ложны; ветки, существующие только на удалённом репозитории, читаются по точной ссылке.
- **Набор регрессий.** Уже встреченные сбои выполняются как тесты против 0.9.400 и кандидата.
- **Проверки закрытия.** `aiews_continuity.py check` падает, если релиз с тегом всё ещё назван кандидатом; `plan` перечисляет старые остатки OpenCode как необязательную очистку.
- **Локальный журнал событий.** Что сделали проверки (блокировки, канарейки, вердикты, начала сессий), записывается в `~/.aiews/events/` как закрытые метаданные, без содержимого, команд и значений.
- **Шаблон для ревьюера.** Независимые ревью начинаются с одного шаблона: только чтение, точный SHA, сначала проверка отчёта.

Подробности и измерения: [примечания к релизу](distribution/RELEASE-0.9.500.md).

## Новое в 0.9.400: проверки, которые срабатывают сами

От сильных руководств к работающим датчикам; ваш способ работы не меняется.

- **Защитные барьеры.** Команда, которая выводит переменные окружения, отключает песочницу, обходит хуки Git или завершает процессы по имени, отклоняется до запуска в Claude Code, Codex и Antigravity. Учётные данные, выведенные любым другим путём, сообщаются в конце хода.
- **Стоимость задачи.** `tools/token_meter.py` считает токены по сессиям и по задачам Orca из собственных журналов агентов, с базовой линией.
- **Живой Evidence Loop.** Ошибка, превращённая в контроль, теперь останавливает коммит, который её возвращает (pre-commit), и предупреждает в конце хода, а не только в CI.
- **Проверенные отчёты.** `aiews_report.py check` сверяет то, что заявляет Worker (файлы, коммиты, push, PR, проверки), с Git и GitHub до того, как кто-то прочитает отчёт.
- **Более лёгкие сессии.** Меньше текста при старте сессии; то, что может исправить только Orca, записано как запросы ([orca-requests.md](deployment/orca/orca-requests.md)).

Подробности и измерения: [примечания к релизу](distribution/RELEASE-0.9.400.md).

## Установка: скажите агенту

1. **Получите доступ.** Репозиторий приватный: запросите доступ к `icaceresc/aie-ws` и склонируйте его:

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **Откройте агента в этой папке** (Claude Code, Codex или Antigravity) и скажите: *«Установи AIEWS»*.
3. **Остальное он сделает сам.** Он спросит только самое необходимое (например, какой бот Orca станет вашим Strategic Companion), установит, проверит и даст короткий список того, что можете сделать только вы (например, доверить хуки в Codex). Чему следует агент: [INSTALL.md](INSTALL.md).

## Установка

Нужны Git, Python 3.9 или новее (3.13 для Evidence Loop) и хотя бы один поддерживаемый агент, в
который уже выполнен вход. Репозиторий приватный, поэтому нужен доступ к нему.

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` ничего не меняет и перечисляет, что он установил бы для каждого агента. `install` делает
резервную копию, применяет и проверяет каждого найденного агента, а Codex — в каждом домашнем каталоге Codex
(системном и каталоге Orca), печатает идентификатор отката для каждого применения и заканчивает списком того, что можете
сделать только вы. После этого запустите новые сессии агентов. В Codex введите `/hooks` и доверьте хукам
`aiews-continuity` в каждом используемом домашнем каталоге Codex, снова после каждого обновления AIEWS, которое
меняет файл этого плагина (это обновление меняет). Можно и просто попросить агента: *"Install AIEWS following INSTALL.md"*. Подробности: [INSTALL.md](INSTALL.md). В командах замените `none` именем своего бота Orca, чтобы он стал вашим Head of Engineering.

Чтобы подключить репозиторий: `python -B deployment/setup/aiews_setup.py init --repo <path>`.

## Обновление

Из вашего существующего клона (старый может называться `ai-work-system`; GitHub перенаправляет старое имя):

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

Начиная с 0.9.203, `apply` один раз копирует вашу Agent Memory в новый дом и выводит из работы старые
плагины. С Codex: доверьте переименованным хукам через `/hooks`, затем снова выполните
`apply --agents codex --yes`, чтобы вывести из работы плагин Codex версии 0.9.203. С Orca есть два домашних
каталога Codex (системный и Orca); точный порядок описан в [INSTALL.md](INSTALL.md#what-install-does-manual-fallback). Затем
перезапустите старые сессии и выполните
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge`.

## Восстановление и откат

- **Приостановить Agent Memory**: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` отменяет).
- **Отменить изменение памяти**: `aiews_memory.py history`, затем `restore <id>`, либо `import` одного из
  автоматических снимков в `~/.aiews/memory/backups/`.
- **Перенести на другой компьютер**: `aiews_memory.py export --out <file>`, затем `import <file>` там.
- **Отменить установку**: `python -B deployment/setup/aiews_setup.py rollback` (один раз на каждый apply).
- **Вернуться к 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` для каждого apply, в обратном порядке, для всех (откат apply домашнего каталога Orca — с тем же `CODEX_HOME`), затем `verify`. Setup отказывает в откате не по порядку и печатает `NEXT` со следующей резервной копией и её `CODEX_HOME`. Переустановка из чекаута v0.9.203 **не** отменяет 0.9.300: тот установщик управляет только `aiws-local`, поэтому оба набора плагинов остались бы активны. Хранилище 0.9.203 в `~/.aiws` не затронуто; чтобы перенести назад воспоминания, записанные в 0.9.300, выполните `aiews_memory.py export --out <file>`, а затем `import --merge <file>` (никогда не простой `import`, который заменяет хранилище). Удалять ли `~/.aiws` — решаете вы.

Подробнее — в [примечаниях к релизу](distribution/RELEASE-0.9.500.md) и [deployment/continuity](deployment/continuity/README.md).

## Как мы работаем

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**
>
> *Строгость без бюрократии · Совершенство без перфекционизма · Автономия без безответственности*

## Ограничения

- **Барьер — эвристика, а не песочница.** Он останавливает известные команды и их обычные варианты, но не целенаправленный скрипт; убрать учётные данные из окружения агентов — задача Orca (запрос ORCA-1). Каждая команда оболочки стоит около 200 мс в Windows.
- **Живые проверки неполные.** Канарейка guard видна вживую в Claude Code, Antigravity и Codex (в изолированном домашнем каталоге); проверки закрытия и журнал событий 0.9.500 подтверждены тестами, но ещё не живой сессией каждого агента.
- **Agent Memory экспериментальна.** Сохранит ли агент что-либо, насколько мелко он разбивает выводы
  и использует ли воспоминание, зависит от модели. Ошибочный forget журналируется и обратим, но скрывает
  воспоминание, пока кто-нибудь не выполнит restore. Воспоминания никогда не синхронизируются между
  компьютерами: используйте export и import. Области по проектам — это соглашение для одного
  пользователя, а не граница безопасности.
- **Smart Routing — эвристика.** Измеренной оптимальности или экономии нет.
- **Codex требует доверия через `/hooks`** в каждом используемом домашнем каталоге Codex и снова после каждого
  обновления AIEWS, меняющего файл плагина `aiews-continuity` (0.9.500 меняет; в 0.9.300 хуки переименовали).
- **Проверялась только Windows 11.** Сессии агентов на macOS и Linux не проверялись.
- Детали Orca проверены на Orca 1.4.265 и могут измениться вместе с ней. Мы не обещаем верных
  результатов, полной автономии или измеренной экономии: агенты всё ещё могут ошибаться; AIE-WS делает
  их работу ограниченной, видимой и проверяемой.

## Внутри репозитория

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence и Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Дистрибутивы](distribution/README.md) · [Руководство по установке](INSTALL.md) · [Примечания к релизу](distribution/RELEASE-0.9.500.md)

## Благодарности и лицензия

- AIE-WS: [MIT License](LICENSE). До 0.9.203 включительно репозиторий и плагин назывались
  `ai-work-system`; в 0.9.300 их переименовали (см. [примечания к релизу](distribution/RELEASE-0.9.300.md)).
- Иконки флагов: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT License](docs/flags/LICENSE).
- Project Persistence развивает идеи [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); см. [deployment/continuity](deployment/continuity/README.md#provenance).
- Agent Memory вдохновлена проектом [Engram](https://github.com/Gentleman-Programming/engram) (MIT) — постоянной памятью для ИИ-агентов программирования на SQLite + FTS5. Только вдохновение: AIEWS не зависит от Engram и не содержит его кода.
