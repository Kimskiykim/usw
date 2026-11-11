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
| D2 | Новый product source после добавления мандата | work-flows-1.1-r1 | usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec | Актуальные local checks Development выполнены; Testing/Delivery отдельно | development-evidence.md#work-flows-1.1-development-r2 |
| D3 | Синхронизация принятой delta и canonical ссылки; новый product source | work-flows-1.1-r1 | usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7 | Development local checks выполнены; Testing/Critic/Delivery отдельно | development-evidence.md#work-flows-1.1-development-r3 |
| D4 | Объединённый кандидат: актуальные local checks | work-flows-1.1-r1 | usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2 | Development local checks выполнены; независимые gates отдельно | development-evidence.md#work-flows-1.1-development-r4 |
