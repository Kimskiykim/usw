# Development evidence — 1.1-pr-policy-source

Writer authority: Development only.

Outcome — PASS для Development V1 на контракте `c2`. Четыре сценария проверены чтением текущего FLOW и постановки. Использованы детерминированные проверки текста и точное сравнение барьеров с HEAD.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| pr-size-v1-strict | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `openspec validate resolve-planning-pr-size-policy-source --strict` | passed | 2026-11-26T01:24:32.941690+00:00 |
| pr-size-v1-usw | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `static 7.2 source scenario: USW Engineering Standards` | passed | 2026-11-26T01:24:32.953737+00:00 |
| pr-size-v1-other-path | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `static 7.2 source scenario: rule at another project path` | passed | 2026-11-26T01:24:32.953778+00:00 |
| pr-size-v1-no-rule | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `static 7.2 source scenario: confirmed absence` | passed | 2026-11-26T01:24:32.953793+00:00 |
| pr-size-v1-unavailable | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `static 7.2 source scenario: known source unavailable` | passed | 2026-11-26T01:24:32.953819+00:00 |
| pr-size-v1-barriers | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `static 7.2 feasibility and step 8 HUMAN barrier readback` | passed | 2026-11-26T01:24:32.964601+00:00 |
| pr-size-v1-unit | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -v` | passed | 2026-11-26T01:24:33.007451+00:00 |
| pr-size-v1-diff | `c2` | `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` | `git diff --check` | passed | 2026-11-26T01:24:33.020499+00:00 |

## Идентификаторы передачи

- Branch `codex/resolve-planning-pr-size-policy-source-candidate`, base `b036a599473b03afd1425d7622ae1ed4944d071f`.
- Canonical Source `usw-source-v1:a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92` (573 записей), исключения `.git`, `.usw`, `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. FLOW имеет отдельный SHA-256.
- Принятый G1 `31299b54a5d7e8776aa5b040a3aa202e1242af39b762b74b448a24c35cf9968e`.
- [Ожидаемые ID, Check, Source и preimages](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2/expected.json) · SHA-256 `d0ad4143fe5af9fc766ca82d778639d98e99d6caf86ef6aa0afca79d7fc1a118`.
- [Наблюдённые результаты и команды](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2/results.json) · SHA-256 `3290d3ce7c745fae3e169765d4559a47c4dfbd64eca46cefaaa0042d4f620526`.
- [Канонический manifest](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2/source-manifest.bin) · SHA-256 `a83cdaaca0a9719d2e4355dffd5a1ab3bd1acecde108f5dbaef8a10392a04a92`.
- [Дифф двух tracked файлов](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2/candidate.diff) · SHA-256 `fd53f7921e49c4b26ad2fc38a2150eb150e9930a3b3053550d7f7be79874e6fc`.

| Путь | Preimage SHA-256 | Candidate SHA-256 |
|---|---|---|
| `tests/test_flow_scenarios.py` | `c84382b8baac86b649a15a6ae7ca87c781e9559cdd0dfb9ccbfb5d8e3f2d7905` | `e26e7d2227cf2b5e25a627f2cdde9bdf9b0094dfd1e7ef3f249f2dbf7cb04e9b` |
| `usw/flows/opsx-intent2spec.md` | `79a16e1eb7077d626e12a0ba8fa5860c058b8cc796de0b379c4b11ebf26dad4b` | `54e983a89805e2148508d1baad0d31389628344cd7f2ff602d975958a6bc49bf` |

Дальше независимые Testing и V2 на точных байтах. V2 должен зафиксировать источник правила на ближайшем необходимом read-only 7.2, отдельную оценку feasibility и применимость согласия перед реализацией. Delivery остаётся открытой.

## Development V1 · r2

