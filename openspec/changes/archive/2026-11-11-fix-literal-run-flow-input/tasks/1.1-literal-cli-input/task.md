# Task 1.1: Сохранить буквальный input и отклонить сокращённые options

## Artifact model

- `v1`

## Result

CLI разрешает выбранный flow с точным input после `--`, даже когда input
совпадает с именем option. Сокращения не обходят единственный origin;
поддерживаемые полные options и migration отказ сохраняются.

## Scope

- `skills/usw-run-flow/scripts/run_flow.py`: только CLI argument handling.
- `tests/test_flow_orchestrator.py`: наблюдаемые CLI regressions.
- `tests/test_package_layout.py`: стабильные contract tokens нового правила
  main spec (`--`, `--origin`, `--experimental-structured`), без привязки
  к полным предложениям либо внутренней реализации.
- Sync delta этого change в `openspec/specs/text-flow-execution/spec.md` и
  подготовка конечного кандидата без использованной `usw/backlog/AUD-S08.md`
  и её строки `usw/BACKLOG.md` до source freeze по V4. История не удаляется.

## Non-scope

`SKILL.md`, другие CLI/backend дефекты, новый parser/API или зависимости,
изменение handoff/permission/configuration, общий harness и process change.
Не добавлять `--local`, `-l`, `--shared` во внутренний Python CLI: это
селекторы публичного skill. Global install, общий checkout/index, commits,
push и интеграция принадлежат отдельному назначению контролёра.
CLI/API inference, availability/effort probes и платные eval запрещены.

## References

- [Proposal](../../proposal.md), [design](../../design.md),
  [delta](../../specs/text-flow-execution/spec.md).
- Историческая карточка: `usw/backlog/AUD-S08.md` в Git
  `b2c26c1a4be6c8737cdf2179dcfdaf0a222aff19`; исходный audit
  `usw/reviews/skills-prompts-audit-2026-10-03/SECONDARY_AUDITS.md`, S08.
- Текущий repro и исходная byte identity — design § Context.
- Нормы: `openspec/specs/execution-artifacts/spec.md`,
  `openspec/context/06-testing-and-quality.md` и `08-process-conventions.md`.

## Dependencies

Точные planning artifacts приняты независимой проверкой; применимые native
gates/receipts завершены; apply поручен отдельно. Исходная база:
`b2c26c1a4be6c8737cdf2179dcfdaf0a222aff19`. Перед apply проверить фактические
source/branch/worktree и принятые raw planning hashes. Чужие изменения и
процессную копию не переносить. Новая product source identity назначается
по полному конечному tree, включая main-spec/card/index edits, а не по HEAD.

## Definition of done

1. Для поддерживаемого `resolve` с ровно одним input argv после первого `--`
   возвращаются точные `input`, выбранные origin и Markdown; input не влияет
   на предварительные migration/origin проверки. Input не нормализуется.
2. Ровно один полный `--origin local|shared` либо `--origin=local|shared`
   принимается до либо после subcommand, пока он находится до `--`.
   Повтор полного selector в одной части или по обе стороны subcommand
   возвращает exit 2 и JSON `invalid_flow_origin`; fixture не изменяется.
3. Root parser и каждый subparser отвергают сокращённые/неизвестные options
   до `--` с exit 2, без разрешения flow или записи. Стандартная проза
   `argparse` и JSON для этого отказа не требуются. После `--` те же строки
   допустимы как input. Полные документированные options не теряются.
4. Сохраняются действительные migration controls: управляющий
   `--experimental-structured` до `--` и прежние retired commands дают
   exit 2, JSON `structured_runtime_removed` и указание `$usw-run-flow`.
   Порядок существующих проверок на options-prefix сохраняется:
   migration, repeated origin, `argparse`, затем prepare/`FlowError`.
5. Пустой и пробельный input сохраняют exit 2 / JSON `missing_input`;
   непустой input с ведущими/замыкающими пробелами сохраняется точно.
   Local-first, Python API, read-only resolve и safe resolution guards
   остаются действующими. Возврат input/identity не выдаётся за model execution.
6. Все checks ниже выполнены на конечных contract/source identities и имеют
   актуальное успешное Development evidence. Development создаёт свой
   `development-evidence.md` только с выполненными facts (ID, contract,
   source, check, result, timestamp); чужой `testing-evidence.md` не пишет.
   Ни evidence placeholders, ни успешные результаты вперёд не создаются.
   Смена contract/source делает все прежние task entries stale; до `[x]`
   обязательные checks выполняются для текущих identities. Milestone log
   append-only. Checkbox означает только выполнение Development.

## Verification

### V1 — Детерминированная матрица CLI

Добавить узкие regressions в существующий `TextFlowRunnerTests`:

