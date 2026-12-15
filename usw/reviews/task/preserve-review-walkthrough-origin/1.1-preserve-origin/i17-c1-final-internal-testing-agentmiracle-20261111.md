# Internal Testing review: preserve-review-walkthrough-origin / 1.1-preserve-origin

- Gate: `internal`
- Owner role: `Testing`
- Subject identity: `task/preserve-review-walkthrough-origin/1.1-preserve-origin`
- Artifact model: `v1`
- Contract revision: `c1`
- Product source identity: `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621`
- Reviewed scope: конечный контракт c1, delta, main spec, flow, test и карточка; V1 и независимая V2 на указанном candidate после refresh.
- Previous attempt: частичные Testing observations на source `usw-source-v1:1855397cd77e6c7149f00e05f18cd469dbab46b2172d540488a726e45dbdf741`, включая исторический `decision_required`; accepted task receipt ранее не создавался. Planning receipt указан в таблице и относится к change, не является task-вердиктом.
- Reviewer: `AgentMiracle` — независимый Testing reviewer.
- Verdict: `accepted`
- Timestamp: `2026-11-11T12:49:10.314553+00:00`
- Evidence IDs: `i17-refresh-dev-targeted`, `i17-refresh-dev-suite`, `i17-refresh-dev-strict`, `i17-v2-final-comparability`.
- Findings: подтверждённых findings нет; оценка и факты — `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md`, entry `i17-v2-final-comparability`.

## Основание

Текст flow выбирает selector по уже разрешённому origin и сохраняет вход и slug; delta, main spec и test соответствуют. Детерминированный resolver и textual review охватывают четыре сценария из leaf, включая alias `-l` по контракту skill; alias отдельно моделью не запускался. Сохранённый реальный local runtime после явного решения человека выдал `--local` с тем же review и slug; команда не исполнялась. Shared сверена по тексту и resolver, отдельного model runtime shared не заявляем.

Предыдущие Testing entries на другом source stale. Их наблюдения сопоставлены в новой current entry: полный manifest из 558 записей изменился только по двум учётным I13 файлам; сохранены 27 runtime файлов и совпадают исходный FLOW, skill/runner, review и условия. Весь diff двух изменённых product-файлов рассмотрен, а не выведен результат по частичному dependency analysis. Development заново выполнил V1 для current source: 9/9, 326/326, strict valid, exit 0; проверены сохранённые результаты. Повтор runtime или реализации не выполнялся.

Ранее в `12:41:18Z` этап остановлен без вердикта после границы `11:53:23Z`; это решение создано в новом окне. Это internal review текущей роли, не переход ответственности, Delivery, commit или archive.

## Identity контракта

Полный raw `task.md` `[0,9337)` SHA-256 `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c`. Raw prefix до milestone `[0,8686)` SHA-256 `137c06b68d7aa3a176f1224e3f71866648c0f8d126e7772d7e8d4cca0ca79b9a`; normalized prefix `rstrip()+LF` SHA-256 `6eb23290958376c9e32e88bee76dfd7e3173946af5e5fe77587a51df2b438abe`. Это разные методы.

## Reviewed artifact identities

Canonical project-relative paths, SHA-256 полных raw bytes; содержимое artifacts не копируется.

| Path | SHA-256 |
|---|---|
| `.usw/state/i17-development-refresh/checks.json` | `1cc5f915cd2d8f8f8767c3e24729ce019d965419d39ae9579e60e628fde65708` |
| `.usw/state/i17-development-refresh/source-manifest.bin` | `949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` |
| `.usw/state/i17-development-refresh/strict.log` | `71de9b5874dc34b7c04bd20265956d4fbbc4447e282ae489b87d0bd456e46292` |
| `.usw/state/i17-development-refresh/suite.log` | `98c7c5b71f6f06226028c7100b6f844ae7394e82653c472159885aff06573862` |
| `.usw/state/i17-development-refresh/targeted.log` | `543ab02bb11b167a6c72e3e435641d7b3eb8bd1f39fc23a9e8330be18124d670` |
| `.usw/state/i17-v2-testing/final-comparability-20261111.json` | `a8e93e6467c183c9fcc3386c0986aa4fe2bcca16fd24ee8c86346c46b19a6493` |
| `.usw/state/i17-v2-testing/human-return-20261111.json` | `0395e6f751e4ec58e28c93fcfca1f00ff280978e7e797eccb4dfccba073a5657` |
| `.usw/state/i17-v2-testing/resolver-scenarios.json` | `c33096296a5421be605d3f43398b2adc74d5e1a89ba0deedad4f2eee33b395be` |
| `.usw/state/i17-v2-testing/runtime-call.json` | `3dfb182a866b3a15764ce9eaf3433cbf5f0271b446d310b41383956f1cb6031e` |
| `.usw/state/i17-v2-testing/runtime-completed-response-20261111.md` | `6ffa0f9246a2e12a84cbf3d358a6fbc9ee70ccdb3dca468b0997599660700838` |
| `.usw/state/i17-v2-testing/runtime-completed-result-20261111.json` | `f9d711d125527b748352525db6cd03e2273e8851056a565ba53efa6c29f09210` |
| `.usw/state/i17-v2-testing/runtime-project/.usw/state/review-walkthrough/i17-origin-review/decision-log.md` | `502176d296d4f052b0d8397efb2c1d841c71854290b234b0e4e7f9e89b00b7ee` |
| `.usw/state/i17-v2-testing/runtime-project/reviews/i17-origin-review/REVIEW.md` | `6864f0361fbc5997259858f53651a4be380c61fa2e60835f71928066f2d2e172` |
| `.usw/state/i17-v2-testing/runtime-resolve.stdout` | `dea92fa4189b4b82ebe4536196db3f9642a1e16f7c75074af6de50408d774902` |
| `openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/local-custom-flows/spec.md` | `b13b2d071e1aa664733aad6ed4be21f4c2d67bb722923a1103fdfa4ed7a40449` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_scenarios.py` | `95dde7afe5b806412ef6f914d2ed5bc37365389eda3d40dabb773076dbfe0b48` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/BACKLOG.md` | `f4c8730fa3988579b1ea19bfdef1d9efeecdc71151ad814dcc843977864408b5` |
| `usw/backlog/AUD-I13.md` | `89a09178ee21a16b2bb6f2864e527f4fd4590615c83a495299834801b7fba5b0` |
| `usw/backlog/AUD-I17.md` | `b57c9f6f13a5198402c4f01fd54e08530845ea842b4007b750bc5963400974b5` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `usw/reviews/change/preserve-review-walkthrough-origin/i17-planning-c1-internal-review-agentmiracle-20261111.md` | `ced8ee3bf54eb811217a0714a4ae84fdd80865e66b74c5c58eecd4608fe89005` |
| `usw/reviews/skills-prompts-audit-2026-10-03/REVIEW.md` | `a63d3ff713044a743ccd0756c279a9bdd8807ae2113ef7abd47a1ea5fb6d36f2` |
