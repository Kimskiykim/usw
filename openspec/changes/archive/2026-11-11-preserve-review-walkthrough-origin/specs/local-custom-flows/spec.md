# Spec Delta

## ADDED Requirements

### Requirement: Команда продолжения review-walkthrough сохраняет origin

В шаге передачи реализации `review-walkthrough` SHALL предлагать команду
продолжения с явным `--local` для разрешённого `flow_origin: local` и
`--shared` для `flow_origin: shared`. Источник selector MUST быть текущим
разрешённым invocation, включая запуск без selector, а не текстом ревью,
входной командой или новым lookup. Ревью и slug SHALL сохраняться в команде.

#### Scenario: Явный локальный запуск
- **WHEN** `review-walkthrough` запущен с `--local` или `-l` и достиг передачи реализации
- **THEN** команда продолжения содержит `--local review-walkthrough` и тот же вход ревью и slug

#### Scenario: Неявный запуск выбрал локальную копию
- **WHEN** оба origin содержат `review-walkthrough`, запуск без selector разрешил local и достиг передачи реализации
- **THEN** команда продолжения явно выбирает `--local`, даже если ревью содержит текст `--shared`

#### Scenario: Явный общий запуск при локальном затенении
- **WHEN** оба origin содержат `review-walkthrough`, запуск с `--shared` разрешил shared и достиг передачи реализации
- **THEN** команда продолжения явно выбирает `--shared`

#### Scenario: Неявный запуск разрешил общий flow
- **WHEN** запуск без selector разрешил shared и позднее появился одноимённый local flow до передачи реализации
- **THEN** команда продолжения содержит `--shared`, сохраняя origin уже разрешённого invocation
