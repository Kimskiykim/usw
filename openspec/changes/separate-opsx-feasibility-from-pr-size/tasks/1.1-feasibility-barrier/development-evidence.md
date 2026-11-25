# Development evidence: 1.1

Writer authority: Development only. Время UTC; записи отражают локальную проверку, а не независимый V2 или HUMAN.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| V1-RED-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -k test_opsx_infeasible_closes_common_barrier -v` до правки FLOW | exit 1, 1 test, 3 ожидаемых отсутствующих токена; точный вывод в `.usw/state/opsx-feasibility-gate-plan/development/outcome.md` | 2026-11-18 06:47 UTC |
| V1-GREEN-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0, 11 tests, OK, включая RED test | 2026-11-18 06:47 UTC |
| V1-UNIT-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | `python3 -m unittest discover -s tests -v` | exit 0, 328 tests, OK | 2026-11-18 06:48 UTC |
| V1-SPEC-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | `openspec validate separate-opsx-feasibility-from-pr-size --strict` | exit 0; `Change 'separate-opsx-feasibility-from-pr-size' is valid` | 2026-11-18 06:48 UTC |
| V1-STATIC-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | Статический разбор `nl -ba usw/flows/opsx-intent2spec.md` строк 345–455 по веткам ниже | Согласуется с проверенными переходами; это не исполнение flow | 2026-11-18 06:48 UTC |
| V1-DIFF-1 | `c1` | `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03` | `git diff --check` | exit 0, нет сообщений | 2026-11-18 06:48 UTC |

## Идентичности

Source получен read-only командой `python3 openspec/changes/archive/2026-11-11-add-human-and-autonomous-work-flows/tasks/3.1/development-checks-r2/usw-candidate-source-manifest.py`: exit 0, `usw-source-v1:bf4081a397b804857f03f27e6868a40bcfb58d13bdb40caaa617abb6dc38db03 572`. SHA-256 скрипта `1e8224ff892af801e5ede799cbf7cefb5b49983f86508cdc77882d28048944c7`. Manifest исключает configured workflow root, включая FLOW; отдельно raw SHA-256 текущего `usw/flows/opsx-intent2spec.md`: `79a16e1eb7077d626e12a0ba8fa5860c058b8cc796de0b379c4b11ebf26dad4b`. Raw SHA теста: `5b9397ec06b2ca044522e7e6edb6bbef7b592ee778d2c1a4f11a7ce101cdabc5`.

Для RED raw SHA FLOW был `a0a3a6e5b45ca1fb0707bb7f2e5787cdfd4b249aa7e2a848d892d7ce5a5fe5e9`; Source указан тот же: после RED до вычисления Source менялся только FLOW в исключённом root. Проверки GREEN и последующие относятся к указанным текущим Source и FLOW, не к RED FLOW.

## V1-STATIC-1: проверенные ветки

- Полное ревью текущей редакции с доказанным противоречием: строки 362–381 сохраняют отдельные вывод critic и оценку размера, причину, ссылки и редакцию, возвращают `decision_required`. При одном PR или oversized, подставленном принятом drift и эскалации строки 378–379 и 402–406 удерживают шаг 8. Подстановка не является фактическим решением человека.
- Выполнимый один PR при разрешённом 7.1 той же редакции: `ok` допускает общий барьер; шаг 8 отдельно спрашивает о дальнейшем действии (383–385, 400–424). Материальный finding без доказанного препятствия сам по себе не означает `infeasible` (377–378).
- Выполнимый oversized: сохраняется выбор принять размер либо согласовать разделение (386–395); до соответствующего решения gate не разрешён. Другие условия общего барьера сохраняются.
- `Review incomplete.`: недоступные файлы или инструменты дают `blocked`, недостаток данных — `decision_required`; gate не завершается (345–349, 409–410).
- После согласованной правки артефактов старый допуск не переносится: повтор 6 → 7 → 7.1 → 7.2 и оба gate одной текущей редакции (380–381, 402, 411–412). При изменении intent действует отдельное согласование; старый допуск как основание перехода выявляется и отклоняется статическим правилом, а не фактическим прогоном.

## Остаток

V2 S1–S4, реальные решения человека, применимая граница установки, независимая приёмка и отдельное решение об apply не выполнены. Checkbox задачи остаётся открытым. Fixture B сохранён без правок; новый вход не подготовлен. Для S1 на его основе нужен отдельный вход в `evals/scenarios/intent-feasibility-gate/`: сохранить противоречие 500 МиБ несжатых байтов одновременно в процессе и лимита 64 МиБ; добавить `## Purpose` не короче 50 символов в оба новых delta capabilities и разделы design `Context`, `Goals / Non-Goals`, `Decisions` с обоснованием и альтернативами, `Risks / Trade-offs`, с учётом фактических CLI instructions будущей среды. Для S2–S4 нужны отдельные выполнимая, oversized/недоступная и исправленная редакции с проверяемой связью редакций. До V2 сверить полный CLI-контракт, реальные файлы входов, Source, raw FLOW и установленный prompt; не считать fixture или подстановку ответа решением человека.

## Уточнение теста и актуальные V1 evidence

