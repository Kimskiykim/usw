# Proposal

## Why

На HEAD `bac4ea711752c7564b09333055d0df3bcf7eabec` адресный тест
`test_scoped_review_fix_has_stable_contract_structure` проходит, но
равнозначное изменение «scope, input и» на «scope и input, а также» в FLOW
роняет его на строке 41. W1 из Verify подтверждает дефект тестового wording;
действующая норма `normative-text-structure` уже запрещает такие assertions.

## What Changes

- Заменить только подтверждённые phrase assertions :41–42 и положительное
  «до чтения содержимого» :38 в `tests/test_flow_scenarios.py` проверками
  существующих устойчивых anchors и структуры шагов 1–2.
- Сохранить карту invariant → scenario → фактическое свидетельство, проверку
  равнозначной переформулировки и отрицательный контроль удаления anchor.
- Оставить ненаблюдавшиеся модельные ветви names-only и отказа от широкого
  content search явным остатком, без удаления остальных assertions этой задачей.

## Scope

Одна адресная проверка `tests/test_flow_scenarios.py` и её Development/Testing
evidence. Наблюдаемый результат: эквивалентный поддержанный wording не ломает
контрактный тест, а потеря обязательной структуры обнаруживается.

## Non-goals

Изменение FLOW, main specs, skills, прав чтения/записи, отрицательных scenarios,
карточки AUD-E05 целиком, W2, runtime, новые fixtures/native/behavior evals,
установка, commit, archive и Delivery. Не выдавать structure за доказательство
модельного поведения.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

Нет. `skip_specs: true`: исправляется производная tooling-проверка существующей
нормы `normative-text-structure`, поведение продукта и требования не меняются.

## Impact

Только адресные deterministic tests; зависимости и публичные интерфейсы прежние.
G1 — следующий отдельный gate; готовый план не разрешает apply или поставку.
