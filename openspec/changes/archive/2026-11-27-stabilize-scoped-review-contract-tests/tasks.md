# Tasks

## 1. Устойчивая адресная проверка

- [x] 1.1 [Убрать только подтверждённые phrase assertions review-fix-and-backlog, сохранив существующие anchors и остальные проверки](tasks/1.1-stable-review-check/task.md)

Proof: адресный baseline и эквивалентная переформулировка, отрицательный
structural контроль, полный deterministic suite, неизменные SHA FLOW/spec/raw
и current Development/независимое Testing evidence на актуальном Source.

## Workflow follow-up

- Независимый G1 плана до отдельного решения об apply.
- После реализации и независимой приёмки — штатный Verify на точном кандидате.
- После нужных отдельных решений — штатный локальный archive с CLI 1.14.1 и `--skip-specs`, без повторной sync; затем независимая приёмка exact архива, сохранности байтов и прямых ссылок.
- Перед поставкой конечного дерева — полный `openspec validate --all --strict` закреплённым CI CLI 1.6.0; scoped active strict 1.14.1 его не заменяет. При ошибке archive или конечного CI — остановка, без успешной поставки.
