# Internal archive receipt: align-behavior-eval-opt-in c2

- Gate: `internal`, independent archive review.
- Reviewer: AgentMiracle; отдельная сессия критика.
- Subject: `change/align-behavior-eval-opt-in`, contract revision `c2`.
- Verdict: `accepted` в пределах неизменяемого локального archive no-sync после Verify 1/1.
- Timestamp: 2026-11-29T23:46:27.505229+00:00.
- Checked cwd: `/private/tmp/usw-control-20261130-99uj0cq5/align-c2-archive`.
- HEAD: `5eae9e90edf4abcdf5e26a5d5907c6f2dcdb1aac`.
- Product source identity: `usw-source-v1:74349c539cc7e1e9de104fa9e059b27ae72eb8d64ce6eb8aca5ad75948a46b03`.

## Основание и граница приёмки

Принят ранее закрытый active пакет из 12 файлов: семь OpenSpec artifacts, три производные инструкции и две Testing receipts. Новая продуктовая работа не открывается. Локальный обычный `openspec archive align-behavior-eval-opt-in --skip-specs --yes` перенёс семь artifacts; его raw log сообщает Complete и пропуск обновления specs. Независимо проверены байты, mode и текущая область; прежние подписанные отчёты сохранены.

Входной manifest archive-preflight `candidate.json`: SHA-256 `61ca3cfea48a9d1f7af4df76fb1caf93afbe43d0ba345823b50e42060e4a201d`. Входной `commit-input.json`: SHA-256 `8dc364e96d69f06deab8313f6e2d883ff86acb7ea9d15bb228e1d80cbe0f51fa`. Оба находятся в `/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-30/align-delivery/`; первый — в подкаталоге `archive-preflight/`. Пересчитаны 18/18 SHA stdout/stderr дочерних команд.

## Канонический перенос

Каждая строка: old → new, одинаковый raw SHA-256; mode обеих сторон `0644`. Старые active пути отсутствуют. В архиве ровно эти семь файлов.

| Старый путь | Новый путь | SHA-256 |
|---|---|---|
| `openspec/changes/align-behavior-eval-opt-in/.openspec.yaml` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/.openspec.yaml` | `508399cd5cbe6773c3301635ffb25551bd46887c0b70aa7b9adb13e7dc227c31` |
| `openspec/changes/align-behavior-eval-opt-in/design.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/design.md` | `e7bec7a5bab766d6ffee455cea65f9f213532e4f1ae55aaa70e44885695afad1` |
| `openspec/changes/align-behavior-eval-opt-in/proposal.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/proposal.md` | `89ef6bcdfa4d1d77d25ac7591cfc1dc2072d98523050b69c034cd7258f817446` |
| `openspec/changes/align-behavior-eval-opt-in/tasks.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/tasks.md` | `e354e15584379cf72b578d8913910b0c371c5901cc8a49530ac0a85e0b016915` |
| `openspec/changes/align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/development-evidence.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/development-evidence.md` | `d802fe064a3dce96fdd2fdde53825039e1516c25374cf325be62c4bf12af18ba` |
| `openspec/changes/align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/task.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/task.md` | `d3984f6b9cacc5189c497576b5d7d2cf52aa47c85079a2503500160ee63d2b2a` |
| `openspec/changes/align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/testing-evidence.md` | `openspec/changes/archive/2026-11-30-align-behavior-eval-opt-in/tasks/1.1-align-eval-guidance/testing-evidence.md` | `c81979544c91a7557eca7c0eb678b18e51289e23d3fee8ddfbdba779a89f2f35` |

## Сохранность и проверка

Все 12/12 принятых файлов совпали с закрытым active кандидатом по байтам и mode с учётом семи переносов. Три неизменённых product postimage: `openspec/config.yaml`, `openspec/context/04-engineering-standards.md`, `openspec/context/06-testing-and-quality.md`. Их preimage отдельно совпали с HEAD. `.openspec.yaml` сохраняет `skip_specs: true`; tasks сохраняет единственный закрытый checkbox 1.1, 1/1.

Дельта `specs/` отсутствует и в принятой active копии, и в архиве. Все 24 файла `openspec/specs` сохранены относительно HEAD по байтам и executable mode; дополнительных видимых файлов нет. `.github/workflows/ci.yml` также совпал с HEAD, дополнительных файлов `.github` нет. CI не изменён; его закреплённый OpenSpec — 1.6.0.

Полный canonical Source manifest независимо пересобран и побайтно совпал с переданным Development `source-after.manifest`: 55105 bytes, SHA-256 `74349c539cc7e1e9de104fa9e059b27ae72eb8d64ce6eb8aca5ad75948a46b03`. Исключения: `.git`, `.usw`, `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. Поэтому перенос и новая квитанция Source не меняют.

