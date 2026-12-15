# Спецификация packaged-flow-layout

## Purpose
Определяет skill-подобный каталог flow: канонический entrypoint
`<flow-root>/<name>/FLOW.md`, совместимость с flat layout `<name>.md`,
запрет двух layout для одного имени в одном origin и чтение соседних
файлов относительно возвращённого `flow_directory`.

## Requirements

### Requirement: Packaged flow имеет один канонический entrypoint
USW SHALL распознавать `<flow-root>/<name>/FLOW.md` как packaged flow для safe
kebab-case selector `<name>` и SHALL использовать этот layout для вновь
создаваемых flows. Он SHALL продолжать распознавать совместимый flat layout
`<flow-root>/<name>.md`.

#### Scenario: Создание нового packaged flow
- **WHEN** safe имя flow отсутствует в выбранном origin и пользователь создаёт его
- **THEN** USW записывает только `<flow-root>/<name>/FLOW.md` как его entrypoint

#### Scenario: Запуск существующего flat flow
- **WHEN** для выбранных имени и origin существует только
  `<flow-root>/<name>.md`
- **THEN** USW разрешает и запускает этот flat flow без миграции

### Requirement: Одно имя имеет один layout на origin
USW MUST отклонять выбранный origin с `ambiguous_flow_layout`, когда
`<flow-root>/<name>.md` и `<flow-root>/<name>/FLOW.md` оба являются runnable
entrypoints. Он MUST NOT использовать предпочтение layout, чтобы скрыть
неоднозначность.

#### Scenario: Оба entrypoint существуют в local flows
- **WHEN** local flow root содержит оба layout для одного запрошенного имени
- **THEN** разрешение останавливается с `ambiguous_flow_layout` до shared
  fallback или model execution

### Requirement: Package resources используют contained flow directory от resolver
USW SHALL передавать точный абсолютный `flow_directory` выбранной точки
входа отдельно от Markdown и ввода. Относительные ссылки на соседей
из упакованного `FLOW.md` исполнитель SHALL разрешать от `flow_directory`.
Читать и использовать их по необходимости обычными инструментами в пределах
разрешений. Не загружать автоматически. Текст flow не разрешает исполнение
файла или внешнее действие. Для плоского flow относительные пути сохраняют
прежнюю базу проекта или рабочего каталога.

#### Scenario: Граница чтения ресурсов
- **WHEN** исполнитель работает с соседним файлом уже выбранного пакета
- **THEN** USW MUST NOT требовать команду `resource`, base64, identity ресурса или повторное разрешение точки входа
- **AND** безопасный выбор и identity самого `FLOW.md` независимы от чтения соседей

#### Scenario: Источник относительного пути
- **WHEN** путь дан только в `user_input`
- **THEN** он остаётся входом пользователя без превращения в ссылку на ресурс

#### Scenario: Packaged flow ссылается на sibling script
- **WHEN** `<name>/FLOW.md` называет `scripts/check.py` и процессу нужен его текст
- **THEN** исполнитель читает файл обычным инструментом относительно `flow_directory`; само чтение не запускает скрипт

#### Scenario: Resource выходит за пределы своего package
- **WHEN** Markdown называет `../other-flow/FLOW.md`
- **THEN** USW не вводит специальный отказ `invalid_flow_resource`; доступ решается обычным инструментом и его разрешениями

#### Scenario: User input называет path внутри package
- **WHEN** `scripts/check.py` называет только user input, а не packaged `flow_markdown`
- **THEN** USW сохраняет его как user input и не перепривязывает автоматически к `flow_directory`

#### Scenario: Flat относительная ссылка остаётся совместимой
- **WHEN** совместимый flat flow содержит относительную ссылку на workspace, использовавшуюся до поддержки packaged flow
- **THEN** USW сохраняет её прежнюю интерпретацию относительно project/workspace вместо перепривязки к `flow_directory`

#### Scenario: Соседний файл меняется после выбора entrypoint
- **WHEN** файл рядом с `FLOW.md` изменён до обычного чтения агентом
- **THEN** агент получает содержимое на момент своего чтения; identity ранее выбранного entrypoint остаётся прежней и не обещает snapshot соседнего файла
