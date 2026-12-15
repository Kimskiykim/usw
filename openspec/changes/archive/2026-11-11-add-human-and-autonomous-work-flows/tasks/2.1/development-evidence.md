# Development evidence: 2.1

Writer authority: Development only (AgentMiracle).

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.1-development-r1 | `work-flows-2.1-r2` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Авторский разбор сценариев Verification по delta и normative specs; пакетный unittest | Bootstrap до planning; возвраты имеют владельцев/лимиты; root Outcome/readback до install, fresh acceptance до commit; ошибки/terminal/handoff разобраны; 7 тестов OK | 2026-11-10T21:46:47+00:00 |

Границы: авторская локальная проверка, не Testing/Delivery и не живой запуск команды.

## work-flows-2.1-development-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.1-development-r2 | `work-flows-2.1-r2` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Авторский разбор FLOW/protocol по delta и нормативам; пакетный unittest | Текст охватывает bootstrap/guard, изменённый интент, Outcome/readback и ошибки установки, handoff true/false и terminal, отдельные hashes flow, риск/gates, coding completion и возвраты с владельцами и пределом; 7/7 OK. Это разбор текста, не live pilot. | 2026-11-10T22:11:18+00:00 |

Локальные результаты и manifest: [development-checks-r2](../3.1/development-checks-r2/). Старые evidence и receipts сохраняются; Testing, Critic, установка, fresh sessions и Delivery этим не подтверждены.

## work-flows-2.1-development-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.1-development-r3 | `work-flows-2.1-r2` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Текстовая сверка FLOW/protocol с delta и новой основной spec, execution-artifacts и live-operation-state; пакетный unittest | Текстовый проход bootstrap, изменения интента, Outcome/readback и ошибки, handoff true/false, terminal, hashes flow, риск/gates, coding completion и возвратов; 7/7 OK. Runtime пакетов, установка и fresh-session pilot не проверены. | 2026-11-10T22:27:41+00:00 |

Исходные логи, manifest и flow hashes доступны локально в `.usw/state/process-integration-sync/`; developer-local state не переносится автоматически. Прежние evidence/receipts сохранены как история.

## work-flows-2.1-development-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-2.1-development-r4 | `work-flows-2.1-r2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Сверка FLOW/protocol, delta и нормативов; пакетный unittest | Flow/protocol побайтово совпадают с source, проверенным r3/C5; delta и main spec эквивалентны, 7/7 OK. Текстовый разбор, без live pilot. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и manifest: `.usw/state/convergence-development/`; прежние entries и receipts остаются историей. Testing/Critic/Delivery отдельно.