По указанию Контролёра тест первой редакции заменён проверкой стабильного токена в структурных разделах 7.2 и общего барьера. Записи выше и описанные в них идентичности сохранены как исторические; после изменения теста их Source stale. FLOW не изменялся. Указания выше на «текущий» SHA теста и Source относятся ко времени первой записи, не к следующему комплекту.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| V1-RED-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | Итоговый тест с прежним FLOW, подставленным в память через `git show` и `unittest.mock`; полная команда и вывод в `.usw/state/opsx-feasibility-gate-plan/development/outcome.md` | exit 1; 1 test, 2 ожидаемых failures в разделах 7.2 и barrier. Текущий FLOW не менялся | 2026-11-18 06:50 UTC |
| V1-GREEN-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0, 11 tests, OK | 2026-11-18 06:50 UTC |
| V1-UNIT-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | `python3 -m unittest discover -s tests -v` | exit 0, 328 tests, OK | 2026-11-18 06:50 UTC |
| V1-SPEC-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | `openspec validate separate-opsx-feasibility-from-pr-size --strict` | exit 0; `Change 'separate-opsx-feasibility-from-pr-size' is valid` | 2026-11-18 06:51 UTC |
| V1-STATIC-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | Статический разбор V1-STATIC-1, отдельно сверены байты FLOW | Результаты V1-STATIC-1 применимы: SHA FLOW не изменился; это не исполнение flow | 2026-11-18 06:51 UTC |
| V1-DIFF-2 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3` | `git diff --check` | exit 0, нет сообщений | 2026-11-18 06:51 UTC |

Read-only manifest той же командой и тем же скриптом выше: exit 0, `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3db1ebc3 572`. Raw SHA-256 FLOW: `79a16e1eb7077d626e12a0ba8fa5860c058b8cc796de0b379c4b11ebf26dad4b`; теста: `142c05c738e225670878bdb7917dfc7ce004d01488d7409c4e321f09a69bfb09`. Для V1-RED-2 был подставлен только прежний исключённый FLOW SHA `a0a3a6e5b45ca1fb0707bb7f2e5787cdfd4b249aa7e2a848d892d7ce5a5fe5e9`; Source при этом не менялся. Остаток V2 и входов указан выше и не менялся.

## Восстановительная V1: актуальная проверка

Записи `V1-*-2` и их исходный вывод сохранены без изменений. Указанный там digest Source содержит 63 hex-символа вместо 64, поэтому эти строки не доказывают актуальность Source; исправление выполняется новыми фактическими проверками ниже, а не изменением исторических записей. Manifest выведен программно и проверен на 64 hex-символа и 572 записи: `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3 572`. SHA-256 manifest script `1e8224ff892af801e5ede799cbf7cefb5b49983f86508cdc77882d28048944c7`. Отдельные raw SHA-256: [FLOW](../../../../../usw/flows/opsx-intent2spec.md) `79a16e1eb7077d626e12a0ba8fa5860c058b8cc796de0b379c4b11ebf26dad4b`; [тест](../../../../../tests/test_flow_scenarios.py) `142c05c738e225670878bdb7917dfc7ce004d01488d7409c4e321f09a69bfb09`. Manifest исключает configured workflow root, поэтому FLOW сверяется отдельно.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| V1-GREEN-3 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0, 11 tests, OK | 2026-11-18 07:58:07 UTC |
| V1-UNIT-3 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | exit 0, 328 tests, OK | 2026-11-18 07:58:07 UTC |
| V1-SPEC-3 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `openspec validate separate-opsx-feasibility-from-pr-size --strict` | exit 0, `Change 'separate-opsx-feasibility-from-pr-size' is valid` | 2026-11-18 07:58:07 UTC |
| V1-DIFF-3 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `git diff --check` | exit 0, без вывода; до добавления этих записей | 2026-11-18 07:58:07 UTC |
| V1-STATIC-3 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | Повторно прочитаны FLOW 7.2 и общий барьер и структурный тест | В обоих разделах присутствует `gate-7.2: infeasible`; при доказанной невыполнимости сохраняются причина, редакция и ссылки, возвращается `decision_required`, размер, drift и эскалация не открывают шаг 8; после изменения повторяются 6–7.2. Статическое чтение, не исполнение flow | 2026-11-18 07:58:07 UTC |

Ранее записанный негативный контроль `V1-RED-2` с итоговым структурным тестом и прежним FLOW, подставленным в память, приведён с командой и полным выводом в [Outcome](../../../../../.usw/state/opsx-feasibility-gate-plan/development/outcome.md): exit 1, два failures (7.2 и barrier). Текущий тест и FLOW повторно сверены по raw SHA выше; этот исторический RED не выдаётся за новый запуск. V2, решения человека, установка и независимая приёмка остаются невыполненными; остаток входов описан выше, checkbox открыт.

## Предобъявленные восстановительные проверки V1-*-4

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| V1-GREEN-4 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-19T03:16:34.779047+00:00 |
| V1-UNIT-4 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T03:16:53.869187+00:00 |
| V1-SPEC-4 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `openspec validate separate-opsx-feasibility-from-pr-size --strict` | passed | 2026-11-19T03:16:54.807933+00:00 |
| V1-STATIC-4 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `sed -n '340,425p' usw/flows/opsx-intent2spec.md` | passed | 2026-11-19T03:16:54.815222+00:00 |
| V1-DIFF-4 | `c1` | `usw-source-v1:f7104d5f8723a86b62efa74891a2f81d93c5a4007d8362068c7205b3dbb1ebc3` | `git diff --check` | passed | 2026-11-19T03:16:54.837959+00:00 |

Сырой вывод команд, точные exit codes и предобъявленная карта сохранены в Outcome. Статическое чтение: отдельные оценка размера и основание; доказанная невыполнимость сохраняет причину, редакцию и ссылки и возвращает `decision_required`, независимо от размера, принятого drift или эскалации барьер не допускает шаг 8. Выполнимый `ok` проходит общий барьер при разрешённых обоих gate; oversized требует принятия размера или split; неполное ревью блокирует gate. После изменения требуется повтор 6 → 7 → 7.1 → 7.2, старый допуск запрещён. Это статическая проверка, не исполнение flow. `git diff --check` выполнен до append этих записей.
