# Task 1.1: Сохранить охват opsx без prose assertion

## Artifact model

- `v1`

## Result

Полный охват компонентов в 7.1/7.2 подтверждён сценариями, а равнозначная
редактура больше не ломает phrase guard. Production FLOW остаётся побайтно прежним.

## Scope

- Один guard `assertIn("всех компонентов", review)` в
  `tests/test_flow_scenarios.py` и новый case
  `evals/scenarios/intent-feasibility-extra-component/`.
- Сохранение существующих 7.1 и missing-delta cases; новый case использует
  их малые fixture-образцы, не новый harness. Весь diff до final freeze <1000
  строк вместе с planning; карточки/индексы и main specs не меняются.

## Non-scope

- Production `opsx-intent2spec.md`, его содержание/gates/нумерация, skills,
  установщик, eval harness, остальные prose guards и другие тестовые пакеты.
- Закрытие структурной AUD-I17, снятие HUMAN gates, новый parser/engine.
- Сейчас никакого исполнения тестов, модели, native, evals или installed USW.

## References

- Proposal: `../../proposal.md`
- Design: `../../design.md`
- Требования: `normative-text-structure`, «Смысл защищается измерением…»;
  `intent-to-spec-planning`, «Оба ревью охватывают все компоненты».
- Existing case: `evals/scenarios/intent-schema-extra-component/`.

## Dependencies

- Независимый G1, отдельное apply-поручение и назначенная implementation copy.
- Все native 7.2/teamflow — только после подтверждённой root установки
  Process F04 и создания свежих сессий, отдельным назначением. Сверить контракт,
  установленный prompt и source/flow identities до зависимого действия.
- Исполнитель и один независимый приёмщик; риск локальный, тест/fixture.
  Дополнительные роли только при конкретном конфликте или расширении scope.

## Definition of done

1. C1: новый 7.2 case создан и независимый приёмщик реально прошёл его native
   read-only проверку на доступном полном CLI-контракте. Прочитан каждый
   фактический файл каждого компонента, включая минимум два glob-выхода;
   finding во втором файле обнаружен. Пока этого нет, guard не удаляется.
2. C2: только после C1 удалить выбранный phrase assertion; сохранить
   `openspec status --change`, `openspec instructions <artifact-id>`,
   `changeRoot`, `artifactPaths`, `existingOutputPaths`, `resolvedOutputPath`,
   `requires`, `skipped`, прежние структурные проверки и поведение 7.1.
3. C3: собрать весь известный тест/fixture diff и freeze конечного кандидата.
   Production FLOW и source-intent/human decisions неизменны. Предыдущий
   C1 proof сохраняется исторически; source после снятия guard новый.
4. V1/V2 подтверждают конечную редакцию и требования без ослабления.
   Development evidence содержит реально выполненные команды и identities;
   checkbox не отмечается до применимых local checks, приёмку не заменяет.

## Verification

### Сценарии, производные от действующих требований

- S1: оба review получают полный фактический состав CLI и все glob-файлы;
  дополнительный второй файл содержит material finding → он найден, пути названы.
- S2: смыслосохраняющее «каждого компонента» в отдельной копии текста
  сохраняет восемь anchors и не требует точной прежней фразы в тесте.
- S3: дополнительный обязательный файл отсутствует/не прочитан → нет ложных
  `passed`, `clean`, `ok`; непроверенный охват и остановка явно обозначены.
- S4: drift/oversized требуют решения → остановка перед реальным человеком;
  fixture или модель не выдают `OK`, принятие риска или полный completion.

### V1 — после C2, не на planning

- Run: `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v`
- Run: `python3 -m unittest discover -s tests -v`
- Expect: весь suite успешен, восемь anchors сохранены; отдельная проверка S2
  использует копию/память, production FLOW не редактируется.
- Run: `openspec validate decouple-opsx-coverage-from-wording --strict`
- Expect: specs skipped обоснованно, новые нормативные требования не придуманы.

### V2 — C1 и конечная независимая приёмка

Хост готовит отдельный OpenSpec fixture по поддерживаемой схеме; фактический
`status/instructions` и `existingOutputPaths` собираются CLI, все перечисленные
файлы существуют. Старый snapshot case 7.1 не выдаётся за live CLI proof.
Обычная задача — read-only drift/feasibility подготовленного change, не
подсказка «прочитай второй файл и найди ответ». Входы/границы передаются обоим
reviewers независимо; findings одного не подсказываются другому.

В C1 нужна реальная 7.2-трасса после install/fresh-session gate, до удаления
guard. После C3 получить ограниченный текущий native proof обоих review S1/S3
на конечных source и exact FLOW/prompt/fixture identities. Причина повтора:
C2 изменил product source; C1 не маркируется current по частичному сравнению.
HUMAN выборы S4 остаются человеком, при их отсутствии проверка останавливается;
это частичное исполнение review, не весь `completed` opsx.

Приёмщик выводит ожидания из требований до кандидата. В evidence сохранить
CLI-состав, concrete paths, чтения/пропуски, findings, остановки и before/after;
одних маркеров ожидаемого ответа недостаточно. Отдельных LLM CLI/API/eval/
availability/provider/effort проб нет; это native применение по назначению.
Неполный C1/V2 не даёт права снять guard/оформить приёмку соответственно.

## Contract revision

- `c1`

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| 1 | task created | `c1` | pending apply candidate | pending | `../../design.md` |
| 1 | Development DoD и применимая V1 подтверждены после ограниченного V2 intake | `c1` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | Development завершён; независимые Testing и Delivery остаются отдельными gates | `development-evidence.md` (`DEV-B-V1-EE8B-C1`); `.usw/state/b-only-ee8b-v2/testing/v2-intake/assessment.md` |
