# Testing evidence: 2.2

Writer authority: Testing only (AgentMiracle, независимая сессия /root/flow_final_acceptance).

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.2-testing-r1 | `work-flows-2.2-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Сверка docs/profile/process/roles/guardrails; собственная проверка относительных ссылок, LF/whitespace и byte-compare с primary | 60 ссылок существуют; LF/whitespace OK; goal/retro равны primary; модели и финальные критерии сохранены | none в ограниченном scope | 2026-11-10T21:49:21+00:00 |

Профиль ведёт к принятой цели; low/high risk и обязательные gates согласованы. Архивный runtime не предлагается как live validator.
Граница: локальная проверка текста/артефактов; не Delivery, HUMAN, установка или поведение живой команды. CLI/API моделей не вызывались.

## work-flows-2.2-testing-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.2-testing-r2 | `work-flows-2.2-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Сверка руководства, профиля, design/guardrails/roles и целей; проверка ссылок и bytes | 47 относительных локальных ссылок в 9 файлах доступны, LF/trailing whitespace OK; обе цели и ретро совпадают с primary побайтово; модели/effort, low/high risk gates, финальный критик и критерии сохранены; архив не live validator, hash guard не полная проверка. По уточнённому scope change не запускал новую команду: ссылка на подтверждение через координатора, не утверждение о пользовательской цели. | none в ограниченном scope | 2026-11-10T22:15:17+00:00 |

Ожидания зафиксированы до чтения реализации и diff; независимая локальная проверка конкретной редакции. Это не Delivery, HUMAN, установка, fresh-session pilot или утверждение о поведении живой команды.

## work-flows-2.2-testing-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.2-testing-r3 | `work-flows-2.2-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Проверка единственного изменения руководства, 47 ссылок в 10 файлах, LF/whitespace и сравнение трёх документов с primary | Нормативный путь в руководстве указывает на существующую основную spec, которая побайтово соответствует delta; ссылки и формат OK; цель, мандат и ретро совпадают с primary. Остальные ранее рассмотренные профиль/дизайны не изменились. | none в ограниченном scope | 2026-11-10T22:30:54+00:00 |

Source изменился после r2: прежняя запись и receipt сохранены как stale, применимость выводов проверена по raw identities. Проверка локальна и не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.

## work-flows-2.2-testing-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.2-testing-r4 | `work-flows-2.2-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Сопоставление ранее проверенных документов, нормативной ссылки, links/LF/whitespace и primary bytes | 47 ссылок в 10 scoped документах существуют; LF/whitespace OK; goal, мандат и ретро равны primary, canonical guide указывает на main spec; ранее проверенные профиль и design неизменны. Условие о незапуске относится к этому change. | none в ограниченном scope | 2026-11-10T22:43:09+00:00 |

Raw локальных checks: `.usw/state/process-convergence-testing/`. Исторические результаты/receipts сохранены как stale. Этот local/text gate не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.
