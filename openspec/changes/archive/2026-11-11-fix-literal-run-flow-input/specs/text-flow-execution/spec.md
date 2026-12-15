# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Снятый runtime имеет понятную миграцию
USW SHALL отклонять управляющую option `--experimental-structured` до
разделителя `--` и retired internal commands до mutation с указанием
использовать обычную command `$usw-run-flow`. Совпадение буквального input
после `--` с именем снятого flag SHALL подчиняться границе CLI options/input.

#### Scenario: Старый structured invocation
- **WHEN** пользователь передаёт `--experimental-structured` как option до `--`
- **THEN** USW предлагает удалить flag и запустить тот же Markdown как text
