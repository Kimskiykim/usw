# Review receipt: allow-linked-review-evidence-archive-internal-critic-agentmiracle-20261130

- Gate: `internal`
- Owner role: `Delivery owner`
- Subject: `change/allow-linked-review-evidence`
- Reviewed scope: Независимая приёмка механического archive/accounting после штатного `openspec archive allow-linked-review-evidence --skip-specs --yes` в изолированной копии. Восемь переносов, полный конечный Git-visible snapshot, сохранность receipts, применимость текущей task receipt, main spec и навигация. Это non-task review архива; task-приёмка и Delivery не создаются повторно.
- Previous attempt or receipt: Первая отдельная архивная попытка; текущая принятая task receipt [usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-af33-composed-20261130.md](../../../../usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-af33-composed-20261130.md), SHA-256 `5ce41ba86b91f1f65d3ae620c252a124e570c602c86d4f6c8739961e1057ab7f`.
- Reviewer: AgentMiracle, независимый Critic (Delivery owner, non-task archive/accounting)
- Verdict: `accepted`
- Timestamp: 2026-11-29T23:04:25.623738+00:00
- Findings: Блокирующих findings в архивном scope нет. Буквальная навигация имеет перечисленные ниже предупреждения; карта и открываемые canonical targets являются явным входом архивного readback. Доступность старых буквальных адресов не заявляется.

## Проверенный снимок и исполнение

cwd `/private/tmp/usw-control-20261130-99uj0cq5/linked-archive`, HEAD `066ad3e4d245dc8b559e37459464f365e3476ed4`. Первичный `.usw/state/archive/archive.json` SHA-256 `5fe65abe1a156bff1686c25f5d1d600bcbc69c4b360d279612a1dae702c15393` совпал с переданным. Все 8 файлов побайтово равны исходным Git blobs и манифесту; mode каждого `0644`, старый каталог отсутствует. После отображения восьми путей все 1081 tracked файла сохраняют raw bytes, kind и Git mode; дополнительных Git-visible файлов до этой новой квитанции нет. Все прежние receipts сохранены без правок, включая rejected от 19 ноября, accepted bac4 и новую af33 composition. Новые пять файлов HEAD учтены: два evidence перенесены, три receipts остались на прежних путях.

Полный canonical Source manifest: `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3`, 573 entries, 55105 bytes; побайтово совпал с сохранённым Development manifest. Flow отдельно сохранил SHA-256 `c00a683990701e5f82d5fa04e95814418b19b131bd92a886f94076b704fbf0a1`. Все 14 artifact identities текущей af33 task receipt разрешены через relocation и совпали по raw SHA. Старые несовпадающие identities остаются историческими; accepted bac4 и rejected 19 ноября не переатрибутируются текущему Source.

Усиленная main spec SHA-256 `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` совпадает с `8ec8ac4` и HEAD. Историческая main до усиления имела SHA-256 `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05`; архивная delta SHA-256 `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` сохранена. Первые три сценария delta совпадают с текущими, четвёртый усилен условием ещё не установленной связи; добавлен сценарий поиска по несвязанному файлу без совпадений. `--skip-specs` не откатывает усиление.

Самостоятельная проверка pinned CLI 1.6.0: `/private/tmp/usw-openspec-ci-payload.sKUGQA/node_modules/.bin/openspec validate --all --strict --json`, exit 0, 26/26 valid (24 specs, 2 active changes), 0 failed. Сохранены прежние 39 INFO о длине requirements; новых issues относительно контролёрского конечного отчёта нет. stdout SHA-256 `60e462cfc4f845611601760cfb0650e5c6ea7f1b7bc96f7ded0fd16d6e123eba`, stderr SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. `git diff --check`: exit 0. Контролёрские list/status/instructions/archive/strict-all stdout и stderr сверены с SHA из первичного манифеста; archive stdout подтверждает skip-specs и точный каталог назначения.

## Relocation map

