# Development evidence: 1.1

Writer authority: Development only (AgentMiracle).

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-1.1-development-r1 | `work-flows-1.1-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Пакетный unittest (7): stale/missing/role/scope/traversal/symlink, no-write и отдельный перенос | 7 тестов OK; helper не менялся | 2026-11-10T21:46:47+00:00 |

Границы: авторская локальная проверка, не Testing/Delivery и не живой запуск команды.

## work-flows-1.1-development-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-1.1-development-r2 | `work-flows-1.1-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Пакетный unittest; cmp двух helper и протоколов | 7/7 OK, 0.630s, exit 0; негативные случаи, no-write и отдельный перенос подтверждены. Helper одинаковы; текст признаёт границы guard. | 2026-11-10T22:11:18+00:00 |

Локальные результаты и manifest: [development-checks-r2](../3.1/development-checks-r2/). Старые evidence и receipts сохраняются; Testing, Critic, установка, fresh sessions и Delivery этим не подтверждены.

## work-flows-1.1-development-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-1.1-development-r3 | `work-flows-1.1-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Пакетный unittest, сравнение helper и protocols | 7/7 OK / 0.723s, exit 0; helper/protocol попарно совпадают; stale/missing/role/scope/traversal/symlink, no-write и перенос включены в пакетный набор. | 2026-11-10T22:27:41+00:00 |

Исходные логи, manifest и flow hashes доступны локально в `.usw/state/process-integration-sync/`; developer-local state не переносится автоматически. Прежние evidence/receipts сохранены как история.

## work-flows-1.1-development-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-1.1-development-r4 | `work-flows-1.1-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Пакетный `test_work_delivery_flows.py`; сравнение helpers и protocols | 7/7 OK; helpers и protocols попарно совпадают; отрицательные и no-write случаи включены. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и manifest: `.usw/state/convergence-development/`; прежние entries и receipts остаются историей. Testing/Critic/Delivery отдельно.
