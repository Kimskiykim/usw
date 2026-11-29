# Proposal

## Why

В текущем `review-fix-and-backlog` шаг 1 разрешает читать только пути из
`Scope`, хотя проверка файла может требовать связанный код, требования или
тесты вне области разрешённых исправлений. Статический контрпример и текущие
основания части [AUD-I17](../../../usw/backlog/AUD-I17.md) — в
[design](design.md).

## What Changes

- Область исправлений отделяется от чтения необходимых связанных
  доказательств при ревью, включая независимых reviewers.
- Прежние пользовательские ограничения чтения и границы записи сохраняются.
- Полный DoD и Verification — в [leaf task](tasks/1.1-linked-evidence/task.md).

## Scope

Только evidence-read `review-fix-and-backlog`: его вход, подготовка и передача
read-only ревью; соответствующий нормативный контракт, адресные проверки и
связь этой части AUD-I17 с change.

## Non-goals

Полное переустройство review, новый отчётный контракт, permission registry,
машинный контроль flow, расширение прав инструментов или записей. Не менять
runner, установленный пакет, commit/push, лимиты и классификацию flow.
Origin `review-walkthrough` уже поставлен; его change и evidence не меняются.
Структура `opsx-intent2spec`, остальные находки и закрытие всей AUD-I17 не входят
в change. Сейчас разрешён только planning; apply требует отдельного поручения.

## Capabilities

### New Capabilities

- `scoped-review-fix`: граница между связанным чтением для проверки и
  разрешёнными исправлениями в `review-fix-and-backlog`.

### Modified Capabilities

Нет. Обоснование выбора capability — в design.

## Impact

Планируемая реализация затрагивает `usw/flows/review-fix-and-backlog.md`,
`openspec/specs/scoped-review-fix/spec.md`, `tests/test_flow_scenarios.py` и
частичную связь в `usw/backlog/AUD-I17.md`; индекс — только при необходимости.
Полный известный состав собирается до финального freeze по leaf task.
