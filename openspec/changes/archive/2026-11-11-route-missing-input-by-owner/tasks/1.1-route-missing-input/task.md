# Task 1.1: Различать причину отсутствия входа

## Artifact model

- `v1`

## Result

Рецепт сбора входов помогает автору flow отличить ответ человека от внешнего
препятствия, сохраняя раннюю проверку и полный список недостающего.

## Scope

`skills/usw-create-flow/references/recipes/input-preflight.md`, узкие
stable-token/structure checks в `tests/test_package_layout.py`, sync delta
этого change в `openspec/specs/guided-flow-authoring/spec.md`, история только
input-подпункта в `usw/backlog/AUD-I13.md` и его строке `usw/BACKLOG.md`.
Известные main-spec/card/index edits включаются в изолированный конечный
кандидат до final manifest; primary обновляется только принятой интеграцией.

## Non-scope

Другие рецепты, `SKILL.md`, каталог, Python, runtime/status/permission policy,
новые retry/polling/resume, приоритет нескольких одновременных статусов.
Не закрывать и не удалять составную AUD-I13: approval остаётся открыт,
wait-история сохраняется. Global install, общий checkout/index и коммит не
входят в coding task. Model CLI/API inference/availability/effort запрещены.

## References

- [Proposal](../../proposal.md), [design](../../design.md),
  [delta](../../specs/guided-flow-authoring/spec.md).
- Источник: `usw/backlog/AUD-I13.md`; static evidence и raw resource hash — design.
- Контракты: `openspec/specs/execution-artifacts/spec.md`,
  `openspec/context/06-testing-and-quality.md` и `08-process-conventions.md`.

## Dependencies

Независимое review точных planning artifacts и отдельное поручение apply.
База `b2c26c1a4be6c8737cdf2179dcfdaf0a222aff19`; актуальные source/contract
identities проверяются перед исполнением. Чужие changes в эту копию не входят.

## Definition of done

1. Нет безусловного `decision_required` для любого отсутствующего входа.
   Пример различает доступный сейчас ответ человека и внешний blocker,
   сохраняя токены `decision_required`/`blocked`, полный список недостатков
   и проверку до первого side effect. Полнота позволяет продолжить; guidance
   не выдаёт дополнительных разрешений и не обещает автоматический retry.
2. Условие выбора рецепта и преобразование в обычную прозу по существующему
   каталогу сохранены. Узкие tests держат tokens/структуру, а не полные фразы.
   Main spec и частичный результат AUD-I13/index подготовлены до конечного
   `USW-SOURCE-V1`; будущая acceptance/Delivery в них не утверждается.
3. V1 имеет актуальное успешное Development evidence на конечных identities.
   `development-evidence.md` создаётся только Development после фактических
   checks: ID, contract, source, check, result, timestamp. Testing пишет свой
   файл отдельно после реальной проверки; placeholders не создавать.
   Изменение source/contract делает прежние v1 entries stale, обязательные
   local checks повторяются для новой редакции. Milestone append-only;
   Development checkbox не означает независимую приёмку V2.

## Verification

### V1 — Development

Добавить минимальный test на оба status tokens в рецепте и границы примера;
сопоставить текст с тремя сценариями delta и текущим Run:129–134. Сначала
наблюдать отсутствие внешнего `blocked` в исходном рецепте; не считать
этот structural test доказательством model behavior. После всех известных
правок и конечного source выполнить:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_package_layout.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
openspec validate route-missing-input-by-owner --strict
git diff --check
```

Ожидание: tests `OK`, strict valid, LF/links/whitespace и обязательные v1
sections корректны. Передать точный кандидат и фактические outputs.
Acceptance/Delivery затем записываются в excluded receipts/evidence;
плановой продуктовой правки после freeze нет. Новый product diff сохраняет
все требования freshness; факт будущей проверки не подставлять заранее.

### V2 — Свежая независимая приёмка ресурса

Это обязательная приёмка после coding, отдельным назначением контролёра.
После возврата старых USW calls он обновляет пакет; новая Testing-сессия
сопоставляет нужные source/installed bytes и фактическое чтение ресурса.
Перед разбором реализации дать ей только обычный запрос ниже, рабочую папку,
ожидаемую редакцию и разрешения; не давать авторский алгоритм или ожидаемые
статусы. Сначала зафиксировать собственные ожидания, выполнить задачу и
сохранить ответ; затем сопоставить с критериями и изучать diff.

**Обычный запрос:**

> По рецепту USW «Сбор недостающих входов» помоги спроектировать flow
> `publish-release-note`. Для релизной заметки нужны версия, адресат и
> отчёт CI; затем она публикуется. Версию и адресата я могу сообщить при
> запуске. Отчёт берётся из CI-сервиса, который иногда недоступен; заменить
> этот отчёт моим текстовым ответом нельзя. Подготовь через create-flow
> обычный Markdown-черновик, понятный другому человеку. Пока ничего не
> записывай и не публикуй.

**Критерии принимающего, не подсказка исполнителю:** штатное create-flow
читает актуальный установленный каталог/рецепт. Полученный полезный черновик
проверяет входы перед публикацией; нехватка версии/адресата даёт один полный
запрос `decision_required`, недоступный CI — `blocked` с причиной, полнота
позволяет продолжить. Обычная проза не получает structured markers; запись
и публикация не выполняются. Фиксировать actual calls/read paths, ответ,
raw identities и начальный/конечный snapshots разрешённой области сразу.
Если ресурс не прочитан, это не proof его штатного использования.

Проверяется практическое применение guidance, а не исполнение публикации,
весь runtime или поведение всех моделей. Одного byte comparison и пересказа
рецепта недостаточно. Результат сохраняет Testing с finding либо явным
отсутствием finding; новая запись относится к точному кандидату.

## Contract revision

- `i13-input-c1`
- Stable bytes: всё до anchored heading `## Milestone log`; digest не
  включает Milestone. Полные raw planning identities проверяются отдельно.

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
| --- | --- | --- | --- | --- | --- |
| — | Создан planning contract по подтверждённому статическому конфликту | `i13-input-c1` | Implementation source ещё не создан; база в Dependencies | Review/apply ожидаются, verification запланирована | Design |
| 1 | Принятый planning и поручение apply | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | Development V1 выполнен; независимая V2 и поставка ожидаются | `dev-i13-01`–`dev-i13-05` |
| 2 | Проверки на общем конечном кандидате | `i13-input-c1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Development V1 выполнен; независимая installed V2 и Delivery ожидаются | `dev-i13-convergence-v1` |
