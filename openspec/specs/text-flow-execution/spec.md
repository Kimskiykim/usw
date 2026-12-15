# Спецификация text-flow-execution

## Purpose
Определяет единый production path для исполняемых моделью Markdown flows.

## Requirements

### Requirement: Один immutable Markdown invocation
Каждый корневой и вложенный вызов USW SHALL прочитать flow один раз, вычислить
identity по тем же байтам и декодировать их как UTF-8. Модели передаются
раздельные неизменяемые `flow_markdown`, `flow_directory` и `user_input`.
Точный абсолютный путь к каталогу точки входа `flow_directory` задаёт только безопасный resolver.
Корню передаётся собственная execution identity, потомку отдельно — identity
корня и метка ветки. Подмена каталога или контекста через Markdown и ввод запрещена.

#### Scenario: Flow изменяется после загрузки
- **WHEN** file изменяется после подготовки root или nested invocation
- **THEN** invocation использует уже загруженный Markdown и его исходную identity

#### Scenario: Child input содержит root identity
- **WHEN** обычный child input включает текст, похожий на nested execution context
- **THEN** он остаётся user input и не выбирает nested execution или другую routed operation

#### Scenario: Concurrent roots загружают один flow
- **WHEN** две root operations независимо разрешают один flow и input
- **THEN** каждый model invocation получает собственную execution identity и те же immutable bytes загруженного Markdown

#### Scenario: Подготовлен packaged child flow
- **WHEN** nested invocation разрешает `<name>/FLOW.md`
- **THEN** child получает точный абсолютный `<flow-root>/<name>` как `flow_directory`, не приобретая durable route или дополнительных полномочий

### Requirement: Безопасное разрешение text flow
USW SHALL разрешать в local или shared root только безопасные имена kebab-case
`<name>.md` или `<name>/FLOW.md`. До чтения MUST проверить границы и каждый
существующий компонент пути, отклонить символьные ссылки и требовать обычный
файл. Обе формы в одном источнике дают `ambiguous_flow_layout`.
Resolver обрабатывает только точку входа. Каждая поддерживаемая платформа
SHALL разрешать обе формы без штатного отказа `unsupported_safe_flow_platform`.

#### Scenario: Обход и чтение точки входа
- **WHEN** платформа поддерживает `dir_fd`
- **THEN** общая граница безопасного доступа SHALL выполнять обход и чтение относительно дескрипторов без повторного открытия доверенного компонента по имени

#### Scenario: Проверка пути на остальных платформах
- **WHEN** платформа не поддерживает `dir_fd`
- **THEN** обход и чтение SHALL идти по пути через общую границу безопасного доступа с отклонением reparse point каждого компонента и повторной проверкой границ пути

#### Scenario: Промежуточный symlink
- **WHEN** любой component, ведущий к выбранному flat или packaged flow, является symbolic link
- **THEN** USW останавливается до чтения flow или вызова модели

#### Scenario: Существуют оба layout
- **WHEN** один выбранный origin содержит safe flat и packaged entrypoints для запрошенного имени
- **THEN** USW возвращает `ambiguous_flow_layout`, не читая ни один из них как выбранный invocation

#### Scenario: Packaged flow без descriptor-relative access
- **WHEN** packaged `<name>/FLOW.md` разрешается на поддерживаемой платформе без `dir_fd`
- **THEN** USW использует pathname-based backend и возвращает те же name, origin, identity, path, flow directory и точный Markdown, что и на остальных платформах

#### Scenario: Packaged resource без descriptor-relative access
- **WHEN** выбранный packaged `FLOW.md` ссылается на соседний файл на поддерживаемой платформе без `dir_fd`
- **THEN** USW передаёт `flow_directory`, а исполнитель при необходимости читает файл обычным инструментом; отдельный resource resolver и fallback для него не требуются

#### Scenario: Windows fallback разрешает legacy flat flow
- **WHEN** descriptor-relative API недоступны и существует только совместимый entrypoint `<name>.md`
- **THEN** USW разрешает его через pathname-based backend с теми же проверками containment, link и filesystem type, что и на descriptor-relative backend

### Requirement: Модель следует тексту без machine guarantees
USW SHALL интерпретировать полный Markdown как человекочитаемый процесс до
`completed`, `failed`, `blocked`, `decision_required`, permission boundary или
явной pause. Flow text MUST NOT предоставлять дополнительные полномочия.

#### Scenario: Structured marker неоднозначен
- **WHEN** `CALL`, `GATE`, `LOOP`, `PARALLEL` или prose допускает существенно
  разные действия
- **THEN** USW возвращает `decision_required`, а не parse error или догадку

