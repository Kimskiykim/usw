# Development evidence: 3.1

Writer authority: Development only (AgentMiracle).

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-3.1-development-r1 | `work-flows-3.1-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Scoped openspec validate --strict; полный unittest; canonical source manifest; ручная проверка v1 fields | valid; 318 тестов OK за 23.383s; 557 product files; четыре leaf contracts имеют обязательные sections; без backfill | 2026-11-10T21:46:47+00:00 |

Границы: авторская локальная проверка, не Testing/Delivery и не живой запуск команды.

## work-flows-3.1-development-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-3.1-development-r2 | `work-flows-3.1-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Scoped openspec validate --strict; полный unittest; manifest и отдельные hashes; ручной осмотр v1 sections | validate exit 0; полный unittest exit 0, 318 OK / 17.302s; source 558 файлов; четыре leaf имеют v1 sections/IDs/revisions и раздельные evidence. Добавление workflow evidence не меняет source. Проверки локальные; зависимость от завершения 2.2 не подтверждена. | 2026-11-10T22:11:18+00:00 |

Локальные результаты и manifest: [development-checks-r2](../3.1/development-checks-r2/). Старые evidence и receipts сохраняются; Testing, Critic, установка, fresh sessions и Delivery этим не подтверждены.

## work-flows-3.1-development-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-3.1-development-r3 | `work-flows-3.1-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | После разрешения зависимости 2.2: scoped OpenSpec validate; ручная сверка v1 sections/revisions, актуального Development evidence и флагов 1.1/2.1/2.2; повторный расчёт source | validate exit 0; зависимость 2.2 закрыта Development. Повторно использован фактический полный unittest r2: 318 OK / 17.302s, тот же source и контракты, product bytes не менялись; manifest 558 файлов и отдельные flow hashes сохранены. Workflow records исключены из source. Результат не является Testing, Critic, live pilot или Delivery. | 2026-11-10T22:13:49+00:00 |

[Фактические журналы и manifest r2](development-checks-r2/); r2 и прежние записи сохранены.

## work-flows-3.1-development-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-3.1-development-r4 | `work-flows-3.1-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Scoped strict validate основной spec и change; полный unittest; canonical manifest, hashes flow и ручная проверка v1 sections/IDs/revisions | Обе strict validations valid exit 0; полный unittest 318 OK / 19.153s exit 0; manifest 559 файлов; purpose и 6 requirement blocks полностью соответствуют delta. Проверены v1 sections и актуальные Development entries; evidence и flow исключены из source и их bytes учитываются отдельно. Testing/Critic/Delivery отдельно. | 2026-11-10T22:27:41+00:00 |

Исходные логи, manifest и flow hashes доступны локально в `.usw/state/process-integration-sync/`; developer-local state не переносится автоматически. Прежние evidence/receipts сохранены как история.

## work-flows-3.1-development-r5

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| work-flows-3.1-development-r5 | `work-flows-3.1-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Три change strict validate, process main spec strict validate, полный unittest, manifest, hashes и v1 sections | Все change и process spec valid; один общий полный прогон 325 OK; manifest 558 записей, исключение workflow evidence проверено; six process requirement blocks равны delta; четыре контракта имеют v1 sections. Flow hashes сохранены отдельно. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и manifest: `.usw/state/convergence-development/`; прежние entries и receipts остаются историей. Testing/Critic/Delivery отдельно.
