# Task 1.1: Сохранить origin команды продолжения review-walkthrough

## Artifact model

- `v1`

## Result

При передаче реализации команда продолжения выбирает origin текущего
разрешённого `review-walkthrough` и сохраняет ревью и slug.

## Scope

- Шаг 4 `usw/flows/review-walkthrough/FLOW.md`.
- Delta этого change и его синхронизация в
  `openspec/specs/local-custom-flows/spec.md` до финального freeze.
- Адресный stable-token тест в `tests/test_flow_scenarios.py`.
- `usw/backlog/AUD-I17.md`: ссылка на выбранную часть change с сохранением
  открытых остальных частей. Индекс меняется только если требуется отразить
  фактическое изменение карточки, без закрытия всей AUD-I17.

## Non-scope

- Всё перечисленное в Non-goals proposal; runner и `SKILL.md` не меняются.
- Чужие local flow и установка; host fixture в `usw.yaml` не поставляется.
- HANDOFF, handoffs, operations, candidates, init/show/resume и внешние действия.
- Принятие результата, commit, push и archive не являются Development completion.

## References

- Proposal: `../../proposal.md`
- Design: `../../design.md`
- Specification delta: `../../specs/local-custom-flows/spec.md`
- Действующие `local-custom-flows`, `text-flow-execution`, `execution-artifacts`.

## Dependencies

- Отдельное поручение apply после независимого рассмотрения этого плана.
- До реализации назначить writer и независимого принимающего. Риск локальный:
  меняется текст команды, не механизм разрешения, установки или полномочий;
  достаточно Development и одного независимого принимающего, если scope не вырос.
- Владелец будущего freeze восстанавливает/исключает host fixture из поставки
  до финальных проверок. Точные before bytes сохранены в controller-bootstrap.
  Переход на `handoff: true` не разрешает запуск USW без соблюдения native gates.

## Definition of done

1. Шаг 4 явно задаёт `flow_origin: local` → `--local` и
   `flow_origin: shared` → `--shared`, сохраняя вход ревью и slug.
   Источник — текущий invocation; повторный lookup и вывод origin из ревью,
   пути или прежнего selector не используются. Неоднозначность передаётся
   существующему `decision_required`, без придуманного default.
2. Сохранены непосредственные HUMAN-решения, append-only журнал,
   границы реализации и завершение текущего вызова. Общий пример «Запуск»
   остаётся корректным; команда не обещает same-operation Resume.
3. Адресный stable-token тест проверяет обе ветки origin, привязку к
   `flow_origin` и отсутствие безусловного `--shared` в шаге 4; он не парсит
   и не исполняет Markdown как runtime. Контрактные selectors сохранены.
4. До финального source/artifact freeze собраны flow, тест, main spec и
   известная правка карточки. Карточка лишь связывает origin-часть с change
   и называет открытый остаток; будущие вердикты не записаны как факты.
5. V1 успешна для конечных source и exact artifact identities. Development
   evidence создано по действующему `execution-artifacts`, без вымышленных
   receipts; только после этого checkbox 1.1 может стать выполненным.

## Verification

### V1 — Development

- Run: `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v`
- Expect: новый адресный тест проходит на правке шага 4 и выявляет прежнюю
  безусловную команду; существующие проверки файла проходят.
- Run: `python3 -m unittest discover -s tests -v`
- Expect: все детерминированные проверки успешны на конечном кандидате.
- Run: `openspec validate preserve-review-walkthrough-origin --strict`
- Expect: change проходит строгую валидацию.
- Сохранить exact команды/exit codes, source manifest с действующими roots,
  raw identities проверенных flow и артефактов и contract revision в
  `development-evidence.md`. Для task отдельно указывать normalized contract
  identity по `execution-artifacts`, не называть её raw hash всего файла.
- Проверить diff: fixture отсутствует в поставляемом составе, карточка
  AUD-I17 остаётся открытой. `SKILL.md` не менялся: behavior evals не требуются;
  отдельные тестовые LLM CLI/API обращения запрещены целью.

### V2 — независимая приёмка после Development

Независимый принимающий выводит ожидания из delta до чтения реализации и
сверяет четыре сценария: явный local (включая `-l`), local-first при двух
одноимённых flow, явный shared при local shadow, неявный shared с появившейся
позднее local копией. Для каждого selector должен следовать уже разрешённому
origin, а исходные ревью и slug — сохраниться. Текст ревью `--shared` не
переопределяет local context.

Проверка текста и детерминированного resolver подтверждает контракт и выбор
origin, но не выдаётся за наблюдение исполнения моделью. Для фактического
исполнения использовать обычный разбор реального ревью обновлённым flow через
неизменённый установленный runner, с сохранением вызова, ответа и exact
`FLOW.md` identity; переустановка для проектного flow не требуется.
Обязательное наблюдение изменённой ветки — локальный invocation, дошедший
до команды с `--local`; shared-ветку независимо сверить с delta и текстом.
Реальный пользователь должен явно принять находку и пожелать немедленную
реализацию для достижения шага 4. До такого ответа — `decision_required`;
ни тестировщик, ни координатор не подменяют человека. При отсутствии этого
наблюдения указать runtime как непроверенный и не оформлять полную приёмку.
Реализацию находки по выданной команде не запускать.

Факты независимой проверки сохраняются отдельно в `testing-evidence.md`
и применимом receipt. Сопоставить source и raw artifact identities с
кандидатом; при изменении переиспользовать только сопоставимые наблюдения,
для повторов назвать конкретную причину. При расширении scope или конфликте
норм вернуть задачу аналитику/человеку до изменений полномочий.

## Contract revision

- `c1`

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
|---|---|---|---|---|---|
| 1 | task created | `c1` | pending apply candidate | pending | `../../design.md` |
| 2 | Development V1 | `c1` | `usw-source-v1:1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741` | local checks passed; V2 pending | `development-evidence.md` |
| 3 | host base refresh; Development V1 повторён | `c1` | `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` | local checks passed; независимая оценка V2 актуальности ожидается | `development-evidence.md` |
