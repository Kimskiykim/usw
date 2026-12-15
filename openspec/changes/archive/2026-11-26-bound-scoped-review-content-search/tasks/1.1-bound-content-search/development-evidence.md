# Development evidence — 1.1-bound-content-search

Writer authority: Development only. Доказательства относятся к реализации `c2` в изолированном клоне.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| bound-search-v1-unit | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T02:03:05.973932+00:00 |
| bound-search-v1-strict-change | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `openspec validate bound-scoped-review-content-search --strict` | passed | 2026-11-19T02:03:06.147593+00:00 |
| bound-search-v1-strict-spec | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `openspec validate scoped-review-fix --strict` | passed | 2026-11-19T02:03:06.254368+00:00 |
| bound-search-v1-diff-check | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `git diff --check` | passed | 2026-11-19T02:03:06.267277+00:00 |
| bound-search-v1-development-review | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `independent Development review of exact candidate` | passed | 2026-11-19T02:04:08.791385+00:00 |

Base HEAD `6ddb41c5651ff26b99e526db903a7b35c28836c4`. Canonical Source `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956`, 572 entries, 55010 bytes. Исключены `.git`, `.usw`, configured roots `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`.
Task raw SHA-256 `8ce2b6e1089579d494b62e4c742c1c3b11e73ea674e08b6f2db28567fd77fd58`; отдельно normalized contract SHA-256 `b6c2157b5fa0c6897dea14020b9b1f1fb367fed4db06df51b378b366ee83178b`.

## Проверенные байты

| Путь | SHA-256 |
|---|---|
| `openspec/specs/scoped-review-fix/spec.md` | `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` |
| `usw/flows/review-fix-and-backlog.md` | `c00a683990701e5f82d5fa04e95814418b19b131bd92a886f94076b704fbf0a1` |
| `tests/test_flow_scenarios.py` | `994b7617d4d7e08c36e61116d9faf7ea5ffa53d58ed240ed7fa0a48fe6a3a408` |
| `openspec/changes/bound-scoped-review-content-search/specs/scoped-review-fix/spec.md` | `132651bd4a41f7c338bf7d092b2533614ec935cd99857ed74bfa09a1b02f0009` |
| `openspec/changes/bound-scoped-review-content-search/design.md` | `c6271db6babe62bfd45bd6210dc5753bcd608ff81d54870286c74db24bcb8937` |

Main spec содержит весь блок принятого требования побайтово. Flow исключён из Source и дополнительно проверен по raw SHA. Шаги 3–7 и результат совпадают с `HEAD`. Изменения локализованы в трёх файлах, 34 вставки и 12 удалений.

## Результаты команд

`GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1 OPENSPEC_TELEMETRY=0`, exact cwd локального клона. Адресный тест до реализации упал на отсутствии правила «до чтения содержимого» в шаге 1. После правки прошёл. Один финальный полный прогон — `Ran 327 tests in 18.676s`, `OK`.

| Check | Exit | UTC start → finish | stdout bytes / SHA-256 | stderr bytes / SHA-256 |
|---|---|---|---|---|
| `unit` | 0 | 2026-11-19T02:02:47.188187+00:00 → 2026-11-19T02:03:05.973932+00:00 | 42 / `7b7c0738d0486e8b94fa34ddbcaf15b184094e3bfab9f5aa06a9da4f6d096022` | 50876 / `e35deb85182ce94552ed36b63ad84b8c770b77e51f31c26868209420f1dff0fc` |
| `strict-change` | 0 | 2026-11-19T02:03:05.974315+00:00 → 2026-11-19T02:03:06.147593+00:00 | 53 / `37a52d97b72fa798933109388e3b32ae76dc98b2f87077a9600b0da60978ac10` | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `strict-spec` | 0 | 2026-11-19T02:03:06.147864+00:00 → 2026-11-19T02:03:06.254368+00:00 | 43 / `ca7543325189ac3586a6a2b4d676667e50ff8bff8b0a86253142694e8331684d` | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `diff-check` | 0 | 2026-11-19T02:03:06.254664+00:00 → 2026-11-19T02:03:06.267277+00:00 | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Независимый Development reviewer `/root/bound_search_development_review` проверил итоговый diff, raw flow/tests, совпадение main с delta, неизменные этапы 3–7 и отрицательный stable-token сценарий. Первоначальная двусмысленность разрешения names-only исправлена и перечитана. Итог `passed`, существенных findings нет. Runtime проверяется в отдельной попытке Testing.

