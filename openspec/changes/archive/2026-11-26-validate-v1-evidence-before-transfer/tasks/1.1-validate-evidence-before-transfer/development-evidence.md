# Development evidence — 1.1

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-v1-targeted | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `python3 -m unittest discover -s tests -p 'test_execution_artifact_transfer_contract.py' -v` | passed | 2026-11-19T01:58:09Z |
| dev-v1-full | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T01:58:28Z |
| dev-v1-strict | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `openspec validate validate-v1-evidence-before-transfer --strict` | passed | 2026-11-19T01:58:09Z |
| dev-v1-transfer-positive | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `V1 transfer fixture positive` | passed | 2026-11-19T01:59:54Z |
| dev-v1-transfer-invalid-result | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `V1 transfer fixture invalid-result` | passed | 2026-11-19T01:59:03.387151+00:00 |
| dev-v1-transfer-incomplete | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `V1 transfer fixture incomplete` | passed | 2026-11-19T01:59:03.387221+00:00 |
| dev-v1-transfer-wrong-identity | `c1` | `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` | `V1 transfer fixture wrong-identity` | passed | 2026-11-19T01:59:03.387283+00:00 |

## Изменение и локальная проверка

К исходной спецификации добавлены 17 строк принятой delta. Исходные 274 строки совпадают по байтам с HEAD. Адресный тест добавляет 38 строк и до применения delta завершился с ожидаемым падением `Missing v1 author pre-transfer requirement`. После применения адресный тест прошёл 1/1, полный набор 328/328, strict validation прошла. Проверка пробелов и LF для обоих продуктовых файлов прошла.

- База `6ddb41c5651ff26b99e526db903a7b35c28836c4`.
- SHA-256 `openspec/specs/execution-artifacts/spec.md` — `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f`.
- SHA-256 `tests/test_execution_artifact_transfer_contract.py` — `57b51dd80920d94bd8286d6c68456b13369c079ab6a9048bf2472599541c7685`.

## Изолированная передача V1

Обе роли использовали `EVIDENCE_ROW_RE` из архивного `artifact_contract.py`, SHA-256 `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9`, как диагностический разбор строк. Перед разбором зафиксированы шесть ожидаемых пар ID → Check, `c2` и синтетический source. Обязательный `Timestamp` проверен по колонкам шаблона Development. Артефакт был опубликован для получателя в `ready/positive/development-evidence.md` в 01:59:03 UTC после проверки, SHA-256 `06beafb44f00e4d60d89e48ee42d553f2864e481cb598160f97349c6c63eb8b5`. Независимый получатель подтвердил 6/6 с тем же SHA-256 и принял артефакт в 01:59:54 UTC. В каталоге передачи появился только положительный вход.

| Отрицательный вход | Совпало | Действие автора |
|---|---|---|
| Шесть результатов `exit 0` | 0/6 | Не передан |
| Пропущен `dev-6` | 5/6 | Не передан |
| У `dev-6` другая редакция | 5/6 | Не передан |

Результат `passed` у отрицательных проверок означает, что автор удержал артефакт.

Сырые логи команд, артефакты V1, зафиксированные ожидания и решения автора сохранены локально в `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/`. Эти материалы позволяют перепроверить 0/6, 5/6 и идентичность переданных байтов. Наблюдение относится к изолированной текстовой передаче.

## V1-2 — повторная проверка после V2-1

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-v1-r2-targeted | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `python3 -m unittest discover -s tests -p 'test_execution_artifact_transfer_contract.py' -v` | passed | 2026-11-19T02:09:49Z |
| dev-v1-r2-full | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T02:10:09Z |
| dev-v1-r2-strict | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `openspec validate validate-v1-evidence-before-transfer --strict` | passed | 2026-11-19T02:09:49Z |
| dev-v1-r2-transfer-positive | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `V1 transfer fixture positive` | passed | 2026-11-19T02:10:49Z |
| dev-v1-r2-transfer-invalid-result | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `V1 transfer fixture invalid-result` | passed | 2026-11-19T02:10:12.681997+00:00 |
| dev-v1-r2-transfer-incomplete | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `V1 transfer fixture incomplete` | passed | 2026-11-19T02:10:12.682141+00:00 |
| dev-v1-r2-transfer-wrong-identity | `c1` | `usw-source-v1:44dc28a2a2d8122ed6d0bbcc196a3a177d05b48627182830ad21e9a2f48488a0` | `V1 transfer fixture wrong-identity` | passed | 2026-11-19T02:10:12.682312+00:00 |

V2-1 воспроизвёл две незамеченные тестом подмены. Адресный тест теперь проверяет актуальность обеих identities и допустимость результата в самой норме и её сценариях. Контрольный текст проходит, обе подмены приводят к ожидаемому падению теста. Норма и предыдущие требования сохранены по байтам. Strict прошёл, адресный тест 1/1 и полный набор 328/328.

В новой изолированной передаче после разбора опубликован только вход 6/6. Получатель независимо принял те же байты в 02:10:49 UTC, SHA-256 `06beafb44f00e4d60d89e48ee42d553f2864e481cb598160f97349c6c63eb8b5`. Входы с `exit 0`, отсутствующим ID и чужой редакцией остались у автора (0/6, 5/6, 5/6).

SHA-256 исправленного теста — `5c589137c86f131c4d7ce99a54878383aeb962704a2f9cd88a19e28be6d93da4`.
Локальные первичные материалы повторного V1 и выводы обеих проверок подмены сохранены в `.usw/state/validate-v1-evidence-before-transfer/v1-repair.mJetXMuw/`.

## Development: текущий Source, 2026-11-26

Проверки относятся к текущему Source и `c1`; исторические записи выше сохранены. `passed` для fixture означает результат проверки автора и соответствующее решение о передаче либо удержании; независимая приёмка получателем остаётся отдельным действием Testing. Сырые команды, их результаты, ожидания до разбора, manifest и трассы расположены в `../raw/development/` относительно корня этой изолированной копии. Для воспроизведения использован только `EVIDENCE_ROW_RE.finditer` helper с SHA-256 `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9`; связь с базой и отсутствие локального Git object зафиксированы в `expectations.json`.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-current-targeted | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `python3 -m unittest discover -s tests -p 'test_execution_artifact_transfer_contract.py' -v` | passed | 2026-11-25T23:42:53.445635+00:00 |
| dev-current-full | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-25T23:43:11.488327+00:00 |
| dev-current-strict | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `openspec validate validate-v1-evidence-before-transfer --strict` | passed | 2026-11-25T23:42:53.390915+00:00 |
| dev-current-positive | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `V1 transfer fixture positive` | passed | 2026-11-25T23:43:16.032761+00:00 |
| dev-current-invalid-result | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `V1 transfer fixture invalid-result` | passed | 2026-11-25T23:43:16.033039+00:00 |
| dev-current-incomplete | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `V1 transfer fixture incomplete` | passed | 2026-11-25T23:43:16.033446+00:00 |
| dev-current-wrong-identity | `c1` | `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` | `V1 transfer fixture wrong-identity` | passed | 2026-11-25T23:43:16.033915+00:00 |
