# Internal review receipt: I17 archive/accounting

- Gate: `internal`
- Owner role: `Delivery owner`
- Subject: `change/preserve-review-walkthrough-origin`
- Reviewed scope: отдельный NON-TASK archive/accounting переход уже принятой и локально интегрированной части AUD-I17: восемь точных R100 переносов и только +5/-2 строки в карточке; реализация, task acceptance и новая модельная проверка не пересматриваются.
- Previous attempt or receipt: предыдущего archive/accounting review нет; исторические [Testing c1](../../task/preserve-review-walkthrough-origin/1.1-preserve-origin/i17-c1-final-internal-testing-agentmiracle-20261111.md) и [planning](i17-planning-c1-internal-review-agentmiracle-20261111.md) остаются неизменными для своих прежних snapshot.
- Reviewer: AgentMiracle, независимый Critic `/root/i17_archive_critic`, Sol/max.
- Verdict: `accepted`
- Timestamp: 2026-11-11T13:28:26+00:00
- Findings: none в указанном archive/accounting scope.
- Current product source identity: `usw-source-v1:f2d0db3d31e575f0acc9daa669c7118df01251f7621585bba02d21f6fd328532`; полный [canonical manifest](../../../../.usw/state/archive-i17-critic/current-product.manifest), 558 entries.
- Historical baseline: Git `c4934fb9850769a1d84c040591175304f3d44c9b`, source `usw-source-v1:949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621`; полный [baseline manifest](../../../../.usw/state/archive-i17-critic/baseline-product.manifest), 558 entries.

Это internal review текущей ответственности Delivery. Task model, новая contract revision и новые task evidence IDs здесь неприменимы; sender/receiver не моделируются. Receipt не утверждает уже выполненную поставку архивного кандидата.

Независимый full-raw read восьми Git blobs baseline и восьми текущих архивных файлов подтвердил размер, kind, mode и SHA-256, включая `.openspec.yaml`, task и оба evidence. [Mapping](../../../../.usw/state/archive-i17-critic/archive-file-verification.json): `openspec/changes/preserve-review-walkthrough-origin/` → `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/`. Полный Git-visible tree: 980→980 файлов, 979 identities равны с учётом mapping; единственный content diff — `usw/backlog/AUD-I17.md`. Независимая canonical serialization равна результату действующего helper; manifests отличаются ровно этой карточкой. Source, package inputs, tests, main specs, flow и прежние receipts не менялись.

Git rename-aware diff производных снимков включает untracked архивные destinations: ровно 8 R100 и одна правка +5/-2. Карточка правдиво называет принятую origin-часть и локальный dev commit: `refs/heads/dev` независимо проверен как `c4934fb9850769a1d84c040591175304f3d44c9b`. Фактическая local-команда и текст/resolver для shared не смешаны с отсутствующим shared model execution. Остальные две части AUD-I17 и статус backlog сохранены открытыми.

Проверены авторские raw status/apply/strict/verify/archive records: planning complete, 1/1 task, strict valid без issues, archive exit 0 и `specsUpdated: false`. Единственный requirement main/delta совпал по raw ranges `[20539,22675)` и `[37,2173)`, SHA-256 `411695632468dfb1705773312821f148c71fe0d96fa0cab17a09bbc74ac5bcf5`; sync не требовался и не выполнялся. Живой CLI list уменьшился 7→6 только за счёт I17, остальные записи и counts прежние; старый active status ожидаемо вернул not found/exit 1. Архивация повторно не запускалась.

Оба исторических receipt побайтово равны Git baseline: Testing raw SHA-256 `7be0ee96d0e93d7331fc07832362574e54b9cb04eac8a60307874bc5b23a20fd`, planning `ced8ee3bf54eb811217a0714a4ae84fdd80865e66b74c5c58eecd4608fe89005`. Все 33 Testing artifact identities проверены: 7 старых active paths разрешаются через точные архивные копии и Git baseline, 25 current raw identities равны, прежняя карточка AUD-I17 подтверждена через Git baseline. [Подробное разрешение](../../../../.usw/state/archive-i17-critic/historical-receipts-verification.json) не переписывает исторические paths. Старые c1/source949 task entries остаются историческими и stale для текущего sourcef2d0db; этот receipt не объявляет их current.

