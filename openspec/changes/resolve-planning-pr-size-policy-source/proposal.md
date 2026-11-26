# Источник правила размера PR в ревью 7.2

## Why

`opsx-intent2spec` называет GIGACODE.md источником правила размера PR. В USW правило одного PR и естественных границ опубликовано в Engineering Standards. GIGACODE.md задаёт отдельное согласие пользователя на объём фактической реализации около 1000+ строк. В S1 и S4 оценка размера учитывала этот порог. Влияние на итоговый вердикт не установлено. [Протокол сверки](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-26/primary-instruction-audit-b036a59/controller-cross-rules.md).

## What Changes

В 7.2 проверяющий указывает фактический источник оценки одного PR и естественных границ текущего change. Согласие на большой объём применяется к действию реализации по собственному контракту.

## Scope

Источник оценки размера в `usw/flows/opsx-intent2spec.md`, спецификация `intent-to-spec-planning` и независимая проверка основания вердикта.

## Non-goals

Изменение порога согласия, расчёт строк из документов планирования, изменение веток 7.1, feasibility, `oversized` или отдельного HUMAN перед apply.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `intent-to-spec-planning` — проверяемый источник проектного правила размера PR.

## Impact

Одна локальная правка planning flow. Источник зависит от правил текущего проекта.
