# Development evidence: 2.2

Writer authority: Development only (AgentMiracle).

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.2-development-r1 | `work-flows-2.2-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Смысловая сверка docs/profile по риску, 60 относительных ссылок, LF/whitespace, byte-compare с primary | Ссылки существуют; goal/retro побайтово равны primary, модели/финальные критерии сохранены; архив не live-validator | 2026-11-10T21:46:47+00:00 |

Границы: авторская локальная проверка, не Testing/Delivery и не живой запуск команды.

## work-flows-2.2-development-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.2-development-r2 | `work-flows-2.2-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Авторская сверка руководства, профиля, process/guardrails/contracts, goal и retro; локальные ссылки и байты | 47 относительных ссылок в 9 файлах существуют; LF/whitespace OK; goal, retro и новый мандат совпадают с primary; риск/gates и модели сохранены; архив не live validator. Условие DoD «Команда не запущена» требует уточнения: цель уже запущена по новому мандату; этот change не запускал flow. Успех DoD не заявлен. | 2026-11-10T22:11:18+00:00 |

Локальные результаты и manifest: [development-checks-r2](../3.1/development-checks-r2/). Старые evidence и receipts сохраняются; Testing, Critic, установка, fresh sessions и Delivery этим не подтверждены.

## work-flows-2.2-development-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.2-development-r3 | `work-flows-2.2-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Повторная текстовая сверка цели, профиля, этапов, руководства, guardrails и 2.1; 47 локальных ссылок в 9 файлах, LF/whitespace и byte-compare с primary | Ролевые модели/effort совпадают; низкий риск и обязательные gates, финальный критик и критерии сохранены; архив не live validator, hash helper не полная проверка. Ссылки и byte-compare OK. По передаче координатора аналитик и независимый критик подтвердили ограниченное толкование DoD без revision: эта task не запускала новые flow, pilot или установку. Новая цель запущена пользователем; runtime новых пакетов и переключение профиля ещё не проверены. | 2026-11-10T22:13:49+00:00 |

Результат Development по неизменному контракту; запись r2 и её возврат сохранены. Независимая приёмка и Delivery остаются отдельными.

## work-flows-2.2-development-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.2-development-r4 | `work-flows-2.2-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Сверка docs/profile/process/guardrails/goal с 2.1; локальные ссылки, LF/whitespace и byte-compare с primary | 47 локальных ссылок в 10 файлах существуют; LF/whitespace OK; canonical guide path существует; goal/retro/мандат совпадают с primary. Модели/effort, риск/gates и финальный критик сохранены; архив не live validator. Цель запущена пользователем, task не запускала новые flow, pilot или установку; переключение профиля не проверено. | 2026-11-10T22:27:41+00:00 |

Исходные логи, manifest и flow hashes доступны локально в `.usw/state/process-integration-sync/`; developer-local state не переносится автоматически. Прежние evidence/receipts сохранены как история.

## work-flows-2.2-development-r5

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.2-development-r5 | `work-flows-2.2-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Сверка профиля, руководства, guardrails, цели; ссылки/LF и byte compare | Документы и тексты flow совпадают с проверенными r4/C5; 47 ссылок существуют, LF/whitespace OK, goal/retro/мандат побайтово совпадают с primary. Запуск новых flow и установка этим не подтверждены. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и manifest: `.usw/state/convergence-development/`; прежние entries и receipts остаются историей. Testing/Critic/Delivery отдельно.
