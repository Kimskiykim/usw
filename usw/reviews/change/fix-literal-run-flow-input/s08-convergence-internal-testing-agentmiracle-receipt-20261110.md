# Internal review receipt: S08 Testing convergence-кандидата

- Gate: `internal`.
- Owner role: `Testing`.
- Subject: `task/fix-literal-run-flow-input/1.1-literal-cli-input`.
- Artifact model: `v1`.
- Reviewed scope: независимый Testing собранного конечного кандидата и установленного `usw-run-flow` в `/Users/leonidkim/.codex/worktrees/usw-convergence-candidate/20261110-retro-team-process`, включая literal input, origin и negative controls, локальные checks, installed read-only flow и доказательства currentness. Это internal gate Testing; итоговый Critic и Delivery отдельно.
- Previous attempt or receipt: [исторический S08-T1 needs_changes](s08-independent-testing-20261110.md); [отчёт этой Testing сессии](s08-convergence-independent-testing-20261110.md) сохраняется как фактический отчёт без всех полей receipt. Оба файла сохранены; этот новый receipt фиксирует internal gate.
- Reviewer: AgentMiracle, независимая Testing сессия `/root/s08_convergence_tester`, назначение `gpt-6.1-terra` / `xhigh`.
- Verdict: `accepted` для указанного Testing scope на приведённых identities.
- Timestamp: 2026-11-10T22:44:41+00:00.
- Contract revision: `s08-c2`.
- Product source identity: `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2`.
- Testing evidence IDs: `test-s08-convergence-identity`, `test-s08-convergence-blackbox`, `test-s08-convergence-local`, `test-s08-convergence-installed-flow`.
- Development evidence IDs: `dev-s08-convergence-v1`, `dev-s08-convergence-v2`, `dev-s08-convergence-v3`, `dev-s08-convergence-v4`.
- Findings: новых blocking findings в проверенном scope нет. Исторический [S08-T1](s08-independent-testing-20261110.md) не воспроизведён на этом source; исторический verdict не переписан.

## Доказательства и пределы

В записанной ранее независимой матрице 139/139 CLI проверок прошли, включая `--` и остальные literal values при всех поддержанных позициях и формах selector; 39/39 инструментированных негативных вызовов не достигали prepare/resolve/write и не читали stdin. Fixture не изменилась. Собственные CLI и layout suites дали 62 и 34 OK; strict validation и tracked `git diff --check` прошли. Сохранённый общий Development suite 325 OK повторно не запускался: canonical manifest product tree из 558 entries побайтно совпал с Development manifest. Полный исторический diff этим tracked `git diff --check` не охвачен.

Установленный skill, resolver и reference до фактического вызова совпали с candidate побайтно; `agents/openai.yaml` также совпал при последующей сверке. Установленный flow `find-literal` с `handoff: false` и точным input `--` исполнил возвращённый Markdown: фактическое чтение нашло две строки, 3 и 5; три файла fixture до и после совпали. Root identity, вызовы, ответ, snapshots и точные hashes перечислены в прежнем отчёте и raw материалах ниже. Предварительное исполнение до фиксации ephemeral identity и последующий полный read-only вызов сохранены раздельно.

Полный raw SHA-256 task contract: `0d3aadd1a9fb8593392433f021a10512311eeb3c698f9216f8fd62e39e55f60a`; raw prefix без нормализации — диапазон bytes `[0, 12171)` до начала anchored `## Milestone log`, SHA-256 `ae25666b935c54d623520076e00d70655e0048939fc17dffce00d425de819472`. До оформления этого receipt повторно сверены source, contract, Testing prefix, Development evidence, исторический receipt, матрица и сохранённые logs; runtime, suites и flow не перезапускались. Новый receipt не подменяет отдельные critic и Delivery gates. Raw `.usw/state/` локальны.

## Reviewed artifact identities

Каждый SHA-256 вычислен по полным raw bytes файла; пути относительно корня проекта, отсортированы по UTF-8 bytes.

