# Task 3.1: Проверенный кандидат и фактические записи

Artifact model: v1

## Result
Текущая редакция имеет воспроизводимые local checks и раздельную приёмку.

## Scope
Артефакты этого OpenSpec change, role-owned evidence и reviewer-owned receipts.

## Non-scope
Merge/push, архивация change, модельные CLI/API проверки, поведенческий pilot.

## References
- [Proposal](../../proposal.md), [design](../../design.md), [delta](../../specs/work-delivery-flows/spec.md).
- Норматив: openspec/specs/execution-artifacts/spec.md.

## Dependencies
Конечные product/artifact bytes 1.1, 2.1 и 2.2 перед финальной verification.

## Definition of done
Scoped OpenSpec validate и полный unittest успешны. Source identity рассчитан
по полному product manifest нормы; excluded flow bytes имеют отдельные hashes.
Development записывает лишь выполненные проверки; исторический отчёт сохранён.
Coding checkbox не выдаётся за Testing или Delivery.

## Verification
`openspec validate add-human-and-autonomous-work-flows --strict` — valid.
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v` — все тесты OK.
Вычислить canonical source digest по execution-artifacts и проверить, что
изменение исключённого workflow evidence не меняет его. Проверить обязательные
sections/ID/revision/evidence текущей модели вручную по нормативу; архивный
regex validator не использовать. Независимый получатель проверяет отдельно.

## Contract revision
`work-flows-3.1-r1`. Контракт введён при ремонте, без backfill.

## Milestone log
| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| R1 | Reopen после ревью | work-flows-3.1-r1 | pending final source | Проверка ещё не выполнена | ../../verification.md |
| D1 | Завершены текущие local checks | work-flows-3.1-r1 | usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736 | Development готов; Testing/Delivery отдельно | development-evidence.md#work-flows-3.1-development-r1 |