| Ввод / controls | Ожидаемое наблюдение |
| --- | --- |
| Обычный кириллический input, в том числе с краевыми пробелами | exit 0; точные input/Markdown/origin |
| После `--`: `--experimental-structured`, `--origin=local`, `--origin`, `--orig`, `--` | exit 0; каждое значение — один точный input; selector до `--` не меняется |
| Одна полная space/equals форма origin до и после subcommand | exit 0; local/shared выбирается явно, а без selector — local-first |
| Два полных origin, включая root + subcommand и equals форму | exit 2 / `invalid_flow_origin`, без разрешения/записи |
| Сокращение `--orig` одно и вместе с полным origin; неизвестный `--unknown` | exit 2 до side effect; проверить root и все четыре subcommands |
| Действительный retired flag и прежние retired commands | exit 2 / `structured_runtime_removed`, migration guidance сохранён |
| Пустая строка и только пробелы | exit 2 / `missing_input` |
| Retired flag вместе с повтором origin; повтор origin вместе с unknown option | прежний приоритет migration, затем `invalid_flow_origin`; literal input после `--` в этот выбор не входит |

Fixtures использовать во временном каталоге. Для negative cases сверить
начальный/конечный tree и отсутствие вызова resolver/write; для `write`
убедиться, что отказ наступает до чтения payload/мутации. Сначала новые
regressions должны наблюдать исходный дефект; raw red result сохраняется.
Существующие успешные API/layout/path-safety tests не заменять.

### V2 — Локальные suites и нормативный контракт

Выполнить:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_flow_orchestrator.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_package_layout.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
openspec validate fix-literal-run-flow-input --strict
git diff --check
```

Ожидание: все tests `OK`, validation успешна, diff без whitespace errors.
Проверить LF и существование относительных links всех новых artifacts,
включая untracked. Сверить обязательные v1 sections и стабильный digest
контракта; evidence пока не выполненной проверки не создавать.

### V3 — Реальная задача Development

В изолированном временном проекте с явным `handoff: false` использовать
актуальный `usw-run-flow` на обычной разрешённой read-only задаче: передать
именованному flow буквальный `--experimental-structured` как предмет
разбора/цитирования и получить полезный ответ с этим точным текстом.
Сохранить actual resolve/tool calls, возвращённые identity/input/Markdown,
ответ и snapshots разрешённой области. Flow text исполнен моделью как текст,
нет migration отказа и самовольных file effects. Только script resolve или
ручное чтение не доказывают V3. Новая fixture должна быть сверена по публичному
контракту до передачи, а observations фиксируются сразу.

### V4 — Конечная передача

После предварительной предметной проверки repair включить известные
main-spec/card/index effects в изолированный конечный кандидат: delta уже
синхронизирована, полностью использованная AUD-S08 и её строка индекса
удалены. История наблюдения/решений остаётся в Git baseline, audit и change;
проверить, что planning не содержит живых обязательных ссылок на удалённую
карточку. Новый архив карточек не создавать. Первичная активная очередь
меняется только с принятой интеграцией.

Затем вычислить canonical `USW-SOURCE-V1` и выполнить V1–V3 для этой редакции.
Передать Development evidence и точный кандидат независимому Testing;
fresh installed acceptance проходит отдельно по design, не является
Development checkbox. Будущие acceptance/Delivery не утверждать заранее:
их состоявшиеся факты записываются в excluded evidence/receipts и журнал,
без заранее запланированной повторной продуктовой правки после приёмки.
Любой новый product diff после freeze сохраняет требование всех обязательных
checks для актуальных v1 identities; прежнее evidence остаётся историей.

## Contract revision

- `s08-c2`
- Stable bytes: всё до anchored heading `## Milestone log`; существующий
  `task_contract_identity` не включает Milestone log. Полные raw hashes
  planning artifacts проверяются отдельно.

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
| --- | --- | --- | --- | --- | --- |
| — | Создан planning contract после проверки исходников и текущего repro | `s08-c1` | База указана в Dependencies; implementation source ещё не создан | Независимое planning review и отдельный apply ожидаются; verification запланирована | Design § Context |
| R2 | Исправление S08-P1: известные учётные эффекты перенесены до final freeze, история сохранена | `s08-c2` | Product source планирования прежний; implementation не начат | Повторная независимая проверка узкой delta ожидается | ../../../../../usw/reviews/change/fix-literal-run-flow-input/s08-c1-internal-planning-critic-20261110T221710Z.md; c1 snapshot в local state |
| Dev1 | Принятый s08-c2 apply; V1–V4 завершены на конечном source | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | Development завершён; независимые Testing и critic остаются отдельными gates | [development-evidence.md](development-evidence.md) |
| Dev2 | Возврат S08-T1 независимого Testing: literal `--` при допустимых позициях origin | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | Coding task открыта для repair и актуальных checks | ../../../../../usw/reviews/change/fix-literal-run-flow-input/s08-independent-testing-20261110.md |
| Dev2-result | Repair S08-T1 и повторные V1–V4 на конечном source | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | Development завершён; независимый повторный Testing и critic ожидаются | [development-evidence.md](development-evidence.md) |
| Dev3 | Проверки на общем конечном кандидате | `s08-c2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Development checks выполнены; повторный Testing и installed acceptance ожидаются | [development-evidence.md](development-evidence.md#dev-s08-convergence) |