| До archive | После archive | SHA-256 | Mode |
|---|---|---|---|
| `openspec/changes/allow-linked-review-evidence/.openspec.yaml` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/.openspec.yaml](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/.openspec.yaml) | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` | `0644` |
| `openspec/changes/allow-linked-review-evidence/design.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/design.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/design.md) | `26e7970d6dca6fa517d54f48792d94bfbe90a2bbadaeef3164cf83a1eb4ac762` | `0644` |
| `openspec/changes/allow-linked-review-evidence/proposal.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md) | `aae8efc2b894964be19f7814d2d384c9f42f9715358ab7f3571202a298f9dc1e` | `0644` |
| `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/specs/scoped-review-fix/spec.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/specs/scoped-review-fix/spec.md) | `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` | `0644` |
| `openspec/changes/allow-linked-review-evidence/tasks.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks.md) | `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` | `0644` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md) | `36e946ab1dbf46c0706045ec5aee1a636e58bef279066d8f45a450a679a9c3e8` | `0644` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md) | `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` | `0644` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md) | `69795d8e90bfec67f46792cecc6c68e682e222cab8a9fb4d3fa208c62a751eb6` | `0644` |

## Навигация и оставшиеся предупреждения

| Источник | Буквальный адрес / статус | Прочитанная canonical цель | SHA-256 |
|---|---|---|---|
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/design.md:41` | `../archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md`; после переноса недоступен | [openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md](../../../../openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md) | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md:8` | `../../../usw/backlog/AUD-I17.md`; после переноса недоступен | [usw/backlog/AUD-I17.md](../../../../usw/backlog/AUD-I17.md) | `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba` |
| `usw/backlog/AUD-I17.md:19` | `../../openspec/changes/allow-linked-review-evidence/proposal.md`; старый active root отсутствует | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md) | `aae8efc2b894964be19f7814d2d384c9f42f9715358ab7f3571202a298f9dc1e` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md:616` | старый адрес proposal внутри исторического diff; не действующая ссылка leaf | [openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md](../../../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md) | `aae8efc2b894964be19f7814d2d384c9f42f9715358ab7f3571202a298f9dc1e` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md:632` | относительный адрес main spec внутри исторического diff; не действующая ссылка leaf | [openspec/specs/scoped-review-fix/spec.md](../../../../openspec/specs/scoped-review-fix/spec.md) | `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` |

Индекс `tasks.md` открывает leaf; `proposal.md` открывает design и leaf, design открывает proposal. Leaf references `../../proposal.md`, `../../design.md`, `../../specs/scoped-review-fix/spec.md` открываются в архиве. Все восемь canonical destination из relocation map прочитаны. В 43 строках tracked Markdown найдены старые адреса (включая исторические identity tables и diff); каждый найденный путь имеет читаемую canonical цель с точным SHA. Восемь связанных прежних receipts не переписываются. Сохранённая карточка AUD-I17 остаётся открытой; обновление её текста не входит в механический перенос и не выполнено.

## Сохранённые доказательства и границы

Прочитаны 27 локальных файлов под `allow-linked-af33fe9`, включая manifest, pins, readbacks и suite/targeted/strict process records; все шесть V1 stdout/stderr совпали с записанными SHA, exit 0; сохранённые журналы подтверждают 329/329 и 11/11 OK. Это readback сохранённых фактов, повторный suite не выполнялся. Три первичных Main/A/B rollout прочитаны по существующим локальным адресам; B SHA-256 `6dfbe4487bfaa455544423e924bfc2b1344f5765c34fc7d4c6ff88cc4f9eb7a0` совпал с ранее закреплённым первичным raw.

Исторический native Main/A/B относится к своему Source и переносится только в пределах точного read-set; Main paused до шага 3. Names-only, предварительный модельный отказ broad-search и повторный review остаются not observed. Отдельный запрет чтения, внешний дефект и отказ от несвязанного чтения проверены статически/семантически, отдельные native случаи не создавались. Архив не превращает частичное окно в completed flow, не закрывает структурный остаток `opsx-intent2spec`, не является решением человека или поставкой. Абсолютные raw paths `.usw/state` и `/private/tmp` читаются здесь, но не становятся переносимым содержимым Git-архива.

Новая квитанция создана эксклюзивно reviewer-owned; прежние artifacts и receipts не изменены. Основной dev, staging и история Git не менялись; нового Run, inference, установки и network не было. Дальнейшая интеграция и Delivery остаются у Контролёра.

Локальный проверочный след: `/private/tmp/usw-control-20261130-99uj0cq5/linked-archive/.usw/state/archive-review`. SHA-256: `entry-check.json` `bd18e94baff21b542f6ab1bec7783f2aacb30a8d8f78a42b972a2abf2399312b`, `tree-and-links.json` `99aa373bceea3af5e74b1a70d356453a22201e60b219d7ba574f21b0abfe8296`, `main-and-receipts.json` `c868756e59544e95ce823189b58a481e7c0badd83c6476531a61181e85b32cec`, `source-and-raw.json` `95785b1f10d02c6827a223a28c2fb8d278e305ba5c9906eb761fc62d610be8b8`, `canonical-navigation.json` `0732da9cc3c40ffa22f9b97e942fd3435fc8125a36bfdaa92443c9415eaa1179`, `verification.json` `d70d1d66620755c8cdea0b7ef16a27c6933db2db7b0bb33651a20eb67ff79550`. Это локальный readback, не обещание включения process logs в перенос.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/design.md` | `26e7970d6dca6fa517d54f48792d94bfbe90a2bbadaeef3164cf83a1eb4ac762` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md` | `aae8efc2b894964be19f7814d2d384c9f42f9715358ab7f3571202a298f9dc1e` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/specs/scoped-review-fix/spec.md` | `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks.md` | `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | `36e946ab1dbf46c0706045ec5aee1a636e58bef279066d8f45a450a679a9c3e8` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md` | `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` |
| `openspec/changes/archive/2026-11-30-allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | `69795d8e90bfec67f46792cecc6c68e682e222cab8a9fb4d3fa208c62a751eb6` |
| `openspec/context/08-process-conventions.md` | `b67958fa9d76909c9ae2a3f540eb69040f6318862433695a12209452d4809ded` |
| `openspec/specs/execution-artifacts/spec.md` | `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f` |
| `openspec/specs/scoped-review-fix/spec.md` | `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce` |
| `openspec/specs/work-delivery-flows/spec.md` | `d81d51afe5c290f077a9c0201de0307e626883c6addd2c00e615f70447d1265e` |
| `research/structured-runtime/runtime/artifact_contract.py` | `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9` |
| `tests/test_flow_scenarios.py` | `574a090e4a0913283b42caaff3796604a64bc19f944b85e146820cb42f416a80` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/backlog/AUD-I17.md` | `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba` |
| `usw/flows/review-fix-and-backlog.md` | `c00a683990701e5f82d5fa04e95814418b19b131bd92a886f94076b704fbf0a1` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `usw/reviews/change/allow-linked-review-evidence/g1-planning-c2-linked-evidence-critic-20261111T135013Z.md` | `9c6ff22c578a647820e3936e7a64da712bf347579ac962226d7a6bbb748a27a1` |
| `usw/reviews/change/bound-scoped-review-content-search/archive-internal-20261126.md` | `206521e86fe54a602898b858f46b08dd56a486cc64efd64d3ec3f6bfd028e19e` |
| `usw/reviews/change/validate-v1-evidence-before-transfer/archive-internal-20261126.md` | `c9ff28bcbe104d60193ee8f8945431d679d00c9d89e891bf2dacee508cbcba74` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-af33-composed-20261130.md` | `5ce41ba86b91f1f65d3ae620c252a124e570c602c86d4f6c8739961e1057ab7f` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-v2-agentmiracle-20261111.md` | `d887ce661da4c2fa6ff153d2b21f314f7d6fe6b80d959e525cc387a8d9d6332a` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-v2-agentmiracle-20261119.md` | `ef40e5dfc39e5d02cee4b01bc4b1ff1209eb8505deac8f03fadebe8d20d5b0a1` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-v2-bac4-20261126.md` | `6a645952b06794bb6a8389ab932a292df9cf9a59dc75e30c01ee09c7ac9ff99f` |
| `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-current-fc28a702-testing-to-delivery.md` | `cc32b6eb5bba789502e43724775599a0e1d177b7534b12f5fe5ac8e46e3c50fd` |
