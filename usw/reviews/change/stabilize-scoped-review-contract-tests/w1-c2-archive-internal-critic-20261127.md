# Review receipt: w1-c2-archive-internal-critic-20261127

- Gate: `internal`
- Owner role: `Delivery owner`
- Subject: `change/stabilize-scoped-review-contract-tests`
- Reviewed scope: Независимая приёмка механического archive/accounting снимка после штатного archive CLI 1.14.1 --skip-specs --yes. Проверены полный Git-visible snapshot, семь неизменённых relocation, прежняя task receipt, canonical product manifest, внутрипакетная навигация, постоянные spec targets и читаемость ключевых локальных raw. Приёмка касается архива в изолированной копии; финальный pinned CI и Delivery не выполнены этой квитанцией.
- Previous attempt or receipt: Первая отдельная архивная попытка. [Принятая internal Testing receipt](../../task/stabilize-scoped-review-contract-tests/1.1/w1-c2-attempt3-internal-testing-20261127.md), SHA-256 `179a00178fb9a5ceb48c23c223b019d0d4ea8c9ba057dea4ded755dbdd8a4b36`; её байты и исходные artifact identities сохранены.
- Reviewer: AgentMiracle, независимый Critic (Delivery owner, non-task archive/accounting)
- Verdict: `accepted`
- Timestamp: 2026-11-27T01:38:36.258473+00:00
- Findings: Блокирующих findings в архивном scope нет. Две буквальные относительные ссылки leaf:33–34 недоступны после изменения глубины; открываемые неизменные canonical targets и карта ниже являются явным входом архивного readback. Literal accessibility этих ссылок не заявляется.

## Основание и границы

Проверены 1077/1077 Git-visible файлов до новой квитанции: после отображения семи путей нет дополнительных, пропавших или изменённых файлов; для каждого сохранены kind, фактический mode и raw SHA-256. Нормы, продукт и прежняя receipt неизменны. Полный product manifest: 573 entries, 55105 bytes, SHA-256 `7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3`, равен до-archive и сохранённому `source-current.manifest`. Стабильная часть c2 без Milestone log остаётся `sha256:c8838eb8aab26e47d36a5d44017e8825615a983c55c7fc47a422792c9feb4645`. Это контекст архивной проверки, а не новая task-приёмка или переименование исторического native Source.

Фактический архив: [openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests](../../../../openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks.md). Штатный сохранённый CLI argv завершился exit 0; stdout подтверждает skip spec updates. Verify report SHA-256 `025aa88425f2c039c4387f33ef4f62d1cdc860fa08a81c5aa311d3903085344f` прочитан по сохранённым байтам.

Действующие основания: work-delivery-flows, scenario «Coding task и поставка» — архивация отдельный проверяемый переход; execution-artifacts — immutable receipts и conditional поля для non-task; leaf:129–141 — отдельная приёмка bytes/links и затем полный CI CLI 1.6.0. Финальный `openspec validate --all --strict` закреплённым CI CLI 1.6.0 остаётся обязательным следующим gate Контролёра до поставки. Ни его PASS, ни выполненная Delivery здесь не заявляются.

## Relocation map — точные семь путей