Outcome — PASS для Development на новом Source. Удалён тест, который реагировал на переименование заголовка и пропускал ослабление условия полного чтения. Файл тестов побайтно совпадает с HEAD. Сохранённые проверки устойчивых токенов и структуры вошли в 11/11. Исторические строки выше сохраняют прежний Source.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| pr-size-r2-v1-strict | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `openspec validate resolve-planning-pr-size-policy-source --strict` | passed | 2026-11-26T01:34:27.683926+00:00 |
| pr-size-r2-v1-usw | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `static 7.2 source scenario: USW Engineering Standards` | passed | 2026-11-26T01:34:27.684145+00:00 |
| pr-size-r2-v1-other-path | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `static 7.2 source scenario: rule at another project path` | passed | 2026-11-26T01:34:27.684150+00:00 |
| pr-size-r2-v1-no-rule | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `static 7.2 source scenario: confirmed absence` | passed | 2026-11-26T01:34:27.684151+00:00 |
| pr-size-r2-v1-unavailable | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `static 7.2 source scenario: known source unavailable` | passed | 2026-11-26T01:34:27.684153+00:00 |
| pr-size-r2-v1-barriers | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `static 7.2 feasibility and step 8 HUMAN barrier readback` | passed | 2026-11-26T01:34:27.704952+00:00 |
| pr-size-r2-v1-unit | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -v` | passed | 2026-11-26T01:34:27.747170+00:00 |
| pr-size-r2-v1-diff | `c2` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `git diff --check` | passed | 2026-11-26T01:34:27.759765+00:00 |

### Четыре проверенных случая V1

- Источник USW — openspec/context/04-engineering-standards.md:18. FLOW передаёт рабочий каталог текущего проекта и требует указать фактический источник и применённое условие. Engineering Standards задаёт один PR и деление по естественным границам.
- По разрешённой ссылке AGENTS.md применимо docs/release/pull-requests.md. Правило одной независимо откатываемой миграции на PR требует разделить две выполнимые миграции по этой границе и записать фактический источник. Размер и feasibility оцениваются раздельно.
- Fallback доступен только после полного чтения применимых инструкций и отмеченных в них источников о размере. В этом случае фиксируется подтверждённое отсутствие локальной нормы, а оценка опирается на общий объём и естественные границы.
- Если объявленный источник недоступен или остался непрочитанным, результат — Review incomplete. Недоступность файла даёт blocked, нехватка данных даёт decision_required. Причина и непроверенная область сохраняются. Заключение об отсутствии нормы и завершение 7.2 недопустимы.

V1 опирается на чтение точных байтов и детерминированные проверки. Условие полного чтения относится к поведению исполнителя. Независимый V2 на ближайшем нужном реальном read-only 7.2 фиксирует фактически прочитанные источники, ссылку в основании размера, отдельный результат feasibility и применимость согласия на реализацию. В отчёте V2 должны различаться альтернативный путь, подтверждённое отсутствие после полного чтения и известный недоступный источник. Граница HUMAN перед apply проверяется отдельно.

- [Ожидаемые ID и Check](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-r2/expected.json) · SHA-256 `a03a07d31385a3624829fde5d4694ff9b83f2d41d4265ef7d281e304f74f703f`.
- [Результаты V1, команды и точные ссылки](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-r2/results.json) · SHA-256 `6b3e07e1f479d6a2b5f4c52c77560f049a46496776c1c894b4c4511a9d893dfc`.
- [Канонический манифест](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-r2/source-manifest.bin) · SHA-256 `fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd`.
- [Tracked diff](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-r2/candidate.diff) · SHA-256 `13e75fef9f85b5ede5346bbd02bafc3b2f889ee253a76b9942ff796120a3c823`.

## Development V1 · локальный delivery-кандидат

Outcome — PASS на текущем Source. Синхронизировано одно требование с тремя сценариями в `openspec/specs/intent-to-spec-planning/spec.md`. Существовавшая спецификация сохранена побайтно как префикс. Прежний FLOW и шесть файлов c2 сохранены.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| pr-size-delivery-v1-strict-change | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `openspec validate resolve-planning-pr-size-policy-source --strict` | passed | 2026-11-26T01:58:52.646459+00:00 |
| pr-size-delivery-v1-strict-spec | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `openspec validate intent-to-spec-planning --strict` | passed | 2026-11-26T01:58:52.641407+00:00 |
| pr-size-delivery-v1-sync-validation | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `openspec validate --specs` | passed | 2026-11-26T01:58:52.652169+00:00 |
| pr-size-delivery-v1-usw | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `static 7.2 source scenario: USW Engineering Standards` | passed | 2026-11-26T02:00:21.262402+00:00 |
| pr-size-delivery-v1-other-path | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `static 7.2 source scenario: rule at another project path` | passed | 2026-11-26T02:00:21.262947+00:00 |
| pr-size-delivery-v1-no-rule | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `static 7.2 source scenario: confirmed absence` | passed | 2026-11-26T02:00:21.262953+00:00 |
| pr-size-delivery-v1-unavailable | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `static 7.2 source scenario: known source unavailable` | passed | 2026-11-26T02:00:21.262958+00:00 |
| pr-size-delivery-v1-barriers | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `static 7.2 feasibility and step 8 HUMAN barrier readback` | passed | 2026-11-26T02:00:21.262963+00:00 |
| pr-size-delivery-v1-flow-unit | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -v` | passed | 2026-11-26T01:58:52.351403+00:00 |
| pr-size-delivery-v1-unit | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -v` | passed | 2026-11-26T01:59:10.806986+00:00 |
| pr-size-delivery-v1-diff | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `git diff --check` | passed | 2026-11-26T01:58:52.655317+00:00 |

### Статические случаи на текущих байтах

- USW публикует правило в Engineering Standards. 7.2 требует сохранить прочитанный путь и применённое условие одного PR и естественного разбиения.
- В контрпримере c2 AGENTS.md указывает docs/release/pull-requests.md. Лимит — одна независимо откатываемая миграция на PR. Две выполнимые миграции требуют разделения и ссылки на указанное проектом правило.
- После полного чтения применимых инструкций и их ссылок без локального правила фиксируется подтверждённое отсутствие. Оценка опирается на объём и естественные границы.
- Известный источник недоступен или не прочитан. Review incomplete сохраняет причину и непроверенную область. Недоступный файл даёт blocked, нехватка данных — decision_required. Завершение 7.2 и вывод об отсутствии правила в этой ветке исключены.
- Размер и feasibility записываются раздельно. Хвост FLOW от доказанной невыполнимости через общий барьер до шага 8 побайтно совпал с HEAD. Основная спека сохранила прежние требования полным префиксом. Согласие человека перед apply и отдельное согласие на крупную реализацию сохраняются.

Обе strict-цели прошли. Общая валидация спецификаций — 24/24, с предупреждениями в других спецификациях. Полный детерминированный suite — 329/329 при пустом `USW_EVAL_RUNNER`. Отдельный suite по FLOW — 11/11. `git diff --check` — exit 0.

- [Ожидаемые ID и Check](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/expected.json) · SHA-256 `31121b601131b7517a1724dbd4b2cb1e9cfb3ed5a441a13d94eacbf7f86bafb0`.
- [Сырые stdout, stderr и коды выхода](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/commands.json) · SHA-256 `95761fc6e6dcc7086c58e54ce850a7ca1dcbb012069df3401833f9f2e48d3157`.
- [Проверки и источники](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/results.json) · SHA-256 `7b8cd4485a9313c795906d78702243daef0197021efa7ffa455d8a6da1bd25e5`.
- [Канонический manifest](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/source-manifest.bin) · SHA-256 `7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e`.
- [Дифф синхронизации](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/spec-sync.diff) · SHA-256 `a1eec5c0da5af2613a42ac8c8f4c0a52fb0ff8445bbb515eced6a1ce8ab92fb9`.
- [Полный tracked diff](../../../../../.usw/state/development/resolve-planning-pr-size-policy-source/1.1-c2-delivery/candidate.diff) · SHA-256 `264f6bc3d98de2ba4e7c4e54468f934bebd9036348546b81a346ef535085350d`.

Прежнее нативное наблюдение 7.2 имеет собственные Source и вход. Его применимость к delivery-кандидату остаётся предметом независимой точной приёмки. Checkbox открыт. Поставка остаётся отдельным переходом.
