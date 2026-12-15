# Review receipt: S08 independent Testing

- Gate: `internal`
- Owner role: `Testing`
- Subject: `task/fix-literal-run-flow-input/1.1`
- Reviewed scope: независимая black-box проверка установленного CLI, реальная read-only задача через установленный skill, targeted suite и source/contract identity; worktree `/Users/leonidkim/.codex/worktrees/fix-literal-run-flow-input/usw`, HEAD `b2c26c1a4be6c8737cdf2179dcfdaf0a222aff19`.
- Previous attempt or receipt: none, первая Testing попытка для этого source; planning receipts — отдельный gate.
- Reviewer: AgentMiracle, независимая Testing сессия `/root/s08_fresh_tester`.
- Verdict: `needs_changes`.
- Timestamp: 2026-11-10T22:31:24Z
- Artifact model: `v1`.
- Contract revision: `s08-c2`; нормализованный stable checksum `sha256:75659d2d79dce1e78a280991f7520522652854284d066ed8860f6215833aa17f`; raw bytes prefix до anchored heading `sha256:ae25666b935c54d623520076e00d70655e0048939fc17dffce00d425de819472`.
- Product source identity: `usw-source-v1:81d58d6d08752a5d9e63ce0e1a4c89dedb51e8796f83bf135a1c67c0acf7d68b`, 545 entries.
- Evidence IDs: `test-s08-identity`, `test-s08-installed-flow`, `test-s08-blackbox`, `test-s08-targeted`; Development IDs `dev-s08-v1`, `dev-s08-layout`, `dev-s08-suite`, `dev-s08-validate`, `dev-s08-diff`, `dev-s08-artifacts`, `dev-s08-v3`, `dev-s08-freeze` сверены по переданному evidence, не повторены целиком.
- Findings: [S08-T1](../../../../openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/testing-evidence.md), blocking: `--` как input ошибочно становится `missing_input` при допустимом порядке argv. Требуется repair существующей task и свежие проверки на новом source; изменение checkbox принадлежит Development.

## Наблюдения

Точный literal `--experimental-structured` через установленный skill разрешён и возвращён без изменений; Markdown исполнен, получены строки 3 и 5, snapshots равны. Установленные инструкция, script и оба ресурса совпали с source до вызова. Собственная black-box матрица: 38/39; имеющиеся 61 targeted tests прошли и не покрывают выявленную комбинацию позиции origin и literal `--`. Отдельный независимый critic и Delivery не проводились. Запись restricted к Testing evidence, этому receipt и собственной `.usw/state/s08-fresh-testing/`; product, Development, контракты, index и установка не изменялись. Проверка write с закрытой для ввода трубой показывает отказ без ожидания payload; отсутствие resolver calls не инструментировано.

## Reviewed artifact identities

- `openspec/changes/fix-literal-run-flow-input/design.md` — `sha256:cc5b1ba2c53db556ce331a7fed7e99157661ae909adf889298709878bac86a86`
- `openspec/changes/fix-literal-run-flow-input/proposal.md` — `sha256:f3b08fc116eae53cb5e776f74c3cba441dfa1963b7f42bf1be04a499b506a933`
- `openspec/changes/fix-literal-run-flow-input/specs/text-flow-execution/spec.md` — `sha256:a9d332d8801adb0e489347fef9c2d6af264f36e529d320a21511954aedd6215d`
- `openspec/changes/fix-literal-run-flow-input/tasks.md` — `sha256:ed57e6002144dcde47c07ef50e7a2eba936a929e9c346336545b26c89484f352`
- `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/development-evidence.md` — `sha256:d75ea8900856e9f011803b8c714a89bff8adc5112810c41e675d1f03e8679b31`
- `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/task.md` — `sha256:998d3d1453ab2d545f13c81e54799ce96b93993de206c36f76b1c8f9b0542430`
- `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/testing-evidence.md` — `sha256:60f98669e72455540a32daf42615f15807e639c3139b8161ed55d0dc16e71c84`
- `openspec/specs/text-flow-execution/spec.md` — `sha256:cf539f64222d4ecbd780e150f8433ba9d04ca6f528a96548de674b1b2b513aff`
- `skills/usw-run-flow/SKILL.md` — `sha256:8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723`
- `skills/usw-run-flow/scripts/run_flow.py` — `sha256:a1c5062d05d2790c2363ab3f398b3f22589d4fb6a122e04c7b4c573f4d330bd8`
- `tests/test_flow_orchestrator.py` — `sha256:f33aa33397bdae4073368dbdf36a9238396f9d0823a4261acb736bfa426bfa4e`
- `tests/test_package_layout.py` — `sha256:bd900eee9cd7cc0761c729d11878dfab1928bbba2f38469b7aa2940ea2502e19`

## Separate flow identities

- `usw/flows/find-literal.md` в V3 fixture — raw `sha256:d7a969370d7f2463f0bcbd774b98a7f038d456bfd02a817fccba31eaef94c6f5`; excluded из product source. Полный returned Markdown и identity сохранены в raw proof.
- Fixture `docs/notes.md`, `usw.yaml` и `find-literal.md` — отдельные raw hashes в `before.json` и `after.json`, совпадают. Настройки `handoff: false`; persistent handoff не использован.
