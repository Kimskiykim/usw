# Testing evidence: 1.1

Writer authority: Testing only (AgentMiracle, независимая сессия /root/flow_final_acceptance).

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-1.1-testing-r1 | `work-flows-1.1-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p test_work_delivery_flows.py -v` | Собственный запуск: 7/7 OK, 0.665s; негативные случаи/no-write и независимый перенос обоих пакетов | none в ограниченном scope | 2026-11-10T21:49:21+00:00 |

Ожидания выведены из требований до FLOW/protocol/diff; helper и тесты прочитаны после них.
Граница: локальная проверка текста/артефактов; не Delivery, HUMAN, установка или поведение живой команды. CLI/API моделей не вызывались.

## work-flows-1.1-testing-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-1.1-testing-r2 | `work-flows-1.1-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Собственный пакетный unittest `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p test_work_delivery_flows.py -v`; чтение helper/test и cmp копий | 7/7 OK за 0.567s: текущий контекст, stale все четыре вида, missing/malformed/role/scope/traversal/symlink, no-write, раздельный перенос и разрешение пакетов; helper/protocol копии совпадают. Guard не песочница и не полномочие. | none в ограниченном scope | 2026-11-10T22:15:17+00:00 |

Ожидания зафиксированы до чтения реализации и diff; независимая локальная проверка конкретной редакции. Это не Delivery, HUMAN, установка, fresh-session pilot или утверждение о поведении живой команды.

## work-flows-1.1-testing-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-1.1-testing-r3 | `work-flows-1.1-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Собственный пакетный unittest на текущем source; сопоставление неизменных helper/protocol с ранее проверенными bytes | 7/7 OK, 0.575s; no-write, stale/missing/role/scope/traversal/symlink и перенос пакетов в наборе. Копии helper и protocol равны. Guard не заменяет полномочий или изоляции. | none в ограниченном scope | 2026-11-10T22:30:54+00:00 |

Source изменился после r2: прежняя запись и receipt сохранены как stale, применимость выводов проверена по raw identities. Проверка локальна и не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.

## work-flows-1.1-testing-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-1.1-testing-r4 | `work-flows-1.1-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Собственный пакетный unittest и сравнение helper/protocol с предыдущими reviewed bytes | 7/7 OK за 0.546s на собранном source; stale/missing/role/scope/traversal/symlink, no-write и перенос входят в набор. Копии helper/protocol идентичны; guard не полномочие или изоляция. | none в ограниченном scope | 2026-11-10T22:43:09+00:00 |

Raw локальных checks: `.usw/state/process-convergence-testing/`. Исторические результаты/receipts сохранены как stale. Этот local/text gate не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.
