# Task 2.1: Исполнимые границы двух flow

Artifact model: v1

## Result
Переносимые flow дают непротиворечивый путь первого входа, self-update и приёмки.

## Scope
Оба FLOW.md и protocol.md; источник общих ресурсов — human-guided-work.

## Non-scope
Scheduler, изменение skills, запуск команды, реальная установка и доказательство
поведения LLM в свежих сессиях. Здесь проверяется текстовый контракт.

## References
- [Proposal](../../proposal.md), [design](../../design.md), [delta](../../specs/work-delivery-flows/spec.md).
- Норматив: openspec/specs/live-operation-state/spec.md и execution-artifacts/spec.md.

## Dependencies
Контекстный helper по задаче 1.1; действующие права и native lifecycle USW.

## Definition of done
Bootstrap ограничен входными записями до guard; generic handoff не требует roles.
Старый root завершает Outcome/readback до внешней установки; свежий координатор
и исполнители проверяют установленное до приёмки/commit. Coding checkbox
принадлежит Development; gates и приёмка по риску сохраняют независимость.
Явные возвраты замысла, дефекта и нового требования имеют владельца, условие
выхода и предел повторов; автономный путь не требует общего раунда команды.

## Verification
Прочитать конечные flow/protocol и проследить сценарии: пустые основания;
изменённый интент; штатный self-update; ошибка Outcome; прерванная установка;
handoff false/true; terminal operation; изменённый flow при прежнем source ID;
низкий/высокий риск; завершение coding task до поставки; возвраты замысла,
дефекта и нового требования с правильным владельцем и лимитом. Сопоставить каждый
переход с delta и нормативными specs. Результат — локальный разбор текста,
не утверждение о выполнении живой команды. Дополнительно пакетные 7 тестов из 1.1.

## Contract revision
`work-flows-2.1-r2`. Пользователь уточнил приоритет автономного процесса и
явные циклы обратной связи до первой проверки; результатов r1 ещё не было.

## Milestone log
| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| R1 | Reopen после ревью | work-flows-2.1-r1 | pending final source | Проверка ещё не выполнена | ../../verification.md |
| R2 | Уточнены циклы обратной связи | work-flows-2.1-r2 | pending final source | Проверка ещё не выполнена | ../../design.md |
| D1 | Завершены текущие local checks | work-flows-2.1-r2 | usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736 | Development готов; Testing/Delivery отдельно | development-evidence.md#work-flows-2.1-development-r1 |
| D2 | Новый product source после добавления мандата | work-flows-2.1-r2 | usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec | Актуальные local checks Development выполнены; Testing/Delivery отдельно | development-evidence.md#work-flows-2.1-development-r2 |
| D3 | Синхронизация принятой delta и canonical ссылки; новый product source | work-flows-2.1-r2 | usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7 | Development local checks выполнены; Testing/Critic/Delivery отдельно | development-evidence.md#work-flows-2.1-development-r3 |
| D4 | Объединённый кандидат: актуальные local checks | work-flows-2.1-r2 | usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2 | Development local checks выполнены; независимые gates отдельно | development-evidence.md#work-flows-2.1-development-r4 |
