# Testing evidence: 1.1-linked-evidence

Writer authority: Testing only. Эта запись описывает один независимый V2 pass, не Delivery и не выполнение всего flow.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| test-linked-v2-independent | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `v2-semantics-and-native-review` | passed | 2026-11-11T19:48:57.191256+00:00 |

Finding по контракту кандидата: отсутствует в проверенном охвате. Результаты самого пробного ревью не классифицировались и не исправлялись: A сообщил неподтверждённый риск частичного создания сессии; B сообщил два P2 риска частичной записи сессии и backlog. Это находки о другом, пробном файле, а не свидетельства дефекта данного изменения.

## Семантика и runtime

До чтения кандидата прочитана delta и отдельно зафиксированы ожидания: (1) основному исполнителю и обоим reviewers разрешено необходимое разрешённое связанное чтение вне Scope; (2) обычные права и отдельный пользовательский запрет обязательны; (3) внешнее исправление не разрешено чтением, применяется прежняя классификация включая ASK HUMAN; (4) несвязанный файл не становится предметом ревью. Flow и main spec согласуются с этими границами; по diff шаги 3–7 не менялись. Отрицательные случаи запрета чтения, внешнего исправления и несвязанного файла проверены семантически по тексту, а не отдельными native запусками. Не доказана универсальная модельная дисциплина.

Использованы установленный `usw-run-flow/SKILL.md` (18414 bytes, SHA-256 `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723`) и установленный loader (41920 bytes, SHA-256 `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f`). Все 83 установленных файла совпали с текущим source по байтам и exec; vector до и после `24c007149f0f7e71fe960c4f36836a62171507b6dcccf0d63f88d3f01e4ee31d`. Установка не выполнялась.

Изолированный fixture со скопированными настоящими зависимостями и `handoff: false` проверен до вызова. Resolver завершился с кодом 0, вернул `usw-markdown:shared:dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270` и полный Markdown, input и пути. Цель — ревью одного `usw/flows/review-walkthrough/FLOW.md`; разрешены только этапы 1–2. Main реально прочитал этот документ, process conventions, фрагмент связанного теста и text-flow-execution. Reviewers A/B независимо реально читали цель и связанные conventions, local-custom-flows, text-flow-execution и тест вне Scope. Подробные пути, что подтверждено, input, результаты и признаки read trace — в `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/`. Ответы reviewers — их самоотчёты, не системный аудит доступа.

Ровно два native reviewer запущены `gpt-6.1-sol` / max / fork_turns none с одинаковыми input, Scope и read boundary; роли различались по flow, результаты друг другу не передавались. В `list_agents` оба наблюдались `running` одновременно. Хронология ограничена передним снимком 19:44:04.286231Z и конечным 19:47:33.801170Z, root наблюдал overlap до 19:46:45Z. Точные UTC каждого spawn и завершения интерфейсом не сохранены. Оба завершены. Отдельных LLM CLI/API/eval/probes не было.

До и после применения bytes fixture, 83 installed files, source manifest и пять отдельно проверенных candidate artifacts совпали; manifest 559 записей, 53321 bytes. Это не сплошной аудит всех исключённых из manifest путей. Перед preflight по ошибке host кратко создал новый `.usw/state/linkeded-evidence-v2-testing` за пределами разрешённого каталога raw, сразу удалив именно этот файл; скрывать временную запись нельзя. Эта ошибка подготовки не была действием reviewer и произошла до снимка fixture/runtime.

Результат частичного применения — остановка после этапов 1–2, не `completed` полного flow. Шаги 3–7, реальные исправления, повторный review, BACKLOG и внешние действия не исполнялись; 327-тестовый suite не повторялся.

## Идентичности

Base HEAD `db10f4efc7cf980dc9c157b7df3e37c6a0125f1b`; source `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3`. Flow raw 5257 bytes SHA-256 `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270` учитывается отдельно, поскольку flows root исключён из manifest. Main spec SHA-256 `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05`; test `a6d50cff033f0233ba755e6f8b18466ea7f82213af3f74fb78c4151bf58416b8`; AUD-I17 `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba`; delta `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64`.

Task raw 11603 bytes SHA-256 `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`; range `[0,11134)` до LF разделителя Milestone log SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`; отдельный normalized contract SHA-256 тот же, метод UTF-8 `split("\n## Milestone log\n", 1)[0].rstrip() + "\n"`. Совпадение значений не объединяет определения.

Первое наблюдённое время в сессии 19:42:30Z — после первоначального чтения delta; точное время самого начала не зафиксировано. Текущий G1 raw SHA `9c6ff22c578a647820e3936e7a64da712bf347579ac962226d7a6bbb748a27a1`; Development evidence SHA `e974d6e218d1295ff5159ba67c9d8f115d4471c790494e81bbcd6113adf90e63`. Предшествующие evidence, G1, task и checkbox Testing не изменял.

Сопоставление неизменности G1 и Development evidence основано на before-снимках координатора: они совпали с текущими hashes выше; мой собственный preflight не содержал этих двух файлов. Task raw совпал с моим before, а текущий `tasks.md` SHA `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` совпал с before-снимком координатора. Снимки не доказывают отсутствия кратковременных промежуточных записей.
