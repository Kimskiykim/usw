# Task 1.1: Устойчивая адресная проверка review-fix-and-backlog

## Artifact model

- `v1`

## Contract revision

- `c2`

## Result

Равнозначный wording поддержанных частей FLOW не ломает адресный deterministic
тест; удаление конкретного обязательного anchor этот тест обнаруживает.

## Scope

Только `TextFlowContractTests.test_scoped_review_fix_has_stable_contract_structure`
в `tests/test_flow_scenarios.py`: заменить assertions двух фраз :41–42 и только
«до чтения содержимого» из списка :38 базового HEAD `bac4ea7`.
Текущие артефакты Development/Testing этой задачи — append-only при исполнении.

## Non-scope

Остальные phrase assertions, FLOW, spec, skills, raw/fixtures, отрицательные
scenarios, W2 и вся карточка AUD-E05; новый native/eval, модельный runner,
установка, полномочия, commit/push/archive. Не закреплять новую русскую прозу
или вводить markers в FLOW ради теста.

## References

- `../../proposal.md`, `../../design.md` — предмет и карта evidence.
- `../../../../specs/normative-text-structure/spec.md` — действующая норма.
- `../../../../specs/scoped-review-fix/spec.md` — пять сохраняемых scenarios.
- `usw/backlog/AUD-E05.md` — частный вклад, не закрытие всей карточки.

## Dependencies

Отдельные G1 и решение об apply. Объём один локальный test, без новых продуктовых
правил; PR Size Rule соблюдается. Один Development writer, отдельный независимый
Testing. Смена Source требует новых current evidence, но не нового model run.

## Definition of done

1. Сохранены команды, UTC, exit и SHA исходного адресного baseline на точных
   байтах. Сохранённый red baseline W1 (`baseline_exit:0`, `reworded_exit:1`)
   адресован и отделён от новых исполнений. После правки адресный тест проходит
   на неизменном FLOW и на эквивалентной замене «scope, input и» →
   «scope и input, а также». Положительное «до чтения» допускает равнозначный
   wording без потери смысла. Временные локальные изменения не остаются в diff.
2. Сохраняются существующие `Scope`/`Input`, Reviewer A/B и структура шагов 1–2,
   применимые path/status anchors. Адресный отрицательный deterministic контроль
   удаляет один конкретный обязательный structural anchor, и адресный тест
   падает именно из-за его отсутствия. Это не тест выбора модели.
3. Нет новых phrase assertions или semantic parser. Удаление утверждений строго
   соответствует трём выбранным фразам; остальные проверки и пять scenarios
   сохранены. Карта design подтверждает для каждой удалённой фразы существующий
   scenario и точный объём реально выполненного наблюдения.
4. `usw/flows/review-fix-and-backlog.md`, main `scoped-review-fix` и
   `normative-text-structure`, прежняя delta и первичные raw сохраняются побайтно.
   Зафиксированы до/после SHA и отсутствие расширения scope; нет продуктовой
   spec delta (`skip_specs: true`). Полный deterministic suite проходит на
   точном текущем Source с явно пустым `USW_EVAL_RUNNER`, stdout/stderr/exit.
5. Current Development и независимое Testing evidence содержат точные UTC,
   команды/exit, base/revision c2, актуальный canonical Source и SHA артефактов;
   перечитаны, проверены применимая схема, IDs/Checks и полнота результата.
   Исторические свидетельства сохраняют собственный Source. Для переиспользования
   ограниченного native observations явно сравниваются точные FLOW/read-set;
   current Source не выдаётся за Source исторического model run.
6. В Testing отдельно остаются `not observed`: модельный names-only discovery,
   отказ от широкого content-search до вызова, повторный review и иные
   ненаблюдавшиеся отрицательные ветви. Детерминированный negative control
   filtered stdout доказывает техническую ловушку, а не эти действия модели.
   Следующий естественный вход и критерии его evidence заданы design; новое
   искусственное наблюдение не является условием этой локальной задачи.

## Verification

### V1

