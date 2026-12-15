## MODIFIED Requirements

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