| До archive | После archive | SHA-256 |
|---|---|---|
| `openspec/changes/stabilize-scoped-review-contract-tests/.openspec.yaml` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/.openspec.yaml` | `508399cd5cbe6773c3301635ffb25551bd46887c0b70aa7b9adb13e7dc227c31` |
| `openspec/changes/stabilize-scoped-review-contract-tests/design.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/design.md` | `133232972c0d1a5ede2bcac3946b71b2151ebc7c64aa1528e5e95466ac6d05da` |
| `openspec/changes/stabilize-scoped-review-contract-tests/proposal.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/proposal.md` | `e9d260a864c35860b5c9380324bc075c045b7068ebf83d6974067fa40218cf8c` |
| `openspec/changes/stabilize-scoped-review-contract-tests/tasks.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks.md` | `7f00a8fd95e7310547da908e646036a00256e704703d68d1cdea81a89e45471e` |
| `openspec/changes/stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/development-evidence.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/development-evidence.md` | `67f0c3fd358009b55d92318d92a3e9bb5ed31087d29ef0ef85ac861fa1338fae` |
| `openspec/changes/stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/task.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/task.md` | `933d15371630cf4f1396988d12a2951e28f169f1affd5f457d880f2679cd5e6b` |
| `openspec/changes/stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/testing-evidence.md` | `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/testing-evidence.md` | `f501c0ce51a7599e08e793521e7c186f0873ec5959ba994f4d4bd8cb6b9fd3f2` |

Восемь identities прежней Testing receipt проверены по этим семи relocation и неизменному `tests/test_flow_scenarios.py`; receipt не редактировалась.

## Навигация после переноса

| Leaf line | Буквальный адрес | Результат буквального открытия | Постоянная прочитанная цель | SHA-256 |
|---|---|---|---|---|
| 33 | `../../../../specs/normative-text-structure/spec.md` | недоступен: `openspec/changes/specs/normative-text-structure/spec.md` | [openspec/specs/normative-text-structure/spec.md](../../../../openspec/specs/normative-text-structure/spec.md) | `928865025d52076babf4c1b6a44a920dac10399771e5683aec23fa8b634f1f4d` |
| 34 | `../../../../specs/scoped-review-fix/spec.md` | недоступен: `openspec/changes/specs/scoped-review-fix/spec.md` | [openspec/specs/scoped-review-fix/spec.md](../../../../openspec/specs/scoped-review-fix/spec.md) | `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` |

Четыре прочитанные внутрипакетные цели от leaf: `../../proposal.md`, `../../design.md`, `development-evidence.md`, `testing-evidence.md`. Дополнительно открыта точная ссылка индекса `tasks/1.1-stable-review-check/task.md`; индекс завершён, его байты совпадают с принятой до-archive редакцией.

## Локальные raw: доступность и предел переноса

В этой среде прочитаны и хешированы 22 ключевых файла; подробности — [/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-archive-review-process/archive-checks.json](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-archive-review-process/archive-checks.json). Это локальный readback, не включение внешних raw в Git-архив. Абсолютные пути под `/Users/leonidkim/.codex/worktrees/.../.usw/state/...` и `/private/tmp/...` не становятся переносимыми от перемещения семи tracked файлов. Отдельная утрата этих локальных материалов этой квитанцией не исключена.

- [V1 runs](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-development-product/v1-runs.json): все восемь заявленных stdout/stderr прочитаны, SHA совпали; exit взяты из сохранённого исполнения, нового запуска нет.
- [Canonical manifest](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-development-product/source-current.manifest): полный digest и все 573 entries совпали с обеими копиями.
- [Testing readback](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-formal-testing-process/readback.json) и checks/readback прежних evidence сверены на читаемость; перенос не создаёт нового Testing результата.
- [Первичный полный B rollout](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/next-delivery-preflight/product-current-v2-sealed/raw/b-rollout.jsonl), SHA-256 `6dfbe4487bfaa455544423e924bfc2b1344f5765c34fc7d4c6ff88cc4f9eb7a0`, прочитан и совпал. Ошибочный старый фрагмент в immutable evidence не переписывался.

Исторический Main/A/B относится к своему Source; names-only, предварительный модельный отказ broad-search и повторное review остаются not observed. Архивная проверка не выполняла suite/native, runner, install, recovery, inference/probes или Git mutations.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/.openspec.yaml` | `508399cd5cbe6773c3301635ffb25551bd46887c0b70aa7b9adb13e7dc227c31` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/design.md` | `133232972c0d1a5ede2bcac3946b71b2151ebc7c64aa1528e5e95466ac6d05da` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/proposal.md` | `e9d260a864c35860b5c9380324bc075c045b7068ebf83d6974067fa40218cf8c` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks.md` | `7f00a8fd95e7310547da908e646036a00256e704703d68d1cdea81a89e45471e` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/development-evidence.md` | `67f0c3fd358009b55d92318d92a3e9bb5ed31087d29ef0ef85ac861fa1338fae` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/task.md` | `933d15371630cf4f1396988d12a2951e28f169f1affd5f457d880f2679cd5e6b` |
| `openspec/changes/archive/2026-11-27-stabilize-scoped-review-contract-tests/tasks/1.1-stable-review-check/testing-evidence.md` | `f501c0ce51a7599e08e793521e7c186f0873ec5959ba994f4d4bd8cb6b9fd3f2` |
| `openspec/specs/execution-artifacts/spec.md` | `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f` |
| `openspec/specs/normative-text-structure/spec.md` | `928865025d52076babf4c1b6a44a920dac10399771e5683aec23fa8b634f1f4d` |
| `openspec/specs/scoped-review-fix/spec.md` | `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` |
| `openspec/specs/work-delivery-flows/spec.md` | `d81d51afe5c290f077a9c0201de0307e626883c6addd2c00e615f70447d1265e` |
| `tests/test_flow_scenarios.py` | `574a090e4a0913283b42caaff3796604a64bc19f944b85e146820cb42f416a80` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/reviews/task/stabilize-scoped-review-contract-tests/1.1/w1-c2-attempt3-internal-testing-20261127.md` | `179a00178fb9a5ceb48c23c223b019d0d4ea8c9ba057dea4ded755dbdd8a4b36` |
