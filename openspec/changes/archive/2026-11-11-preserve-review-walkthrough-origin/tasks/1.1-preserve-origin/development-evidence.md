# Development evidence: 1.1-preserve-origin

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| `i17-dev-targeted` | `c1` | `usw-source-v1:1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0; raw `.usw/state/i17-development/targeted.log` | 2026-11-11T02:45:59.220568+00:00 |
| `i17-dev-suite` | `c1` | `usw-source-v1:1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741` | `python3 -m unittest discover -s tests -v` | exit 0; raw `.usw/state/i17-development/suite.log` | 2026-11-11T02:46:19.111270+00:00 |
| `i17-dev-strict` | `c1` | `usw-source-v1:1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741` | `openspec validate preserve-review-walkthrough-origin --strict` | exit 0; raw `.usw/state/i17-development/strict.log` | 2026-11-11T02:46:19.889647+00:00 |

Все три проверки выполнялись последовательно на конечном product source после восстановления fixture. Targeted: 9 tests; полный suite: 326 tests; strict: change valid. Подробные start/end UTC, exact commands и exit codes — `.usw/state/i17-development/checks.json`; raw stdout/stderr объединены в соответствующих `.log`. До реализации адресный тест завершился exit 1 из-за отсутствующей local-ветки на исходном flow.

Source: canonical binary `.usw/state/i17-development/source-manifest.bin`, читаемый список `.usw/state/i17-development/source-manifest.txt`, 558 entries; roots исключения: `.git`, `.usw`, `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. Указанный digest — SHA-256 binary manifest. Flow и planning records исключены из source и указаны отдельно ниже.

До восстановления fixture координатор подтвердил отсутствие активных USW root-вызовов в этом worktree; Developer их не запускал. `usw.yaml` до восстановления SHA-256 `15f44784614012edeaccd0cd8eb94396ae441f928b8fdd96cf21f418586b251f`, после восстановления точных before bytes — `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6`; diff fixture отсутствует. Defaulttrue init/Show/Resume не запускались.

Контракт `c1`: полный raw task bytes `[0,9054)` SHA-256 `da2a5b13b98a33bf417214c6417a916a5ad38c7d6b4f208ed7b6bca3f18810a5`; raw prefix до `## Milestone log` `[0,8686)` SHA-256 `137c06b68d7aa3a176f1224e3f71866648c0f8d126e7772d7e8d4cca0ca79b9a`; normalized contract prefix `rstrip()+LF` SHA-256 `6eb23290958376c9e32e88bee76dfd7e3173946af5e5fe77587a51df2b438abe`. Это разные identities; revision не изменён.

Карточка AUD-I17 остаётся backlog: evidence-read и структура opsx-intent2spec открыты. Runner и SKILL не изменены; behavior eval и LLM CLI/API не запускались. Независимая V2 и HUMAN gate не пройдены этим evidence.

## Raw identities

SHA-256 полных bytes, project-relative paths; planning receipt не изменялся.

