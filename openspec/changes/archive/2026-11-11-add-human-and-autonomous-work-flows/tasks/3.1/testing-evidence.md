# Testing evidence: 3.1

Writer authority: Testing only (AgentMiracle, независимая сессия /root/flow_final_acceptance).

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-3.1-testing-r1 | `work-flows-3.1-r1` | `usw-source-v1:4cf1405964338e813f388afc0956d6bb676081067e70ad757eea21108aa97736` | Собственный `openspec validate add-human-and-autonomous-work-flows --strict`; независимый canonical manifest и ручная проверка v1 полей; просмотр Development full-suite лога | valid; source совпал, 557 files; контракты/Development IDs и текущие identities согласованы | none в ограниченном scope | 2026-11-10T21:49:21+00:00 |

Development лог /private/tmp/usw-team-flow-repair-unittest.log просмотрен: 318 test entries, 23.383s, OK; полный suite Testing повторно не запускал.
SHA-256 просмотренного лога: `2b7c7ee7adadf1e08b4261cdae8eec8347d2abff6d2a412a6f0aabe326f1d4b6`.
Canonical manifest исключает configured workflow roots; product mutation в памяти меняет manifest. Исторический verification.md не использован как evidence новой редакции.
Граница: локальная проверка текста/артефактов; не Delivery, HUMAN, установка или поведение живой команды. CLI/API моделей не вызывались.

## work-flows-3.1-testing-r2

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-3.1-testing-r2 | `work-flows-3.1-r1` | `usw-source-v1:855a0ef0802ffc73532a401343f83b4b8de353d6ab12971c1802cb9a62533eec` | Собственный `openspec validate add-human-and-autonomous-work-flows --strict`; независимый canonical manifest и проверка v1 записей; просмотр Development suite log | valid, exit 0; independent manifest совпал побайтово, 558 files, source digest текущий. Excluded evidence не входит; старые r1 evidence/receipts stale, historical report сохранён. V1 sections, revisions, IDs, timestamps и разделение ролей проверены. Full suite Development r2: 318 OK за 17.302s, log SHA256 244ef1908e1f3db6bcf75dc875841cd89010f4a1af0f728f46af1c2458a3c6dc; повторно не запускался: одинаковые source и contract, immutable log; отдельно проверены raw hashes flow. | none в ограниченном scope | 2026-11-10T22:15:17+00:00 |

Ожидания зафиксированы до чтения реализации и diff; независимая локальная проверка конкретной редакции. Это не Delivery, HUMAN, установка, fresh-session pilot или утверждение о поведении живой команды.

## work-flows-3.1-testing-r3

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-3.1-testing-r3 | `work-flows-3.1-r1` | `usw-source-v1:3882c0e1a576a1dd55e8550c1f77864551e001c0e199fbd2f3bd343f27bb47d7` | Независимый полный canonical manifest и сравнение с прежним; оба scoped strict validate; анализ текущих Dev entries и suite log | 559 файлов, digest совпадает и manifest равен сохранённому; product delta — только основная spec и ссылка в руководстве. Оба validate valid; актуальные Dev IDs/revisions и уникальность IDs сверены. Full suite Development r4: 318 OK, 19.153s, SHA256 журнала b5daa0f01512e45d2bfd73affa90dae54859676169f132dbe1603a0ac5c74177; повтор не запускался при том же source/contract. Flow hashes проверены отдельно. | none в ограниченном scope | 2026-11-10T22:30:54+00:00 |

Source изменился после r2: прежняя запись и receipt сохранены как stale, применимость выводов проверена по raw identities. Проверка локальна и не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.

## work-flows-3.1-testing-r4

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| work-flows-3.1-testing-r4 | `work-flows-3.1-r1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | Независимый canonical manifest, текущие Dev IDs/revisions, два strict validate и проверка исторического diff; просмотр current Dev full suite | Manifest 558 записей побайтово совпал с Dev; оба validate valid. Сравнение с source3882 показало 9 product путей S08/I13, включая удаление AUD-S08; Dev entries и сохранённые prefixes проверены. Fullsuite Dev r5: 325 OK/21.354s, SHA256 315b9625e740a9c724cdad200052441db381cba84edbea9105eff741f273912a; повторно не запускался. Full historical diff check: 4 whitespace замечания в неизменных исторических файлах, вне доказанного leaf DoD; tracked diff --check отдельно exit 0, весь diff чистым не объявляется. | none в ограниченном scope | 2026-11-10T22:43:09+00:00 |

Raw локальных checks: `.usw/state/process-convergence-testing/`. Исторические результаты/receipts сохранены как stale. Этот local/text gate не подтверждает live team, установку, fresh sessions, recovery, HUMAN или Delivery.
