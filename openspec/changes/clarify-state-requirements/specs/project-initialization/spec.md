## MODIFIED Requirements

### Requirement: Initialization учитывает handoff capability
`/usw-init` SHALL создавать только отсутствующие артефакты USW для выбранной
конфигурации v1 и MUST сохранять каждый существующий обычный файл побайтово.
Пустой маршрутизатор `.usw/HANDOFF.md` входит в начальный набор только при
действующем `handoff: true`. При `handoff: false` инициализация MUST NOT
читать, создавать или изменять `.usw/HANDOFF.md`, `.usw/handoffs/` или
черновики отдельных операций.

#### Scenario: Default workspace инициализируется
- **WHEN** пользователь запускает `/usw-init` без существующей configuration
- **THEN** отсутствующий default standalone inventory с empty HANDOFF router создаётся, а существующие files сохраняются

#### Scenario: Новый workspace без handoff
- **WHEN** project configuration содержит `handoff: false`
- **THEN** flow roots и остальной workspace создаются без router и operation directory

#### Scenario: Capability снова включена
- **WHEN** `handoff` меняется с `false` на `true`, а HANDOFF отсутствует
- **THEN** повторный init создаёт empty HANDOFF router без изменения других files

#### Scenario: Legacy role scenario уже существует
- **WHEN** configured flow root содержит один или несколько legacy `flow-scenario-*` files
- **THEN** initialization сохраняет их byte-for-byte и независимо создаёт только отсутствующие example files

## ADDED Requirements

### Requirement: Начальный набор включает конфигурацию и примеры
При любом режиме handoff `/usw-init` SHALL сразу обеспечивать наличие
`usw.yaml`, `.usw/.gitignore`,
`<flows.root>/examples/{chat-review.md,dev-test.md,plan-small-steps.md,refine-intent.md}`
и `<flows.root>/examples/README.md` с пояснением назначения примеров.

#### Scenario: Отсутствует только описание примеров
- **WHEN** все примеры уже есть, но их README отсутствует
- **THEN** инициализация создаёт описание и сохраняет содержимое каждого примера

### Requirement: Инициализация сохраняет прежние сценарии ролей
Инициализация MUST NOT создавать, удалять, перемещать или перезаписывать
прежние `flow-scenario-analysis.md`, `flow-scenario-development.md` или
`flow-scenario-testing.md`.

#### Scenario: Установка в пустой проект
- **WHEN** в проекте нет прежних сценариев ролей
- **THEN** создание примеров не добавляет прежние сценарии
