# Development evidence: 1.1-linked-evidence

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-v1-targeted | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-11T19:33:55.409910+00:00 |
| dev-linked-v1-suite | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-11T19:34:16.014446+00:00 |
| dev-linked-v1-strict | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `openspec validate allow-linked-review-evidence --strict` | passed | 2026-11-11T19:34:17.106647+00:00 |
| dev-linked-v1-diff | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `git diff --check` | passed | 2026-11-11T19:34:17.131604+00:00 |
| dev-linked-v1-selfcheck | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 .usw/state/linked-evidence-development/selfcheck.py` | passed | 2026-11-11T19:34:51.592840+00:00 |

## V1 и идентичности

Проверенный HEAD: `db10f4efc7cf980dc9c157b7df3e37c6a0125f1b`. Полный canonical manifest: `.usw/state/linked-evidence-development/source-manifest.bin`, SHA-256 `1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3`, записей: 559. Исключены `.git`, `.usw` и configured roots `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. До и после команд bytes manifest и указанных артефактов совпали. Flow вне manifest, его raw SHA-256: `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270`.

Task `c2`: полный raw файл 11603 bytes, SHA-256 `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`. Raw byte range `[0,11134)` до разделяющего LF имеет SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`; заголовок `## Milestone log` начинается с byte 11135. Отдельный normalized digest по `split("\n## Milestone log\n", 1)[0].rstrip() + "\n"`: `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`. Совпадение hashes не смешивает методы.

Фактические команды, время начала и конца, exit codes и SHA-256 журналов сохранены в `.usw/state/linked-evidence-development/v1.json` и `selfcheck.json`. Целевой запуск: 10/10, полный suite: 327/327, strict: valid; exit каждого 0. `selfcheck.py` сопоставил delta с main spec, неизменность шагов 3–7, ссылки, G1 receipt и identities. Индекс не требует правки: AUD-I17 остаётся открытой, origin и структурный остаток сохранены. Точная семантика и фактическое применение относятся к независимому V2, этот файл не утверждает приёмку или Delivery.

Перед реализацией новый структурный тест завершился ожидаемым FAIL из-за отсутствующей main spec; raw `.usw/state/linked-evidence-development/red.log`, SHA-256 `2127a411f3d00e4ef9a1d7de43c433a5b12227b33b4ddc4e151496580a546f3b`; точные часы начала и конца этого предварительного прогона не записаны. Изменений `SKILL.md` нет; behavior evals и обращения к моделям не запускались.

## SHA-256 артефактов при V1

- `usw/flows/review-fix-and-backlog.md`: `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270`
- `openspec/specs/scoped-review-fix/spec.md`: `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05`
- `tests/test_flow_scenarios.py`: `a6d50cff033f0233ba755e6f8b18466ea7f82213af3f74fb78c4151bf58416b8`
- `usw/backlog/AUD-I17.md`: `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba`
- `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md`: `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64`
- `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md`: `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`
- `openspec/changes/allow-linked-review-evidence/tasks.md`: `eb9e0f8733dcc69ea1d10d77148dd00513b087e9b3584dc53a6a735501ffc1f3`

`tasks.md` выше — до отметки checkbox; сам checkbox не входит в product source.