Свежий локальный `/private/tmp/usw-openspec-ci-payload.sKUGQA/node_modules/.bin/openspec` версии 1.6.0: `validate --all --strict --json`, exit 0, 27/27, failed 0, stderr пуст. Это локальное воспроизведение закреплённого CI gate; remote CI не запускался. Сохранённый active preflight 1.6.0 имел 27/28 и единственный fail этого completed no-delta change; OpenSpec 1.14.1 признавал active change valid с `skip_specs`. Нормальный archive убирает completed change из active inventory. Исторический commit `25431a5ac96f1a970846f542a3690aa97e592c73` прочитан как пример нулевого архивного переноса; он не заменяет текущие проверки.

## Исторические identities и доступность evidence

Обе Testing receipts неизменны:

- `usw/reviews/task/align-behavior-eval-opt-in/1.1-align-eval-guidance/testing-v2-c2-20261129.md`: SHA-256 `338e66fc6f8cd160d03205c8361a924d0860f2749901f93dd3dac77a435c3a0d`.
- `usw/reviews/task/align-behavior-eval-opt-in/1.1-align-eval-guidance/testing-final-currentness-c2-20261129.md`: SHA-256 `82272254ee53b376e2b46e60292ecd4d0bf039625817d9893211ad5cbbb8245f`.

Самостоятельно разобраны и пересчитаны все 34 reviewed identities последней receipt: 34/34 совпали. Семь historical active путей разрешены только через карту выше; семь остальных repo путей проверены в archive candidate. Оставшиеся 20 `.usw/state` identities прочитаны по явно переданным абсолютным локальным путям под `/Users/leonidkim/Documents/projects/usw/`: `align-close` (4), `align-testing` (5), `align-final-testing` (11). Это доступное локальное evidence этой машины; в archive candidate эти 20 файлов не поставлены, перенос в архив не создаёт для них переносимых repo ссылок. Полный read-path → hash inventory записан в локальном `facts.json`, указанном ниже.

Старые относительные active пути в подписанных receipts/evidence остаются историческими и не редактировались. Их hashes не переатрибутированы новым путям: каноническую связь утверждает только эта квитанция. V2 tasks pin `308c3a58e785c097f5f490f5ad94995ccaddc286c28220e19618c32be4097aaf` остаётся историческим до checkbox; final-currentness и архивный tasks pin — `e354e15584379cf72b578d8913910b0c371c5901cc8a49530ac0a85e0b016915`. Архивный gate не расширяет приёмку прежних IDs: `test-c2-independent-plan`, `dev-c2-strict-status`, `dev-c2-semantic`, `dev-c2-atomic`, `dev-c2-scope` сохраняют прежнюю область. F04/startup native gates остаются OPEN.

Локальные независимые artifacts проверки:

- `/private/tmp/usw-control-20261130-99uj0cq5/align-c2-archive/.usw/state/align-archive-review/facts.json`, SHA-256 `900f23c0e193f9d925f18b324488274398ba68d8988da2dff04b8374adc558ab` — все 34 read paths и hashes, входные pins, scope, Source, index и summary.
- `/private/tmp/usw-control-20261130-99uj0cq5/align-c2-archive/.usw/state/align-archive-review/check.log`, SHA-256 `d013ddd3014bb37d1d8b9bcafe1ae4fffd81105fd904eff8bd30e097e302109e` — свежий полный readback архивного gate.
- `/private/tmp/usw-control-20261130-99uj0cq5/align-c2-archive/.usw/state/align-archive-review/pinned-validate.stdout`, SHA-256 `6b8473764dda58d591cf9c9712345f7427707f793666ec995b920162fb793ea7` — свежие 27/27.

V1/V2, evaluation, native, suite повторно не запускались. External calls, probes, install, commit и операции с main/index не выполнялись. В своей копии index остался неизменным и unstaged; `git diff --check HEAD` прошёл. Записаны только эта новая квитанция и `.usw/state/align-archive-review/`.