| Path | SHA-256 |
|---|---|
| `AGENTS.md` | `9e4bd0b0e2a3821a6cb80108e6b089f9499c6999f36072e8099a6b316e8688a8` |
| `GIGACODE.md` | `605a3e660f3d6dc06d0a6d5249e270d985a91b4cd8231986734c92bd9ff4c2ed` |
| `docs/goals/usw-improvement-next.md` | `53b1bdf58c72e914a83984a0ddd695ebcecf71e8939e56e7b0b16ddc68e1ba0f` |
| `docs/goals/usw-product-and-process.md` | `9ea241886921a63639bb7a14545b49501aa6565ca454181954b2290048b058da` |
| `docs/retrospectives/2026-11-11-usw-improvement.md` | `df8c66db60c1dbb1dfa6cc9036096e7a34c365ca83119c0379c0d0c9f1844623` |
| `openspec/changes/preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `da2a5b13b98a33bf417214c6417a916a5ad38c7d6b4f208ed7b6bca3f18810a5` |
| `openspec/context/00-start-here.md` | `7418aba4c9d012e221fac858a232b9c753621fe83b62f572ce2ed2d4ff3bfe4c` |
| `openspec/context/01-product-context.md` | `5255144617f3508b75668add3d270a87163c79fa59e651cd386f0332bfb9554c` |
| `openspec/context/02-domain-glossary.md` | `9002400a5ceac2a512f36df891be9c02578e09306df728333953c985890c45a4` |
| `openspec/context/04-engineering-standards.md` | `7a67f5511dc60ba47cc1701a788bba91b20172e88fc7e08ff8cb72959a75a009` |
| `openspec/context/07-anti-patterns.md` | `b00b89473447e6049d0f175227715f94e2fa5d92f09ff805d70c131b381c3806` |
| `openspec/context/08-process-conventions.md` | `b67958fa9d76909c9ae2a3f540eb69040f6318862433695a12209452d4809ded` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/flow-examples/spec.md` | `f36b94b953a1328b71367e3a41de3c9b9bc29808556df390a0a6c1fa0199525c` |
| `openspec/specs/live-operation-state/spec.md` | `e6fe4caa5dd4ad1d6336aa0b9cf2f1160603bd641ef59b9e07aafd3e638f92d3` |
| `openspec/specs/local-custom-flows/spec.md` | `b13b2d071e1aa664733aad6ed4be21f4c2d67bb722923a1103fdfa4ed7a40449` |
| `openspec/specs/text-flow-execution/spec.md` | `cf539f64222d4ecbd780e150f8433ba9d04ca6f528a96548de674b1b2b513aff` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_orchestrator.py` | `20fce55d8c19ed902ae42c7d75c52433b5a36d1d7b45c117888bb2142ec1c302` |
| `tests/test_flow_scenarios.py` | `95dde7afe5b806412ef6f914d2ed5bc37365389eda3d40dabb773076dbfe0b48` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/BACKLOG.md` | `c80637ef6a700cc54a939a0bf99b345391de06e3e644236bd20d9c8a91ea7cf2` |
| `usw/backlog/AUD-I17.md` | `b57c9f6f13a5198402c4f01fd54e08530845ea842b4007b750bc5963400974b5` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `usw/reviews/change/preserve-review-walkthrough-origin/i17-planning-c1-internal-review-agentmiracle-20261111.md` | `ced8ee3bf54eb811217a0714a4ae84fdd80865e66b74c5c58eecd4608fe89005` |

## Raw logs

| Path | SHA-256 |
|---|---|
| `.usw/state/i17-development/checks.json` | `7410f071591cb76f7bfbc81f4faaf4ef3753f916fd429b632494cfb41c1c744e` |
| `.usw/state/i17-development/source-manifest.bin` | `1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741` |
| `.usw/state/i17-development/source-manifest.txt` | `1a48a1a0c083b63f022d34d93bbd810650e95287262507b82f508e584b33d118` |
| `.usw/state/i17-development/strict.log` | `71de9b5874dc34b7c04bd20265956d4fbbc4447e282ae489b87d0bd456e46292` |
| `.usw/state/i17-development/suite.log` | `d5ae5ffaceec4066c15494ff84431d2ba2f517ec01293f485647939a2962d737` |
| `.usw/state/i17-development/targeted.log` | `4449a831f90bc34e679bd923a031dfd750efddd60685ff2f2109e9a17013c527` |

После создания evidence Development checkbox 1.1 отмечен; OpenSpec apply подтвердил `all_done`, 1/1. Финальный raw `openspec/changes/preserve-review-walkthrough-origin/tasks.md` SHA-256 `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27`. Повторный manifest побайтно совпал с сохранённым. Это completion Development, не независимая приёмка.

## Development V1 после host base refresh

