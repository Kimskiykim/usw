# Development evidence: 1.1

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| literal-c2-dev-strict | `c2` | `usw-source-v1:f0391ed22b7799980c5f74105bd5b40f446e6c857501586908ae9a84f65ec189` | `openspec validate document-literal-resolver-invocation --strict` | passed | 2026-11-26T01:22:50.585064+00:00 |
| literal-c2-dev-template | `c2` | `usw-source-v1:f0391ed22b7799980c5f74105bd5b40f446e6c857501586908ae9a84f65ec189` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -k test_run_flow_resolve_template_delimits_literal_input -v` | passed | 2026-11-26T01:22:50.624197+00:00 |
| literal-c2-dev-atomic | `c2` | `usw-source-v1:f0391ed22b7799980c5f74105bd5b40f446e6c857501586908ae9a84f65ec189` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -v` | passed | 2026-11-26T01:22:50.678430+00:00 |
| literal-c2-dev-cli | `c2` | `usw-source-v1:f0391ed22b7799980c5f74105bd5b40f446e6c857501586908ae9a84f65ec189` | `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -k test_cli -v` | passed | 2026-11-26T01:22:52.930016+00:00 |
| literal-c2-dev-installed-resolver | `c2` | `usw-source-v1:f0391ed22b7799980c5f74105bd5b40f446e6c857501586908ae9a84f65ec189` | `Read-only installed resolver resolve: three inputs, shared origin, handoff false` | passed | 2026-11-26T01:23:14.389537+00:00 |
| literal-c2-af33-dev-strict | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `openspec validate document-literal-resolver-invocation --strict` | passed | 2026-11-27T01:48:04.399138+00:00 |
| literal-c2-af33-dev-template | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -k test_run_flow_resolve_template_delimits_literal_input -v` | passed | 2026-11-27T01:48:04.467414+00:00 |
| literal-c2-af33-dev-atomic | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -v` | passed | 2026-11-27T01:48:04.512285+00:00 |
| literal-c2-af33-dev-cli | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -k test_cli -v` | passed | 2026-11-27T01:48:06.679768+00:00 |
| literal-c2-af33-dev-full | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `python3 -B -m unittest discover -s tests -v` | passed | 2026-11-27T01:48:25.237967+00:00 |
| literal-c2-af33-dev-installed-resolver | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `Read-only installed resolver resolve: three inputs, shared origin, handoff false` | passed | 2026-11-27T01:48:28.923729+00:00 |

## Факты текущего завершения Development

Для `c2` и Source `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` сохранены шесть записей выше. Исходный RED SHA-256 `711948bddde26c74c5f24466395a100f392ceffcd568b0e522780e1096f5edbc`: проверка шаблона падала до исправления. V1: strict exit 0, template 1/1, atomic 14/14, CLI 14/14, полный набор 330/330; CLI включает положительные literal cases и все три отрицательных случая из контракта. Записи, raw stdout/stderr, три прямых argv/exit/stdout и SHA установленного resolver `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` сохранены в [outcome.json](/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/literal-activation-af33fe9/development-product/outcome.json). Это исторические выполненные проверки, не новые прогоны.

Независимое Testing зафиксировало V2 для трёх входов в [testing-evidence.md](testing-evidence.md), ID `literal-c2-af33-testing-native-v2`; первичные события и ограничения подтверждения текстов отправителя приведены в [Testing Outcome](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-30/run-testing/Outcome.md). Development завершает coding task; отдельные независимая приёмка и Delivery остаются открыты.

## Проверки конечного Source после sync

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| literal-c2-final-dev-strict | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `openspec validate document-literal-resolver-invocation --strict` | passed | 2026-11-29T22:54:54.471891+00:00 |
| literal-c2-final-dev-specs | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `openspec validate --specs` | passed | 2026-11-29T22:54:54.597933+00:00 |
| literal-c2-final-dev-template | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -k test_run_flow_resolve_template_delimits_literal_input -v` | passed | 2026-11-29T22:54:54.638147+00:00 |
| literal-c2-final-dev-atomic | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -v` | passed | 2026-11-29T22:54:54.683461+00:00 |
| literal-c2-final-dev-cli | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -k test_cli -v` | passed | 2026-11-29T22:54:56.849395+00:00 |
| literal-c2-final-dev-full | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `python3 -B -m unittest discover -s tests -v` | passed | 2026-11-29T22:55:15.563303+00:00 |
| literal-c2-final-dev-installed-resolver | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `Read-only installed resolver resolve: three inputs, shared origin, handoff false` | passed | 2026-11-29T22:55:15.659826+00:00 |

Strict: valid; template 1/1, atomic 14/14, CLI 14/14 с положительными literal и тремя отрицательными случаями контракта; полный набор 330/330. Проверка всех спецификаций: 24 passed, 0 failed, предупреждения о длине существующих требований сохранены в stderr. Прямые вызовы установленного resolver (`5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f`) по трём входам возвратили exit 0, исходный input и ожидаемые shared origin/identity. Проверенный установленный SKILL SHA `a6e19c8d6da995945dab156e8c8650162f6196e9ac0de4a516af2d779d2ebd14`. Аргументы, времена, полные stdout/stderr и SHA — [checks.json](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-30/run-final-development/checks.json). V2 на конечном Source остаётся отдельной ответственностью Testing.
