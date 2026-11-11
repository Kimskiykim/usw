# Proposal

## Why

Рецепт `input-preflight` безусловно предлагает `decision_required` для любого
отсутствующего входа, хотя `usw-run-flow` отличает внешний `blocked` от ответа
человека. Уточнение устранит статический конфликт открытого подпункта
[AUD-I13](../../../usw/backlog/AUD-I13.md).

## What Changes

- Рецепт различает недостающий ответ человека и внешнее препятствие.
- Проверка всех входов остаётся до первого side effect; недостающее
  сообщается вместе, без последовательного запроса по одному пункту.
- Обычная задача авторства flow проверяет использование обновлённого ресурса;
  полный контракт — [task 1.1](tasks/1.1-route-missing-input/task.md).

## Scope

`references/recipes/input-preflight.md`, его нормативный контракт и узкие
проверки. В AUD-I13 добавляется история только этого подпункта.

## Non-goals

Другие рецепты, runtime/status format, policy разрешений, повторный approval,
polling, автоматическое продолжение, модельные CLI/API probes. Вся AUD-I13
не закрывается: external-action-approval остаётся открытым, wait-результат
сохраняется. На этом этапе создаётся только план.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `guided-flow-authoring`: guidance сбора входов различает причину остановки.

## Impact

Меняется один устанавливаемый resource; `SKILL.md`, каталог и Python не
меняются. Обоснование решения и профиль приёмки — [design](design.md).