Предыдущие entries сохранены побайтно; из-за смены source они stale. Все обязательные V1 выполнены заново для собранного кандидата; повторного использования отдельных прежних результатов как current нет. HEAD `fe2b8cdc0f8c3f269b08dc9249f4d245e2c41058`.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| `i17-refresh-dev-targeted` | `c1` | `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0; raw `.usw/state/i17-development-refresh/targeted.log` | 2026-11-11T11:01:09.508891+00:00 |
| `i17-refresh-dev-suite` | `c1` | `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` | `python3 -m unittest discover -s tests -v` | exit 0; raw `.usw/state/i17-development-refresh/suite.log` | 2026-11-11T11:01:30.985176+00:00 |
| `i17-refresh-dev-strict` | `c1` | `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` | `openspec validate preserve-review-walkthrough-origin --strict` | exit 0; raw `.usw/state/i17-development-refresh/strict.log` | 2026-11-11T11:01:32.591614+00:00 |

Targeted: 9 tests; полный suite: 326 tests; strict: change valid. В `.usw/state/i17-development-refresh/checks.json` записаны start/end UTC, точные команды и exits; соответствующие raw logs объединяют stdout и stderr. Код, flow, main spec и карточка этим этапом не изменялись.

Canonical manifest: `.usw/state/i17-development-refresh/source-manifest.bin`, SHA-256 `949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621`, 558 entries; читаемый список `source-manifest.txt`. Исключённые roots: `.git`, `.usw`, `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. Повторно построенный manifest совпал побайтно.

Контракт `c1`: полный raw task `[0,9337)` SHA-256 `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c`; полный raw prefix `[0,8686)` SHA-256 `137c06b68d7aa3a176f1224e3f71866648c0f8d126e7772d7e8d4cca0ca79b9a`; normalized prefix `rstrip()+LF` SHA-256 `6eb23290958376c9e32e88bee76dfd7e3173946af5e5fe77587a51df2b438abe`. Milestone добавлен; стабильный контракт не менялся.

Проверены raw identities ниже. Две runtime-копии FLOW побайтно совпали с проектным FLOW; это не оценка сопоставимости runtime ко всему новому source. Fixture и его конфигурация только прочитаны; root `usw.yaml` восстановлен и не изменялся. Независимый Testing оценивает существующие runtime observations отдельно; V2 и Delivery этой записью не принимаются.

| Path | SHA-256 raw |
|---|---|
| `.usw/state/i17-development-refresh/checks.json` | `1cc5f915cd2d8f8f8767c3e24729ce019d965419d39ae9579e60e628fde65708` |
| `.usw/state/i17-development-refresh/source-manifest.bin` | `949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` |
| `.usw/state/i17-development-refresh/source-manifest.txt` | `172555b92de4b3dff481c546924fa0a484dac85dc77ba1a438bba66634ecb627` |
| `.usw/state/i17-development-refresh/strict.log` | `71de9b5874dc34b7c04bd20265956d4fbbc4447e282ae489b87d0bd456e46292` |
| `.usw/state/i17-development-refresh/suite.log` | `98c7c5b71f6f06226028c7100b6f844ae7394e82653c472159885aff06573862` |
| `.usw/state/i17-development-refresh/targeted.log` | `543ab02bb11b167a6c72e3e435641d7b3eb8bd1f39fc23a9e8330be18124d670` |
| `.usw/state/i17-v2-testing/runtime-project/.usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `.usw/state/i17-v2-testing/runtime-project/fixtures/origin-review.md` | `6864f0361fbc5997259858f53651a4be380c61fa2e60835f71928066f2d2e172` |
| `.usw/state/i17-v2-testing/runtime-project/usw.yaml` | `ea2d6407b66ffc44a7c0b23f1866c916c074f3516bab974b2d37017c83cfaa26` |
| `.usw/state/i17-v2-testing/runtime-project/usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/local-custom-flows/spec.md` | `b13b2d071e1aa664733aad6ed4be21f4c2d67bb722923a1103fdfa4ed7a40449` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_scenarios.py` | `95dde7afe5b806412ef6f914d2ed5bc37365389eda3d40dabb773076dbfe0b48` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/backlog/AUD-I17.md` | `b57c9f6f13a5198402c4f01fd54e08530845ea842b4007b750bc5963400974b5` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |

После создания новых current entries checkbox 1.1 отмечен; OpenSpec apply readback: `all_done`, 1/1. Финальный raw `tasks.md` SHA-256 `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27`. Повторный manifest совпал побайтно. Это только Development completion.