Две Markdown-ссылки изменённой карточки существуют. Из семи проверенных ссылок одна историческая relative-ссылка из архивной proposal на backlog требует исходного контекста Git `c4934fb9850769a1d84c040591175304f3d44c9b:usw/backlog/AUD-I17.md`; это сохранённая raw history, а не рабочая live-ссылка. Прежняя absolute-ссылка на исходный аудит существует в основном workspace и остаётся developer-local. Все восемь архивных текстовых файлов и карточка используют LF; scoped whitespace и rename-aware check не показали новых ошибок.

Для ограниченного учётного перехода переиспользованы сохранённые V1 9 targeted OK / 326 suite OK / strict valid: raw hashes и окончания logs проверены, полный baseline manifest совпал, все проверяемые source/test/package/flow bytes неизменны. [Reuse proof](../../../../.usw/state/archive-i17-critic/reused-proof.json) сохраняет происхождение; повтор product content/runtime review не выполнялся. Две ошибки допущений одноразового reviewer parser сохранены отдельно: формат текстовых evidence и разный порядок mapping списков. Исправлен только собственный разбор; исходные artifacts не менялись.

Приёмка ограничена archive/accounting. Обязательная проверка точного staged/index кандидата остаётся коммитеру. Stage, commit, main integration, install, LLM calls/probes, новая suite, USW Run/Show/Resume и внешние эффекты не выполнялись; завершение общей цели не заявляется. Raw `.usw/state/` локальны и должны сохраняться при передаче отдельно от Git. Предыдущие `.usw/state/archive-accepted*` и исторические whitespace warnings не правились.

## Reviewed artifact identities

Canonical project-relative paths; SHA-256 полных raw bytes текущих artifacts. Исторические Git identities и prefix resolution находятся в отдельных proof records, без копирования канонического содержания в receipt. Последующая selfcheck/release metadata создаётся отдельно и не является частью этой таблицы.