Обязательные pre-checkbox проверки после отдельного apply; команды ниже
плановые, этой постановкой не исполнены. CLI active scoped strict — 1.14.1,
по указанному абсолютному пути; при несовпадении версии вернуть blocker.

- Run: `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -k test_scoped_review_fix_has_stable_contract_structure -v`
- Run: `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -v`
- Run: `/Users/leonidkim/.nvm/versions/node/v24.14.0/bin/openspec validate stabilize-scoped-review-contract-tests --strict --no-interactive --json`
- Run: `git diff --check`

Ожидаемые Development ID → Check (до публикации evidence):

- `W1-C2-V1-ADDRESS` → `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -k test_scoped_review_fix_has_stable_contract_structure -v`
- `W1-C2-V1-SUITE` → `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -v`
- `W1-C2-V1-STRICT` → `/Users/leonidkim/.nvm/versions/node/v24.14.0/bin/openspec validate stabilize-scoped-review-contract-tests --strict --no-interactive --json`
- `W1-C2-V1-DIFF` → `git diff --check`

`Check` current c2 Development строки совпадает побайтно с соответствующей
командой `Run`, `Result` — только по реально исполненному результату. Сохранить
UTC, argv, stdout/stderr/exit, manifest, patch SHA и актуальный canonical Source;
затем проверить схему/полноту current evidence и перечитать точные bytes.

Адресный Run применяется к baseline и эквивалентным временным переформулировкам
из DoD; для :38 точная подстановка «До чтения содержимого» → «Перед чтением
содержимого». Отрицательный structural контроль удаляет существующий
`Reviewer B` только в шаге 2: сохранить точную временную редакцию, stdout/exit
и падение адресного теста именно из-за отсутствия этого anchor. Ожидаемое падение
не маркировать как неудачу продукта или подделанный passed Run: raw контроля
и его оценка хранятся отдельно от обязательного успешного baseline/current Run.
Все временные подстановки восстановить до final source freeze.


### V2 / Граница поведения

Новых native запусков эта tooling-задача не требует. Поддержанное ограниченное
историческое наблюдение Main/A/B и равных входов сверить с неизменными байтами
FLOW/read-set; неподдержанные ветви не принимать за PASS. Если сравнение выявит
дрейф применимых байтов — вернуть конкретный blocker, не воспроизводить сценарий
или имитировать поведение ради завершения.

### Proof of completion

Current Development evidence, независимый Testing readback и точные логи V1
на одном актуальном canonical Source, с раздельным historical provenance.
Checkbox только после обязательного DoD и current c2 успешных обязательных
Run. Независимая приёмка и штатный Verify отдельны от author closure.

### После checkbox / конечное дерево

После реализации, независимой приёмки и Verify, по нужным отдельным решениям,
в изолированной копии выполнить штатный локальный
`openspec archive stabilize-scoped-review-contract-tests --skip-specs` CLI
1.14.1. Это zero-delta tooling change: повторная sync не требуется; main spec
и CI не менять. Команда здесь не выполнена и не является pre-checkbox Run.
Независимый получатель затем проверяет точный архивный diff, исходные байты,
Source/contract identities, raw-ссылки и их достижимость после переноса.
Старые raw не переписывать: сохранённые точные адреса и identities сопоставить
с постоянными адресами архива, указав недоступные буквальные временные ссылки.
После этого на конечном дереве перед поставкой обязателен полный
`openspec validate --all --strict` CLI 1.6.0 из закреплённого CI. Active scoped
strict CLI 1.14.1 — отдельный факт и не доказывает CI PASS. Ошибка archive,
приёмки его bytes/links или финального CI блокирует поставку; skip не есть PASS.

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| 1 | task created | `c1` | pending implementation source | pending G1 | `../../design.md` |
| 2 | G1-1/G1-2: exact task link, mandatory Run checks and final-tree CI route | `c2` | pending implementation source | pending new G1 | `../../design.md` |
| 3 | blocking Testing REVISE: premature checkbox and B rollout identity | `c2` | `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3` | reopened | [/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-testing-process/report.md](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-testing-process/report.md) |
