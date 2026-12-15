# Спецификация markdown-flow-composition

## Purpose
Определяет обычный и structured text-first authoring в Markdown.

## Requirements

### Requirement: Обычный Markdown является форматом по умолчанию
Без явного выбора стиля `usw-create-flow` SHALL создавать обычный Markdown без
версии и DSL. Явные `-s` и `--structured` SHALL выбирать один стиль `version-2`.
До первого черновика нового flow без явного выбора стиля навык SHALL кратко назвать `version-2`,
`--structured`, `-s` и маркеры `CALL`, `GATE`, `LOOP`, `PARALLEL` как подсказки
модели без исполняемой семантики. Сообщение MUST NOT приостанавливать
обычное создание или требовать отдельного решения.

#### Scenario: Structured selector отсутствует
- **WHEN** пользователь создаёт flow без `-s` или `--structured`
- **THEN** сохранённый file является обычным Markdown

#### Scenario: Новый flow создаётся без флага выбора стиля
- **WHEN** обе точки входа нового flow отсутствуют и пользователь не передал
  `-s` или `--structured`
- **THEN** до первого черновика скилл сообщает о доступной нотации `version-2`
  и без ожидания ответа продолжает создание в обычном формате

#### Scenario: Structured selector передан
- **WHEN** пользователь создаёт flow с любым structured selector
- **THEN** сохранённый file использует ту же readable convention `version-2`

### Requirement: Составление завершается без исполнения
`usw-create-flow` SHALL записывать только выбранный safe Markdown file и MUST NOT
исполнять flow или любое описанное им действие.

#### Scenario: Flow создан
- **WHEN** запрошенный Markdown успешно сохранён
- **THEN** skill сообщает его name, origin и обычную command `$usw-run-flow`

### Requirement: Version-2 является authoring convention
Structured authoring SHALL использовать `version-2` и только применимые markers
`CALL`, `GATE`, `LOOP` и `PARALLEL`, чтобы intent было легко читать человеку и
модели. Convention MUST NOT обещать parser validation, deterministic
transitions, atomic parallelism, durable cursor, write authority или machine
guarantees.

#### Scenario: Control marker не нужен
- **WHEN** описанный процесс не содержит decision, loop или parallel work
- **THEN** authoring не добавляет соответствующий marker ради единообразия

#### Scenario: Существующий version-2 изменяется
- **WHEN** structured flow обновляется
- **THEN** его markers остаются readable guidance, а flow не передаётся validator

### Requirement: Очевидная структура может быть выведена из описания
Author MAY явно отразить в Markdown однозначные order, check, branch, bounded
return или independent work. Если существенно разные interpretation меняют
behavior, actor или external effect, author MUST запросить недостающее решение,
а не выдумывать его.

#### Scenario: Описание имеет два существенных смысла
- **WHEN** запрошенный процесс не определяет, какое consequential action выполнить
- **THEN** authoring задаёт один необходимый вопрос до сохранения этого behavior

### Requirement: Flow text не предоставляет полномочия
Authoring SHALL сохранять запрошенный пользователем процесс и явно показывать,
что Markdown не может разрешать external, destructive или иные permission-bound
действия.

#### Scenario: Flow упоминает deployment
- **WHEN** flow указывает выполнить deploy результата
- **THEN** последующее execution всё равно требует обычную user и platform
  permission boundary
