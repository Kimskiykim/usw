# Task 2.2: Согласованные профиль и руководство

Artifact model: v1

## Result
Документы предлагают один будущий профиль с приёмкой по риску и честными gates.

## Scope
docs/work-delivery-flows.md; next-run profile; process/guardrails/role designs;
принятые ретро и canonical goal из основного дерева без изменения их содержания.

## Non-scope
Запуск цели, изменение моделей/effort, новая политика удаления журналов.

## References
- [Proposal](../../proposal.md), [design](../../design.md), [delta](../../specs/work-delivery-flows/spec.md).
- docs/goals/usw-improvement-next.md; docs/retrospectives/2026-11-11-usw-improvement.md.

## Dependencies
Порядок bootstrap/self-update и риск-приёмки по 2.1.

## Definition of done
Ссылки существуют, профиль ссылается на актуальную цель; модели/финальные
критерии сохранены. Архивный runtime не предлагается как live validator;
полная нормативная проверка отличена от hash helper. Команда не запущена.

## Verification
Сопоставить профиль, таблицу этапов, руководство и guardrails с 2.1 и canonical
goal: низкий риск — автор/независимый получатель; обязательные риск-gates и
финальный критик сохранены. Проверить локальные ссылки, LF, отсутствие пробелов
на концах строк; перенесённые goal/retro должны побайтово совпасть с primary.

## Contract revision
`work-flows-2.2-r1`. Контракт введён при ремонте, без backfill.

## Milestone log
| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| R1 | Reopen после ревью | work-flows-2.2-r1 | pending final source | Проверка ещё не выполнена | ../../verification.md |
| D1 | Завершены текущие local checks | work-flows-2.2-r1 | usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736 | Development готов; Testing/Delivery отдельно | development-evidence.md#work-flows-2.2-development-r1 |
