# Proposal

## Why

Тест opsx фиксирует prose «всех компонентов» для gate-7.1/7.2. Равнозначное
«каждого компонента» ломает guard при сохранении стабильных токенов.
Существующий extra-component сценарий покрывает только 7.1; подробные
основания и порядок устранения разрыва — [design](design.md).

## What Changes

- Сначала покрывается недостающий gate-7.2 по всем реальным glob-выходам,
  затем удаляется только phrase assertion.
- Полный DoD, порядок gates и проверка — [leaf 1.1](tasks/1.1-cover-before-remove/task.md).

## Scope

Один guard в `tests/test_flow_scenarios.py`, адресный feasibility-сценарий
и сохранение существующего 7.1-покрытия.

## Non-goals

Production `opsx-intent2spec` не переписывать; не сокращать gate или охват,
не менять навыки/установку, eval harness, полномочия или весь набор тестов.
Структурный остаток AUD-I17 остаётся открытым. Сейчас planning, не apply.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

Нет: исправляются производные проверки действующих `normative-text-structure`
и `intent-to-spec-planning`; `skip_specs: true`, delta/main spec не нужны.
Требования и четыре приёмочных сценария трассируются в leaf task.

## Impact

Будущий diff: тест и отдельный fixture `intent-feasibility-extra-component`
с использованием образца существующего `intent-schema-extra-component`.
Никаких изменений production FLOW или закрытия всей AUD-I17.
