# Proposal

## Why

Три проектные инструкции требуют запуска behavior evaluation при любой правке `SKILL.md`. Действующая [спецификация](/Users/leonidkim/Documents/projects/usw/openspec/specs/flow-behavior-evaluation/spec.md) определяет отдельный opt-in запуск, который может вызвать настроенную внешнюю команду. Расхождение обнаружено при [аудите инструкций](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-26/primary-instruction-audit-b036a59/controller-cross-rules.md).

## What Changes

- Согласовать три производные инструкции с действующим контрактом. После правки навыка выполняются относящиеся к нему детерминированные проверки. Behavior evaluation запускается по отдельному осознанному выбору при выполнении условий действующей спецификации.
- Описать порядок выбора проверки в Testing and Quality, а из инженерного контекста и правил OpenSpec ссылаться на него. Детерминированная проверка и необходимые нативные проверки сохраняют свои условия приёмки.

## Scope

`openspec/context/04-engineering-standards.md`, `openspec/context/06-testing-and-quality.md` и правило для артефакта tasks в `openspec/config.yaml`.

## Non-goals

Правка спецификации, инструкций навыков, harness, eval-сценариев, runner, CI, installer и действующих критериев приёмки. Запуск behavior evaluation и обращение к модели по CLI или API в работу не входят.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

Нет. Действующие требования `flow-behavior-evaluation` сохраняются, изменение согласует производную документацию. Опускание delta объявлено в `.openspec.yaml`.

## Impact

Авторы изменений получают одинаковое правило выбора проверок из трёх существующих инструкций. Интерфейсы, зависимости и установка сохраняются.
