# Development evidence: 1.1

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-s08-v1 | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_flow_orchestrator.py -v` | PASS: 61 тест | 2026-11-10T22:27:09+00:00 |
| dev-s08-layout | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_package_layout.py -v` | PASS: 33 теста | 2026-11-10T22:27:07+00:00 |
| dev-s08-suite | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | PASS: 316 тестов | 2026-11-10T22:27:26+00:00 |
| dev-s08-validate | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | `openspec validate fix-literal-run-flow-input --strict` | PASS | 2026-11-10T22:27:07+00:00 |
| dev-s08-diff | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | `git diff --check` | PASS | 2026-11-10T22:27:07+00:00 |
| dev-s08-artifacts | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | LF, whitespace, 10 относительных ссылок и v1 sections | PASS | 2026-11-10T22:27:18+00:00 |
| dev-s08-v3 | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | Реальный read-only `find-literal` через `usw-run-flow` с literal input и `handoff: false` | PASS: 2 совпадения, fixture не изменена | 2026-11-10T22:27:18+00:00 |
| dev-s08-freeze | `s08-c2` | `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b` | V4: main-spec sync, удаление карточки/индекса, canonical manifest и нормализованный stable checksum | PASS: 545 entries | 2026-11-10T22:27:04+00:00 |

## Наблюдения

- [Local raw logs, pre-apply snapshot, manifest и V3](../../../../../.usw/state/s08-development/). `red.log` сохранён до исправления: literal flag и origin вызывают ожидаемые отказы; сокращения достигают веток исполнения, что дало также ошибки test mocks.
- Контракт идентифицируется revision `s08-c2`; normalised stable checksum (`rstrip()` и один LF до `## Milestone log`) — `sha256:75659d2d79dce1e78a280991f7520522652854284d066ed8860f6215833aa17f`, не raw prefix hash.
- Применён только argv fix; main spec синхронизирована с delta, карточка и строка индекса удалены в этой копии, история сохранена в baseline Git, audit и change.
- V3 — исполнение возвращённого Markdown моделью и чтение fixture; это Development source-кандидата, не fresh installed acceptance.
- Независимые Testing, critic, установка, fresh installed acceptance и Delivery не выполнялись этой ролью.

## Repair Dev2 после S08-T1

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-s08-r2-v1 | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_flow_orchestrator.py -v` | PASS: 62 теста | 2026-11-10T22:32:59+00:00 |
| dev-s08-r2-layout | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_package_layout.py -v` | PASS: 33 теста | 2026-11-10T22:32:56+00:00 |
| dev-s08-r2-suite | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | PASS: 317 тестов | 2026-11-10T22:33:15+00:00 |
| dev-s08-r2-validate | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | `openspec validate fix-literal-run-flow-input --strict` | PASS | 2026-11-10T22:32:57+00:00 |
| dev-s08-r2-diff | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | `git diff --check` | PASS | 2026-11-10T22:32:56+00:00 |
| dev-s08-r2-artifacts | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | LF, links, v1 sections, stable prefix, immutable Testing и предыдущий Development | PASS: 8 artifacts, 21 ссылка | 2026-11-10T22:33:23+00:00 |
| dev-s08-r2-v3 | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | Read-only `find-literal` через USW: literal input, `handoff: false` | PASS: 2 совпадения, fixture неизменна | 2026-11-10T22:33:09+00:00 |
| dev-s08-r2-freeze | `s08-c2` | `usw-source-v1:2f495e8be38023804da4bd80c709f58d881ad7b3e0096255d7a51bc2d99618b4` | Полный canonical manifest после sync/card/index effects | PASS: 545 entries | 2026-11-10T22:32:53+00:00 |

- [Repro, red/green, manifest, logs и V3](../../../../../.usw/state/s08-development-repair/). До исправления новая регрессия показала три ожидаемых `missing_input`; четвёртая позиция origin прошла.
- `argparse` удалял буквальный `--` из позиционного значения; исправление восстанавливает единственный literal только в этой наблюдаемой ситуации. Матрица проверяет другие literal values и позиции origin.
- Прежние Development entries относятся к source `81d58…` и остаются историей; Testing evidence и receipt не изменены. Fresh installed acceptance и независимая повторная проверка остаются отдельными этапами.

## dev-s08-convergence

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-s08-convergence-v1 | `s08-c2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | CLI regression suite | 62 OK; матрица literal `--` и selectors включена. | 2026-11-10T22:36:41.156787+00:00 |
| dev-s08-convergence-v2 | `s08-c2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | layout, общий suite, strict change validation, diff/LF/links, delta/main и contract prefix | 34 layout и 325 общий suite OK; change valid; diff/LF и 55 links OK, оба requirement blocks совпадают, stable prefix `ae25666b935c54d623520076e00d70655e0048939fc17dffce00d425de819472`. | 2026-11-10T22:36:41.156787+00:00 |
| dev-s08-convergence-v3 | `s08-c2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Реальный read-only `find-literal`, `handoff: false`, literal `--experimental-structured` | 2 цитаты, строки 3 и 5; fixture до/после совпала; actual resolve, вызов и ответ в local state. | 2026-11-10T22:36:41.156787+00:00 |
| dev-s08-convergence-v4 | `s08-c2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Canonical manifest после main-spec/card/index effects | 558 entries; история карточки сохранена в baseline и audit; повторный manifest совпал. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и V3: `.usw/state/convergence-development/`. Прежний Testing needs_changes и receipt сохранены; повторный независимый Testing, installed acceptance и Delivery отдельно.