| Path | SHA-256 |
|---|---|
| `.usw/state/convergence-development/final.manifest` | `3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` |
| `.usw/state/convergence-development/full-suite.log` | `315b9625e740a9c724cdad200052441db381cba84edbea9105eff741f273912a` |
| `.usw/state/convergence-development/v3/project/docs/notes.md` | `cae7dc76c718215e2dc11ebe6fad8e0c0ebddccac367100974b4742b72ff8bb0` |
| `.usw/state/convergence-development/v3/project/usw.yaml` | `e264cc5dccd8b5019b75975d3ab0a04a82842efb249b06a30ab461038cdf3542` |
| `.usw/state/convergence-development/v3/project/usw/flows/find-literal.md` | `11c74182d643a9e5c48032a4390afa5fe1e976975642173100c4d65f88a87e83` |
| `.usw/state/s08-convergence-testing/actual-answer-identity-first.md` | `fee9c7f8c23fd279981fdf13ae1c5d6fd750673cfd810c93e300b38a0a275d24` |
| `.usw/state/s08-convergence-testing/actual-read-identity-first.json` | `6392a3fc08e80acb43e3373587b8e5556be8263c4c4a495a906268af92de2d62` |
| `.usw/state/s08-convergence-testing/actual-resolve-identity-first.json` | `7159434ba42cd87cccddd87732e425d7ab62acb7c065bc7c07a449f17b73626e` |
| `.usw/state/s08-convergence-testing/after.manifest` | `3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` |
| `.usw/state/s08-convergence-testing/artifact-checks.json` | `882245333a8928f48ea0f31c62554f67f1005dcd2a1ba2fb350f78f346541e9b` |
| `.usw/state/s08-convergence-testing/before-identity.json` | `2675168bf6ac44fb4e221bffa13a7f9c77283e7b773001fa195ad269fe76007a` |
| `.usw/state/s08-convergence-testing/before.manifest` | `3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` |
| `.usw/state/s08-convergence-testing/cli-tests.log` | `62fae2e29e7594325676cbe53e606fe1673c8716497f29b8ff3cc3f38157fbd5` |
| `.usw/state/s08-convergence-testing/diff-check.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/s08-convergence-testing/final-checks.json` | `7fb241784ec2e581ebaf53ee802b0a2826e7e81fdee13a22c25759110bf118ab` |
| `.usw/state/s08-convergence-testing/final.manifest` | `3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` |
| `.usw/state/s08-convergence-testing/fixture-after-identity-first.json` | `265fea37595c214df76a6b2daf134708303985a0c4eee55b045612635b4a3a35` |
| `.usw/state/s08-convergence-testing/fixture-before.json` | `265fea37595c214df76a6b2daf134708303985a0c4eee55b045612635b4a3a35` |
| `.usw/state/s08-convergence-testing/invocation.md` | `2a38da7f91469527e0ca2f8435cc30cd440cf60c5f824bdcdaaf7f0cd7bc8434` |
| `.usw/state/s08-convergence-testing/layout-tests.log` | `b6d1e686b1214a06cc466dc813097f9b3ce8890b0d71159441f688a0a4229ff8` |
| `.usw/state/s08-convergence-testing/matrix-results.json` | `577f3740ba4622e0ecc7461d0a9ee6727a429ee22d223e8ac250880ef7dd3a38` |
| `.usw/state/s08-convergence-testing/matrix.py` | `89c7030fc7ba9bf4593e8708afdb6c85e5b42c0c34c3c9061630ec27afac7f13` |
| `.usw/state/s08-convergence-testing/no-effects.json` | `e5e7e211c404009bbf88c1e751140a7fa0d9de3015114d0bb09d7dde277f36e4` |
| `.usw/state/s08-convergence-testing/no-effects.py` | `c08645ec6ca52c2fe2a5ce1da19341acb9d52de488110fca6afdd81540926db9` |
| `.usw/state/s08-convergence-testing/validate.log` | `cd4f4e26de214275af10c9927da9e5443c1293acdbe47e4288e17c9a959f8137` |
| `openspec/changes/fix-literal-run-flow-input/design.md` | `cc5b1ba2c53db556ce331a7fed7e99157661ae909adf889298709878bac86a86` |
| `openspec/changes/fix-literal-run-flow-input/proposal.md` | `f3b08fc116eae53cb5e776f74c3cba441dfa1963b7f42bf1be04a499b506a933` |
| `openspec/changes/fix-literal-run-flow-input/specs/text-flow-execution/spec.md` | `a9d332d8801adb0e489347fef9c2d6af264f36e529d320a21511954aedd6215d` |
| `openspec/changes/fix-literal-run-flow-input/tasks.md` | `ed57e6002144dcde47c07ef50e7a2eba936a929e9c346336545b26c89484f352` |
| `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/development-evidence.md` | `15a1b67099278b593a6fbb0b6f5a8a18b65c4ca48b9c59dd1ca92f7fa3e1f5c0` |
| `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/task.md` | `0d3aadd1a9fb8593392433f021a10512311eeb3c698f9216f8fd62e39e55f60a` |
| `openspec/changes/fix-literal-run-flow-input/tasks/1.1-literal-cli-input/testing-evidence.md` | `0e8dbd9a4299b2c0f05db3eac7205043bcee525b1fde8e202035a3f2895e0fad` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/text-flow-execution/spec.md` | `cf539f64222d4ecbd780e150f8433ba9d04ca6f528a96548de674b1b2b513aff` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/agents/openai.yaml` | `e700a43c8f55e61cb07a1521bb8426d0afd30f4a69ab4b7af9d5a68fcbeec2ec` |
| `skills/usw-run-flow/references/execution-model.md` | `c7b2683d3854e9690f01e29dbcfda0cd82ddb5999d5e6b4f15c51a0c0e7a74a4` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_orchestrator.py` | `20fce55d8c19ed902ae42c7d75c52433b5a36d1d7b45c117888bb2142ec1c302` |
| `tests/test_package_layout.py` | `ac5e2a9237b32369ee27df6541e3d3e690f6a1fd2b31c9954304dc6032046c98` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/reviews/change/fix-literal-run-flow-input/s08-convergence-independent-testing-20261110.md` | `9f0a05c1b40b0ad0be3217584ebd1f7e552d5143738a192b741a5001620b2fcb` |
| `usw/reviews/change/fix-literal-run-flow-input/s08-independent-testing-20261110.md` | `2fc35f4ff735e2e7c908c307c2f1938b62307c17f19b7b1da3052901f0efa666` |