## Закрытие 1.1 после внутренней проверки Testing

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| bound-search-close-apply-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `openspec instructions apply --change bound-scoped-review-content-search --json` | passed | 2026-11-19T03:01:11.273121+00:00 |
| bound-search-close-strict-change-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `openspec validate bound-scoped-review-content-search --strict` | passed | 2026-11-19T03:01:11.382789+00:00 |
| bound-search-close-strict-spec-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `openspec validate scoped-review-fix --strict` | passed | 2026-11-19T03:01:11.488398+00:00 |
| bound-search-close-unit-target-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `python3 -m unittest discover -s tests -p test_flow_scenarios.py -k test_scoped_review_fix_has_stable_contract_structure -v` | passed | 2026-11-19T03:01:11.532472+00:00 |
| bound-search-close-unit-full-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T03:01:31.457963+00:00 |
| bound-search-close-diff-check-20261119 | `c2` | `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956` | `git diff --check` | passed | 2026-11-19T03:01:31.472181+00:00 |

До отметки 1.1 сверены все 12 хешей принятой квитанции, канонические строки V1 и V2, фактические цепочки чтения Main, A и B в read-only шагах 1–2 и действующий отрицательный контроль. Снимки 908 объектов совпали. [Принятая квитанция](../../../../../usw/reviews/task/bound-scoped-review-content-search/1.1-bound-content-search/bound-search-c2-internal-testing-native-sealed-20261119.md) · [Проверка DoD перед отметкой](../../../../../.usw/state/opsx-apply/bound-scoped-review-content-search/verify-1.1-fcuie87g/precheck.json)

В `tasks.md` изменён один байт отметки 1.1. OpenSpec вернул `all_done` и 1/1. Адресный тест прошёл 1/1, полный набор 327/327. Strict прошёл для change и основной спецификации. `git diff --check` завершился с кодом 0.

Итоговый Source `usw-source-v1:117b32194a88c68db45fea7d4c8d7715e9892db6c64d8dac8c2b910826978956`. Канонический manifest побайтово совпал с manifest до отметки. Контракт `sha256:b6c2157b5fa0c6897dea14020b9b1f1fb367fed4db06df51b378b366ee83178b`. [Manifest](../../../../../.usw/state/opsx-apply/bound-scoped-review-content-search/verify-1.1-fcuie87g/source-after.bin) · [Команды, выводы и SHA-256](../../../../../.usw/state/opsx-apply/bound-scoped-review-content-search/verify-1.1-fcuie87g/commands.json)

Принятая квитанция Testing сохранена побайтово и закрепляет снимок до отметки 1.1. Текущие `tasks.md` и Development evidence содержат отметку и результаты закрытия. Итоговая приёмка остаётся отдельным этапом.


## Текущий V1 для Source 4f7c6e94 — 26 ноября 2026

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| bound-search-current-v1-unit-20261126 | `c2` | `usw-source-v1:4f7c6e94d29fb0197d90468f00f6b49c07a6157894f95ec9ad3edea8dab8f9e0` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-25T23:01:43.986475+00:00 |
| bound-search-current-v1-strict-20261126 | `c2` | `usw-source-v1:4f7c6e94d29fb0197d90468f00f6b49c07a6157894f95ec9ad3edea8dab8f9e0` | `openspec validate bound-scoped-review-content-search --strict` | passed | 2026-11-25T23:01:44.115437+00:00 |

Первичные stdout/stderr, точные argv, cwd, PID, UTC и hashes: /Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/next-delivery-preflight/product-current-v1/commands.json. Source и защищённые paths до и после: /Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/next-delivery-preflight/product-current-v1. Эти результаты адресованы независимому Testing и не являются V2.
