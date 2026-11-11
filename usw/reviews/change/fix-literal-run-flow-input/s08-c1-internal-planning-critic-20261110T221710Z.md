# Review receipt: S08 c1 — независимая проверка постановки

- Gate: `internal`
- Owner role: `Analysis`
- Subject: `change/fix-literal-run-flow-input`
- Reviewed scope: все planning artifacts выбранной схемы spec-driven, leaf DoD/Verification, соответствие AUD-S08 и действующему мандату, контрпримеры argv, совместимость и состав приёмки до apply. Копия `/Users/leonidkim/.codex/worktrees/fix-literal-run-flow-input/usw`, ветка `codex/fix-literal-run-flow-input`, HEAD `b2c26c1a4be6c8737cdf2179dcfdaf0a222aff19`.
- Previous attempt or receipt: none — первое независимое planning review этого change.
- Reviewer: AgentMiracle, независимый критик `/root/critic`, назначенная роль `gpt-6.1-sol` / `max`; не автор planning.
- Verdict: `needs_changes`
- Timestamp: 2026-11-10T22:17:10Z
- Contract revision: `s08-c1`
- Stable leaf contract identity: `sha256:dcabaffe25931e6a23ff85b75d025454edf1fc3f998a5df0833406600f258313`; anchored heading Milestone log исключён. Полные raw identities приведены ниже.
- Product source identity планирования: `usw-source-v1:a61b890d658aa39b04fbb1003ce2585bd5bd01f44c19a9fb5cf60f2a11f5ebcb`, независимо пересчитан, 546 entries; это не source будущей реализации.
- Implementation evidence IDs: неприменимо — реализация и её проверки ещё не выполнены, успешные task entries не создавались.
- Observed verification: самостоятельно прочитаны полный состав planning и нормативные источники; read-only `openspec status --change fix-literal-run-flow-input --json` подтвердил 4/4 planning artifacts, а `instructions apply` — 0/1 coding tasks и точные contextFiles. Сверены raw hashes, anchored leaf digest, source manifest и исходный script hash `ea0d4814858ab73746119c24e8153bbf85b01dd2480341d4261cc6a25fb2c454`. Сохранённые пять исходных repro просмотрены, не повторялись.
- Findings: [S08-P1](#s08-p1--известные-учётные-правки-отложены-за-финальную-приёмку), владелец Analysis. До разрешения finding этот receipt не разрешает передачу на apply.

## S08-P1 — Известные учётные правки отложены за финальную приёмку

Факт: [V4 leaf](../../../..//openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/task.md#v4--конечная-передача), строки 140–143, запрещает подготовить закрытие AUD-S08/index до приёмки и заранее предписывает новый конечный source после неё. При указанной модели v1 это гарантированно делает весь уже выполненный набор Development/Testing evidence stale, хотя нового продуктового finding нет. Требуется ещё один полный цикл V1–V3 и применимые финальные gates; сохранённые факты сами по себе не разрешают его пропустить.

Критерий: текущая принятая цель `/Users/leonidkim/Documents/projects/usw/docs/goals/usw-improvement-next.md`, строки 241–245, требует после предварительной предметной проверки собрать заранее известные допустимые product/main-spec/card/index правки до окончательного manifest и проверок, отражая только состоявшиеся факты. Полная freshness остаётся обязательной по `openspec/specs/execution-artifacts/spec.md`, строки 84–100. Это основание текущего пользовательского мандата, а не предположение об уже внедрённом новом process flow.

Владелец: Analysis. Условие закрытия: согласовать V4/design/tasks так, чтобы предусмотренные учётные изменения были подготовлены в изолированном конечном кандидате до source freeze, без утверждения о будущей приёмке или поставке. Первичная активная очередь меняется только с принятой интеграцией; подтверждённые acceptance/Delivery факты сохраняются в штатных evidence/receipts и журнале. После freeze новый product diff по-прежнему требует применимых повторных checks. Правка стабильной Verification получает новую contract revision, прежний c1 и этот receipt сохраняются в истории.

## Проверенный замысел и пределы

Основная правка достаточно ограничена: предварительные migration/origin проверки используют prefix до первого `--`; исходный argv передаётся argparse; abbreviation отключается у root и каждого subparser. Сохранены Python API, safe resolver, read-only resolve, полные origin forms и действительные migration controls. Stable-token тесты и независимые Testing/critic предусмотрены; отдельный свежий installed check сохраняется. Дополнительный parser, новые skill selectors или изменение handoff не нужны.

V3 должен подтверждать фактическое применение исходного кандидата обычной read-only задачей, а отдельная свежая приёмка — именно установленного кандидата. Одного resolve недостаточно; временный проект с явным handoff false не меняет конфигурацию основной работы. Указанные в плане существующие позиции origin и порядок отказов трактуются только как сохранение нынешних поддерживаемых forms; новые combinations/internal CLI возможности не требуются.

Это planning review, не human approval, не разрешение apply и не runtime. Реализации ещё нет; suite, behavior evals, установка, live flow и CLI/API inference/availability/provider/effort probes reviewer не запускал. Авторский baseline 311 и пять repro не выдаются за proof исправления. Единственная разрешённая запись reviewer — этот новый receipt.

## Внешние основания

- Текущая принятая цель: `/Users/leonidkim/Documents/projects/usw/docs/goals/usw-improvement-next.md`, raw SHA-256 `53b1bdf58c72e914a83984a0ddd695ebcecf71e8939e56e7b0b16ddc68e1ba0f`. В S08-копии остаётся историческая редакция; внешняя identity не подменяется её локальным путём.
- Двухконтурный мандат: `/Users/leonidkim/Documents/projects/usw/docs/goals/usw-product-and-process.md`, raw SHA-256 `9ea241886921a63639bb7a14545b49501aa6565ca454181954b2290048b058da`.
- Первичный repro: `/Users/leonidkim/Documents/projects/usw/.usw/state/product-goal/2026-11-11/s08-current-repro.json`; просмотр существующих записей.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/fix-literal-run-flow-input/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `openspec/changes/fix-literal-run-flow-input/design.md` | `611e983de1008e03ecbb54ef4082c9ee60e2a7e5c61a257e6513e5a5aa8403b4` |
| `openspec/changes/fix-literal-run-flow-input/proposal.md` | `c5135c4e40b55e5de766c41021e1ea79c3539e0daaf5846c4e91ff35f2e67f9a` |
| `openspec/changes/fix-literal-run-flow-input/specs/text-flow-execution/spec.md` | `a9d332d8801adb0e489347fef9c2d6af264f36e529d320a21511954aedd6215d` |
| `openspec/changes/fix-literal-run-flow-input/tasks.md` | `e8b06e383302bc06007cffa933c70fed957a32d6c9585b4a52f5aaed5fd76b30` |
| `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/task.md` | `fd490be50773c431a7fe93ebed6b633084aaf2b98260e02fca9fe62d370cbc4c` |
