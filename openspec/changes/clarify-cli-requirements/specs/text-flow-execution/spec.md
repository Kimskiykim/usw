## MODIFIED Requirements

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