| Path | SHA-256 |
|---|---|
| `.usw/state/archive-i17-critic/archive-file-verification.json` | `63f27c7447ff8fe53981866988439118d0e8ac4eb1c16743304af7c4e65e6c9a` |
| `.usw/state/archive-i17-critic/author-proof-verification.json` | `b9cb9248165df83ec5a278016dd42f09f26b2c9b10919b9eb0b2dab353ee67c0` |
| `.usw/state/archive-i17-critic/author-raw-inventory.json` | `15f869a813a9657848e87d20789168cca7619ee592af4346cc45a7ae0aa77af2` |
| `.usw/state/archive-i17-critic/baseline-all-files.json` | `9c22fda5ea3d2cb3683bc88af8572c996b6f6239e2f447867e945ae929c088e1` |
| `.usw/state/archive-i17-critic/baseline-product-entries.json` | `2c3f5b320cb908050fd49eca67eafbfb9a96415506762af52a76a013bc1e4527` |
| `.usw/state/archive-i17-critic/baseline-product.manifest` | `949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` |
| `.usw/state/archive-i17-critic/baseline-product.tsv` | `ff6448eae4bd6507a94d5225aa118e2824f8d5b9a16483622246677be31465be` |
| `.usw/state/archive-i17-critic/cached-diff-current.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/cached-diff-current.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/cached-diff-initial.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/commands.json` | `4ee1e362d3f27a79dda4a7fe2ecb35f76b017d3f03ec58d92a429d68d8d73182` |
| `.usw/state/archive-i17-critic/current-all-files-initial.json` | `c9bae36969fbfc15e8fa8963945d8141b13acf1aac9bf56ff9362c536610bc34` |
| `.usw/state/archive-i17-critic/current-product-entries.json` | `c9e1f37581cd36fd11ce3b6d9bc636c082b13793015e926df9e86f524b0ea20f` |
| `.usw/state/archive-i17-critic/current-product.manifest` | `f2d0db3d31e575f0acc9daa669c7118df01251f7621585bba02d21f6fd328532` |
| `.usw/state/archive-i17-critic/current-product.tsv` | `a1f8202adde40658880f612921dfd27e73e0a6ce91651c55eccb90be0b037f77` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `.usw/state/archive-i17-critic/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `.usw/state/archive-i17-critic/diff-after/usw/backlog/AUD-I17.md` | `4a6066e3dc0c6e74f5c5505c619896392cd39bcc3a33b851722df885b9349d99` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `.usw/state/archive-i17-critic/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `.usw/state/archive-i17-critic/diff-before/usw/backlog/AUD-I17.md` | `b57c9f6f13a5198402c4f01fd54e08530845ea842b4007b750bc5963400974b5` |
| `.usw/state/archive-i17-critic/doc-diff.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/doc-diff.stdout` | `ef7f424ed138c953b30d8ff28b1beba6f8092e6aac7e616a52b5fdd58ca715aa` |
| `.usw/state/archive-i17-critic/historical-receipts-verification.json` | `ec1188ad88722ddf195e5a89edabf2b2ad3697d48ead5e974bd72e72be483f63` |
| `.usw/state/archive-i17-critic/historical-strict-tail.txt` | `71de9b5874dc34b7c04bd20265956d4fbbc4447e282ae489b87d0bd456e46292` |
| `.usw/state/archive-i17-critic/historical-suite-tail.txt` | `f2baf32289aa18d0ac1b1bf6923ce00a68418821542248fc6b7d1918661f6cd1` |
| `.usw/state/archive-i17-critic/historical-targeted-tail.txt` | `befe07ffb5c240b94a7235112316785b63da43458a32ac821551b5d38c2e9aef` |
| `.usw/state/archive-i17-critic/identity-summary.json` | `0dbc14ae502c69203aa4287d617d488de9461a0e48ebe596f2416cebe7e80cc0` |
| `.usw/state/archive-i17-critic/initial-context.json` | `89d4a99108962a6c890673c7de2362e8e527ad6694397b28000d179975f75524` |
| `.usw/state/archive-i17-critic/links-lf-diff-verification.json` | `6367c6e2b6b18dec4164747d7b294fe1ca20a5114b6003daf5af8b4308afabc1` |
| `.usw/state/archive-i17-critic/list-current.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/list-current.stdout` | `e42a27ecc61ff66df567cd4e1d68589de36fe83f5201beac08dfa0940e7ff10d` |
| `.usw/state/archive-i17-critic/local-dev-ref.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/local-dev-ref.stdout` | `4d5f2a54c06e7aa33b7d98b7f4bbcd406be994512de61c5c48970202b068d3b3` |
| `.usw/state/archive-i17-critic/rename-check.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/rename-check.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/rename-name-status.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/rename-name-status.stdout` | `30698323d0f98bc34e23e2f04e34262c5f687ff7067c0e63e94162d8592bb985` |
| `.usw/state/archive-i17-critic/rename-numstat.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/rename-numstat.stdout` | `44caad5e39e5f10c5698d2a2f6fc87ae83cbf27215b4041a93e65376c071de40` |
| `.usw/state/archive-i17-critic/rename-summary.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/rename-summary.stdout` | `babccad74c1dabce889d80f362a3eb360e9b15afca8a11926a7f24640d6a9805` |
| `.usw/state/archive-i17-critic/reused-proof.json` | `8b576e05730de9f41b2da2c4f9c312796a51ccb692d5a7e177fc5f2f8858e34d` |
| `.usw/state/archive-i17-critic/review-result.json` | `da310f609f3ea34cf7caa9e9f4cbc2d7de6636ae7c7c31f0f26fa602bb89635e` |
| `.usw/state/archive-i17-critic/scoped-whitespace.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/scoped-whitespace.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/selfcheck.py` | `7d0d11aca2c3a18aa7724ebc3821490c6ccbc85099e3bc791c478deadba9a34e` |
| `.usw/state/archive-i17-critic/status-current.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/status-current.stdout` | `8dca36e75b87d109556106918f987c54b4c1fe178840e4843f38f2d8ce71d1df` |
| `.usw/state/archive-i17-critic/status-initial.porcelain-v2` | `8dca36e75b87d109556106918f987c54b4c1fe178840e4843f38f2d8ce71d1df` |
| `.usw/state/archive-i17-critic/status-old-current.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17-critic/status-old-current.stdout` | `8a300efd40a6dc2271d1bdf90c3bc803fe3f9e6b98b67d5c98d4c3c7004706c1` |
| `.usw/state/archive-i17-critic/sync-verification.json` | `63e60975935aa52a69124963c2be2ec519601cf3b6501d1388cd0bd4981335a1` |
| `.usw/state/archive-i17-critic/verifier-parser-observation.json` | `cfb31fc5458038bbb0832611870f806b4e5ca2fcb5f4ef04fd210c5487733c5e` |
| `.usw/state/archive-i17/accepted-receipt-check.json` | `6bd0f7d66ed0c427f26db1ab0f6e77b412b57a5400ed5d0e051db1a5e12a449b` |
| `.usw/state/archive-i17/after-product.json` | `354e071ae697c6606f9824d48ca10baebbb9b4401dfddca4e548dc52dae6638f` |
| `.usw/state/archive-i17/after.manifest` | `f2d0db3d31e575f0acc9daa669c7118df01251f7621585bba02d21f6fd328532` |
| `.usw/state/archive-i17/after.manifest.tsv` | `0c32c43148b43a50895b16b382808bbb72df34c19b02de064cacc265465eee31` |
| `.usw/state/archive-i17/apply.json` | `e3ad5c8f2ad225e2f8a736bf73ec1cb2f6378c3c11e54c9a00197f2fd48721f4` |
| `.usw/state/archive-i17/apply.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/archive-command.json` | `d31c26a58918a408eadd38b44fe4ce40cd90dc648abf362242706b6302a76f01` |
| `.usw/state/archive-i17/archive-instructions.json` | `0dda8c6b6d961f8150c2f041f8b5faf79560875dbc6409eb1a5b065fd63df8c8` |
| `.usw/state/archive-i17/archive-instructions.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/archive.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/archive.stdout` | `0e35e70e39b934cf06c0011ad4fc255681146e35b53919d7bdb5e9248f0be520` |
| `.usw/state/archive-i17/before-all.json` | `eeb5c073d068af436687a85c1553bedaad74195c6b9712a242534d0b6146ea91` |
| `.usw/state/archive-i17/before-product.json` | `b4bfacc311f2732d4f737c747d32ff0fedfd51e04da4858db7753731f281b512` |
| `.usw/state/archive-i17/before.manifest` | `949aa5b2d6d3d32b1342ed4ff171b8feec8042c16a05e892f8386cf742646621` |
| `.usw/state/archive-i17/change-before/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `.usw/state/archive-i17/change-before/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `.usw/state/archive-i17/change-before/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `.usw/state/archive-i17/change-before/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `.usw/state/archive-i17/change-before/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `.usw/state/archive-i17/change-before/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `.usw/state/archive-i17/change-before/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `.usw/state/archive-i17/change-before/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `.usw/state/archive-i17/checkpoint.json` | `8b3798fdbb9a91a88b0bf144c720205d421a1ec822460e7fe5a9c8dbd75677bf` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `.usw/state/archive-i17/diff-after/openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `.usw/state/archive-i17/diff-after/usw/backlog/AUD-I17.md` | `4a6066e3dc0c6e74f5c5505c619896392cd39bcc3a33b851722df885b9349d99` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `.usw/state/archive-i17/diff-before/openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `.usw/state/archive-i17/diff-before/usw/backlog/AUD-I17.md` | `b57c9f6f13a5198402c4f01fd54e08530845ea842b4007b750bc5963400974b5` |
| `.usw/state/archive-i17/first-utc.txt` | `df676d4ebef1147ee64887a190093d0c7f8d593465e176ab8daa35baa8c9aedf` |
| `.usw/state/archive-i17/list-after.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/list-after.stdout` | `e42a27ecc61ff66df567cd4e1d68589de36fe83f5201beac08dfa0940e7ff10d` |
| `.usw/state/archive-i17/list-before.json` | `39471ab04a7ea48249ca48e4c422542a24aeb506e8d3e35138447aa1d6f69025` |
| `.usw/state/archive-i17/mapping-before.json` | `205234b1a1c3a83dafdc410153d6dbac6345692c558e6dc781e7b5bd091e3ddb` |
| `.usw/state/archive-i17/mapping-final.json` | `be84c29f15bd6fc6d8e44dee51b3c81ddaeaf8996c20ff385127f43c389cd6c6` |
| `.usw/state/archive-i17/postchecks.json` | `7915344768eff20e2ebf1b679e9eb428c368f762f51f8662e47fcbd3bb21e1d4` |
| `.usw/state/archive-i17/rename-aware-name-status.txt` | `b44d78516a2a65c7b256528c33dd45b002d357d7e32454fea6bfa3609691c571` |
| `.usw/state/archive-i17/rename-aware-numstat.txt` | `ff72c2034adb8526dd941c10739d8d204e8ddbac42b3faae58898c6b888bc760` |
| `.usw/state/archive-i17/rename-aware-stat.txt` | `e8088fbbd56ef19b1aee126b95c0d73378e39caca76e0dc09824637ddbba82a1` |
| `.usw/state/archive-i17/scoped-whitespace.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/scoped-whitespace.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/source.txt` | `83f3a5f260787a2b13ccce81b7488f298a052297b2ccacae5c4963c1fa26c607` |
| `.usw/state/archive-i17/status-old-after.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/status-old-after.stdout` | `8a300efd40a6dc2271d1bdf90c3bc803fe3f9e6b98b67d5c98d4c3c7004706c1` |
| `.usw/state/archive-i17/status.json` | `95ff2a0f93524bc2854824805f66c4fa67650852b0e7cfbfca780135353a94b7` |
| `.usw/state/archive-i17/status.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/strict-before.json` | `2b1e773ae082869589f16c84351c55c64a68d91f8e892ba9ab8e535466760a8f` |
| `.usw/state/archive-i17/strict-before.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/archive-i17/sync-assessment.json` | `b321e6e1a113b7f28059c41bdd9cfe8bc7429226a1abd87cbee8829d686e280b` |
| `.usw/state/archive-i17/verify-report.md` | `99728f097610a230ba8ab416197a5122fbeb103f0c615a6293e4d9d73aed06fe` |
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
| `AGENTS.md` | `9e4bd0b0e2a3821a6cb80108e6b089f9499c6999f36072e8099a6b316e8688a8` |
| `GIGACODE.md` | `605a3e660f3d6dc06d0a6d5249e270d985a91b4cd8231986734c92bd9ff4c2ed` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks.md` | `45988ce1abb46891baeea2668e965b99734c8d052de0b2010710b74f2256fe27` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/development-evidence.md` | `4918745b775316db2ae4c785b06678248046f63f08a77ae0e622f7e4924f4a5b` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `ef79c71d9a2e280c1facf6003887f32e53e1f734a66df1318382274127aca39c` |
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/testing-evidence.md` | `adb11d9c943c4ff9bc2310f9196a68632eaf0ad234282e96a48b0f13aea90e48` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/local-custom-flows/spec.md` | `b13b2d071e1aa664733aad6ed4be21f4c2d67bb722923a1103fdfa4ed7a40449` |
| `research/structured-runtime/runtime/artifact_contract.py` | `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_scenarios.py` | `95dde7afe5b806412ef6f914d2ed5bc37365389eda3d40dabb773076dbfe0b48` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/BACKLOG.md` | `f4c8730fa3988579b1ea19bfdef1d9efeecdc71151ad814dcc843977864408b5` |
| `usw/backlog/AUD-I13.md` | `89a09178ee21a16b2bb6f2864e527f4fd4590615c83a495299834801b7fba5b0` |
| `usw/backlog/AUD-I17.md` | `4a6066e3dc0c6e74f5c5505c619896392cd39bcc3a33b851722df885b9349d99` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `usw/reviews/change/preserve-review-walkthrough-origin/i17-planning-c1-internal-review-agentmiracle-20261111.md` | `ced8ee3bf54eb811217a0714a4ae84fdd80865e66b74c5c58eecd4608fe89005` |
| `usw/reviews/change/route-missing-input-by-owner/archive-accounting-internal-critic-agentmiracle-20261111T084516Z.md` | `597484f1c22e3d6ae4ffa116d876142cb7d70f4f5ad8febf22717c2b9c34d5d0` |
| `usw/reviews/skills-prompts-audit-2026-10-03/REVIEW.md` | `a63d3ff713044a743ccd0756c279a9bdd8807ae2113ef7abd47a1ea5fb6d36f2` |
| `usw/reviews/task/preserve-review-walkthrough-origin/1.1-preserve-origin/i17-c1-final-internal-testing-agentmiracle-20261111.md` | `7be0ee96d0e93d7331fc07832362574e54b9cb04eac8a60307874bc5b23a20fd` |