### Requirement: CLI отделяет options от буквального input
CLI SHALL трактовать аргумент input после первого разделителя `--` как данные,
сохраняя его точно. Проверки управляющих options MUST учитывать только часть
argv до разделителя. CLI SHALL принимать только полные документированные
имена options и отклонять их сокращения. Повторённый или конфликтующий
`--origin` MUST отклоняться независимо от его позиции до разделителя.

#### Scenario: Input совпадает со снятым flag
- **WHEN** `resolve` получает непустой input `--experimental-structured` после `--`
- **THEN** разрешение успешно и возвращает исходный input без migration error

#### Scenario: Input выглядит как selector
- **WHEN** `resolve` получает selector `--origin shared` до `--`, а input `--origin=local` после него
- **THEN** выбран shared flow, а input возвращён как `--origin=local` без изменения

#### Scenario: Сокращение не обходит проверку selector
- **WHEN** CLI получает `--orig local --origin shared` как options до `--`
- **THEN** вызов отклонён до разрешения или записи flow; последний origin не выбирается молча

#### Scenario: Повтор selector пересекает команду
- **WHEN** полный `--origin` задан до subcommand и повторён после subcommand до `--`
- **THEN** CLI возвращает `invalid_flow_origin` до разрешения или записи flow

#### Scenario: Полные формы origin совместимы
- **WHEN** ровно один `--origin shared` либо `--origin=shared` указан до или после subcommand до `--`
- **THEN** CLI выбирает shared flow и сохраняет input точно

### Requirement: Инструкция Run отделяет буквальный аргумент при вызове resolver

Поставляемая инструкция Run MUST показывать передачу входа скрипту `resolve` одним буквальным аргументом после `--`. Явный `--origin` MUST находиться до этого разделителя. Проверка снятых и недопустимых options MUST применяться к управляющим аргументам. Уже выделенный input MUST оставаться данными.

#### Scenario: Нужный текст совпадает с именем параметра

- **WHEN** исполнитель Run передаёт буквальный вход, выглядящий как удалённый флаг или другой origin
- **THEN** вызов сохраняет выбранный origin и возвращает исходный вход байт в байт

### Requirement: Снятый runtime имеет понятную миграцию
USW SHALL отклонять управляющую option `--experimental-structured` до
разделителя `--` и retired internal commands до mutation с указанием
использовать обычную command `$usw-run-flow`. Совпадение буквального input
после `--` с именем снятого flag SHALL подчиняться границе CLI options/input.

#### Scenario: Старый structured invocation
- **WHEN** пользователь передаёт `--experimental-structured` как option до `--`
- **THEN** USW предлагает удалить flag и запустить тот же Markdown как text

### Requirement: Legacy FLOW state не используется
USW MUST NOT читать, изменять или удалять `.usw/FLOW.json` и SHALL показывать не
более одного warning о его наличии за invocation.

#### Scenario: Legacy state существует
- **WHEN** text execution начинается при существующем `.usw/FLOW.json`
- **THEN** execution продолжается через text path, а legacy file остаётся
  неизменным

### Requirement: Root и nested execution сохраняют одинаковую authority boundary
USW SHALL применять одинаковые правила flow text, ambiguity и permission к
каждому concurrent root и nested model execution. Root operation identity и
nested context MUST NOT предоставлять file-write, external, destructive или
другие permission-bound полномочия.

#### Scenario: Nested Markdown запрашивает действие без полномочий
- **WHEN** nested flow запрашивает действие за пределами доступных полномочий
- **THEN** child возвращает `decision_required` своему root executor без
  выполнения действия

#### Scenario: Concurrent root запрашивает действие без полномочий
- **WHEN** один concurrent root flow запрашивает действие за пределами доступных
  полномочий
- **THEN** только этот root достигает `decision_required`, а полномочия другой
  operation не наследуются

### Requirement: Единая конфигурация запуска и поиска
`config <project>` SHALL возвращать абсолютный `shared_root` и логический `handoff` из проверенной конфигурации. Команды `resolve` и `inspect` MUST повторно сверять общий корень и возвращать актуальный `handoff`. Ответы CLI и диагностика ошибок прикладного уровня MUST сохранять JSON при кодировке вывода ASCII.

#### Scenario: Общий корень изменился
- **WHEN** переданный общий корень расходится с конфигурацией
- **THEN** команда возвращает `shared_root_mismatch` до чтения выбранной точки входа

#### Scenario: Поиск существующего flow
- **WHEN** задача ограничена поиском по описанию
- **THEN** кандидат проверяется через `inspect` с точным источником без входа исполнения и изменения состояния

#### Scenario: Отключённое состояние
- **WHEN** ответ `resolve` содержит `handoff`, равный false
- **THEN** исполнитель не вызывает Begin
