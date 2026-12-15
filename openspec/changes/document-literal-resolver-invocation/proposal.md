# Буквальный ввод при разрешении flow

## Why

Шаблон в `usw-run-flow` вызывает `resolve` без разделителя. Установленный resolver вернул exit 2 на двух буквальных входах `--experimental-structured` и `--origin=local` при передаче по показанному шаблону. С `--` оба сохранились дословно. [Воспроизведение](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-26/primary-instruction-audit-b036a59/controller-literal-resolver.json).

## What Changes

Инструкция Run показывает безопасный вызов с одним буквальным аргументом после `--`. Выбранный origin передаётся в управляющей части команды.

## Scope

Шаблон вызова в `skills/usw-run-flow/SKILL.md`, правило `text-flow-execution` и проверка контракта инструкции.

## Non-goals

Изменение Python CLI, набора options, порядка выбора origin, хранения или продолжения операции.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `text-flow-execution` — инструкция Run использует существующую границу буквального ввода.

## Impact

Одна правка входной инструкции. Для поставки изменённого навыка нужна штатная смена установки с независимой проверкой в свежей сессии.
