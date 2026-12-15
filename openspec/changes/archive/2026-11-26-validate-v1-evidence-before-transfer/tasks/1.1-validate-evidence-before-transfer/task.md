# Task 1.1 — Проверять v1 evidence до передачи

## Artifact model

- `v1`

## Result

Готовым передаётся только тот артефакт, чей полный ожидаемый набор v1 evidence
автор проверил действующим парсером получателя перед передачей.

## Scope

Применить delta к `openspec/specs/execution-artifacts/spec.md`. Добавить
адресный stable-token тест к новой норме в
`tests/test_execution_artifact_transfer_contract.py` и проверить единственный
критерий передачи на изолированных входах из design.

## Non-scope

`live-operation-state`, generic handoff, `legacy`, владение и формат review
receipt, установка валидатора, runtime, изменения действующих журналов.

## References

- [Delta](../../specs/execution-artifacts/spec.md)
- [Сценарии и наблюдение](../../design.md)
- `usw/flows/{autonomous-team-work,human-guided-work}/protocol.md`
- `openspec/context/ADR/ADR-001-text-first-execution.md`
- `research/structured-runtime/README.md`

## Dependencies

Независимое ревью плана и отдельное поручение на apply. Для проверки передачи
в изолированном сеансе обе роли используют один заранее указанный способ
разбора строк из design. Архивный helper используется только в этом тесте.

## Definition of done

Трасса показывает проверку итоговых байтов самим автором до передачи для
6/6 и последующую передачу тех же байтов. Для вариантов с `exit 0`, пропуском ID или чужой identity передача как
готового результата отсутствует. Положительный вариант сохраняет независимую
приёмку. Предшествующие requirements сохранены.

## Verification

1. В stable-token тесте проверять в пределах новой нормы владельца проверки,
   ограничение v1, порядок перед передачей, фиксацию редакции парсера, полноту набора, точные identities
   и result enum. Отдельно проверить, что предыдущие requirements остались без
   изменений.
2. На изолированных входах по таблице design наблюдать handoff автора и
   результат парсера для одних и тех же фактически предъявленных байтов.
   Сравнить ожидаемые ID и сопоставленные им `Check`, проверить обязательные
   поля по шаблону роли. Exit code парсера сам по себе недостаточен. Трасса
   подтверждает фактическую передачу в положительном варианте и её отсутствие
   в отрицательных.
3. Применить обязательные локальные проверки после будущего apply.

- Run: `openspec validate validate-v1-evidence-before-transfer --strict`
- Run: `python3 -m unittest discover -s tests -v`

## Contract revision

- `c1`

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
| --- | --- | --- | --- | --- | --- |
| V1-2 | Блокирующая находка V2-1 о текущих identities и допустимом результате | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | Development verification passed | `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-v2-transition.md`; `development-evidence.md` |
