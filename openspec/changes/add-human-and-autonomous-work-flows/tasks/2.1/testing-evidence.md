# Testing evidence: 2.1

Writer authority: Testing only (AgentMiracle, независимая сессия /root/flow_final_acceptance).

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.1-testing-r1 | `work-flows-2.1-r2` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Независимый разбор конечных FLOW/protocol по delta, execution-artifacts и live-operation-state | Bootstrap, feedback loops, риск-приёмка, self-update и остановки согласованы | none в ограниченном scope | 2026-11-10T21:49:21+00:00 |

Проверены возвраты planning→Analyst, дефект→та же coding task/new attempt, новое требование→Analyst/revision/согласие на новый scope; владельцы, выходы и лимиты явны.
Проверены Outcome/readback старого root до external install, fresh coordinator/workers до acceptance/commit, partial install, Outcome error, handoff false/true и terminal parent.
HUMAN сохранён; full artifact validation отличена от hashes; flow identities проверяются отдельно; coding checkbox не означает Testing/Delivery.
Граница: локальная проверка текста/артефактов; не Delivery, HUMAN, установка или поведение живой команды. CLI/API моделей не вызывались.

## work-flows-2.1-testing-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.1-testing-r2 | `work-flows-2.1-r2` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Независимый разбор обоих FLOW и общего protocol по заранее выведенной матрице, delta и normative specs; пакетный unittest | Текст покрывает bootstrap/guard, stale intent, generic handoff, Outcome/readback, ошибки и прерванную установку, handoff false/true и terminal, отдельные artifact hashes, risk gates, checkbox и три возврата с владельцами/пределом; 7/7 OK. Текстовая проверка, не live execution. | none в ограниченном scope | 2026-11-10T22:15:17+00:00 |

Ожидания зафиксированы до чтения реализации и diff; независимая локальная проверка конкретной редакции. Это не Delivery, HUMAN, установка, fresh-session pilot или утверждение о поведении живой команды.

## work-flows-2.1-testing-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.1-testing-r3 | `work-flows-2.1-r2` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Побайтовое сопоставление 6 требований delta с основной spec и прежними reviewed flow/protocol; собственный пакетный unittest | Требования совпадают; reviewed flow/protocol/helper и стабильные контракты не изменились. Прежний текстовый разбор повторно оценён на текущем source, но старое evidence остаётся stale; пакетные 7/7 OK. Живое исполнение не проверялось. | none в ограниченном scope | 2026-11-10T22:30:54+00:00 |

Source изменился после r2: прежняя запись и receipt сохранены как stale, применимость выводов проверена по raw identities. Проверка локальна и не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.

## work-flows-2.1-testing-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-2.1-testing-r4 | `work-flows-2.1-r2` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Сверка delta/main и raw identities прежнего разбора, повтор пакетного unittest | Основная spec совпадает с delta по всем 6 требованиям; reviewed FLOW/protocol/helper и stable contract неизменны, прежний trace заново оценён для собранной редакции; package 7/7 OK. Предыдущее evidence остаётся stale. | none в ограниченном scope | 2026-11-10T22:43:09+00:00 |

Raw локальных checks: `.usw/state/process-convergence-testing/`. Исторические результаты/receipts сохранены как stale. Этот local/text gate не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.
