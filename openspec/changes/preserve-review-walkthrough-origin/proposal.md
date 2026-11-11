# Proposal

## Why

В текущем `review-walkthrough` шаг 4 всегда предлагает продолжение с `--shared`,
хотя runner уже передаёт фактически разрешённый `flow_origin`. При локальном
запуске пользователь получает команду другого origin. Это подтверждённая
часть составной [AUD-I17](../../../usw/backlog/AUD-I17.md).

## What Changes

- Команда продолжения `review-walkthrough` получает явный selector из origin
  текущего разрешённого invocation, включая запуск без selector.
- Добавляются адресный контракт и проверки этой команды. Решения —
  в [design](design.md), полный DoD и Verification — в
  [единственной leaf task](tasks/1.1-preserve-origin/task.md).

## Scope

Только origin команды передачи реализации в шаге 4 `review-walkthrough`,
его нормативное описание, адресные проверки и точная отметка выбранной части
AUD-I17 при будущем apply.

## Non-goals

Другие части AUD-I17 (evidence-read `review-fix-and-backlog`, структура
`opsx-intent2spec`), AUD-F04, AUD-I13, механизм runner, HANDOFF/Resume,
identity REVIEW, миграция журналов и полномочия реализации. Карточку AUD-I17
целиком не закрывать. Этот change сейчас создаёт только план; apply отдельным
поручением.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `local-custom-flows`: команда продолжения `review-walkthrough` сохраняет
  фактически разрешённый local/shared origin.

## Impact

Будущий diff: `usw/flows/review-walkthrough/FLOW.md`,
`openspec/specs/local-custom-flows/spec.md`, адресные тесты и
`usw/backlog/AUD-I17.md`. Состав и порядок freeze — в leaf task.
Установленные skills и API runner не изменяются; новых зависимостей нет.
