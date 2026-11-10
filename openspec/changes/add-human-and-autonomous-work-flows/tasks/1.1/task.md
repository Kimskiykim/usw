# Task 1.1: Read-only проверка контекста

Artifact model: v1

## Result
Оба пакета проверяют основания и заявленные цели записи без изменения файлов.

## Scope
Два scripts/check_context.py и существующие негативные/пакетные тесты.

## Non-scope
Новая песочница, ролевые полномочия хоста, live validator и inference probes.

## References
- [Proposal](../../proposal.md), [design](../../design.md), [delta](../../specs/work-delivery-flows/spec.md).
- Норматив: openspec/specs/execution-artifacts/spec.md.

## Dependencies
Нет; helper не изменяется ради текстовых исправлений.

## Definition of done
Stale/missing/role/scope/traversal/symlink отказы и отсутствие записи подтверждены;
копии helper идентичны, ограничения не объявлены технической изоляцией.

## Verification
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p test_work_delivery_flows.py -v`.
Ожидается 7 успешных тестов, включая негативные случаи и отдельный перенос пакетов.

## Contract revision
`work-flows-1.1-r1`. Первый явный v1 контракт создан при текущем ремонте;
историческое выполнение не получает evidence задним числом.

## Milestone log
| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| R1 | Reopen после ревью | work-flows-1.1-r1 | pending final source | Проверка ещё не выполнена | ../../verification.md |
| D1 | Завершены текущие local checks | work-flows-1.1-r1 | usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736 | Development готов; Testing/Delivery отдельно | development-evidence.md#work-flows-1.1-development-r1 |
