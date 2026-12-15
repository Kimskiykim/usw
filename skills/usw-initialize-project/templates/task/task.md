# Task {{task_id}}: {{title}}

## Artifact model

- `v1`

## Result

{{result}}

## Scope

- {{in_scope}}

## Non-scope

- {{out_of_scope}}

## References

- Proposal: `../../proposal.md`
- Design: `../../design.md`
- Specification delta: `../../specs/{{capability}}/spec.md`

## Dependencies

- {{dependency_or_none}}

## Definition of done

- {{done_condition}}

## Verification

- Run: `{{verification_command}}`
- Expect: {{expected_observation}}

## Contract revision

- `{{contract_revision}}`

<!--
При согласовании присвоить стабильной части контракта ревизию по правилам
проекта. При изменении требований назначить новую. Записи в Milestone log
ревизию не меняют. Для evidence брать значение выше дословно.

Source identity по execution-artifacts вычислить для проверенного состояния
всего дерева продукта. Включить все tracked файлы с учётом staged и unstaged
изменений и видимые Git untracked файлы. Исключить удалённые файлы, .git, .usw,
корни артефактов, уточнений, flow и ревью. Не использовать ID коммита.
Манифест начинается с ASCII USW-SOURCE-V1 и нулевого байта. Относительные
пути с разделителем / привести к NFC и упорядочить по байтам UTF-8.
Отклонить недопустимые пути и коллизии. Для каждого пути дописать:
uint32be(длина пути) + байты пути + тип (f, x или l для обычного файла,
исполняемого или ссылки) + uint64be(длина содержимого) + 32 байта SHA-256
содержимого. Длины в байтах. Брать исходные байты файла или цели ссылки
без перехода по ней. Результат — usw-source-v1: и SHA-256 манифеста
в нижнем шестнадцатеричном регистре. Если вычислить нельзя, назвать
препятствие и не выдавать evidence за подтверждённое.
-->

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| 1 | Задача создана | `{{contract_revision}}` | {{source_or_pending}} | pending | {{reference_or_none}} |
