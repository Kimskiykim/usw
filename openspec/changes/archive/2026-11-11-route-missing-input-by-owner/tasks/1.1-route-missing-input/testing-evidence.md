# Testing evidence: 1.1-route-missing-input

Writer authority: Testing only.

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| test-i13-convergence-v2 | `i13-input-c1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Свежая независимая обычная задача через установленный create-flow: фактическое чтение каталога и input-preflight, `prepare-write`, preview и сопоставление с V2 | PASS: `decision_required` одним списком для человеческих входов; `blocked` с причиной и полным списком при недоступности CI; полнота позволяет продолжить; обычный Markdown до side effect | none | 2026-11-10T22:40:50.546309+00:00 |
| test-i13-convergence-identity | `i13-input-c1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Source manifest, raw identities, четыре использованных source/installed файла и before/after snapshot рабочей папки | PASS: 558 записей manifest; 4/4 hash совпадают; 916 файловых записей snapshot совпадают | none | 2026-11-10T22:40:50.546309+00:00 |

## Доказательства и границы

Сначала получен обычный запрос без авторского алгоритма и ожидаемых статусов, сохранены [собственные ожидания](../../../../../.usw/state/i13-convergence-testing/expectations.md), затем прочитаны установленный каталог и явно запрошенный рецепт, выполнен `prepare-write` и сохранён [фактический ответ](../../../../../.usw/state/i13-convergence-testing/response.md). Только после ответа прочитаны V2, delta и Development evidence. [Журнал calls](../../../../../.usw/state/i13-convergence-testing/calls.log), [ответ prepare-write](../../../../../.usw/state/i13-convergence-testing/prepare-write.json), [полная оценка](../../../../../.usw/state/i13-convergence-testing/assessment.md).

[Четыре hashes source/installed](../../../../../.usw/state/i13-convergence-testing/freshness.json) совпали; host record сообщает install exit 0 и 83/83, но Testing не проверял все 83 независимо. Отдельно после preview прочитан и сверен [Run guidance](../../../../../.usw/state/i13-convergence-testing/runtime-guidance-hash.json). [До](../../../../../.usw/state/i13-convergence-testing/before.json), [после](../../../../../.usw/state/i13-convergence-testing/after.json) и [сравнение](../../../../../.usw/state/i13-convergence-testing/snapshot-comparison.json) подтверждают совпадение 916 файловых записей вне служебной области; пустые каталоги и метаданные не охвачены. Запись flow и публикация не вызывались.

[Manifest](../../../../../.usw/state/i13-convergence-testing/current-source.manifest), [таблица raw identities](../../../../../.usw/state/i13-convergence-testing/artifact-identities.json), [provenance копирования](../../../../../.usw/state/i13-convergence-testing/copy-provenance.json). Development entry `dev-i13-convergence-v1` относится к той же revision/source; просмотрены сохранённые логи, а не повторены suite. Проверка ограничена одним preview; runtime-публикация, все модели и широкая process acceptance не проверялись. Findings: none в этом scope.
