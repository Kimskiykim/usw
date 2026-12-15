# Internal planning review: preserve-review-walkthrough-origin

- Gate: `internal`
- Owner role: `Analysis`
- Subject: `change/preserve-review-walkthrough-origin`
- Reviewed scope: только планирование указанного change и связанные публичные требования и исходные факты; реализация и её приёмка не проверялись.
- Previous attempt: `none`
- Reviewer: `AgentMiracle`, независимый принимающий
- Verdict: `accepted`
- Timestamp: `2026-11-11T01:08:21Z`
- Findings: [результат и замечание](#findings)
- Контекст leaf contract: `c1`; это non-task review, а не принятие выполнения task.
- Фактическая source identity проверенной копии с host fixture `handoff: false`: `usw-source-v1:6b532e4b5441d8ccef28f99d10f58680f89086620d416efd760749e488f72a0f`, 558 entries. Идентичность пересчитана по конфигурации этой копии.
- Принятая база до fixture, по переданному контексту и design: `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2`, 558 entries; для этой проверки не выдаётся за текущую source identity. Fixture не входит в поставку; её восстановление и конечная идентичность — будущая работа владельца freeze.
- Implementation evidence: отсутствует; apply, runtime и проверки реализации не выполнялись. Идентификаторы Development/Testing evidence здесь не создаются.

## Независимые сценарии до плана

Не позднее `2026-11-11T01:05:58Z` сценарии переданы координатору сообщением до чтения артефактов этого change. Из требований и обычной задачи выведены: фактически выбранный local, включая local-first, продолжает с `--local`; явно выбранный shared при одноимённом local — с `--shared`; неявно выбранный shared продолжает с `--shared`, даже если local появился позже; недоступный доверенный origin не угадывается. Ревью, slug, проверка identity, append-only и границы полномочий сохраняются. Доступные решения и gates не заменяются предположениями; пример shared-запуска не является универсальной командой продолжения.

## Findings

Блокирующих замечаний к planning не найдено. Текущий FLOW действительно безусловно выводит `--shared` в шаге 4, а skill передаёт фактический `flow_origin`; допустимые значения runner — `local` и `shared`. План различает их, сохраняет исходный вход и отсутствие догадки, даёт DoD и V1/V2 в leaf, учитывает известные main spec и карточку до freeze и оставляет другие части AUD-I17 открытыми. Текущий индекс отражает открытую карточку. Проектный flow не является устанавливаемым примером, а правка готового flow сама по себе не изменяет skill или установку.

Неблокирующее уточнение для будущего V2: «до такого ответа» не следует читать как требование повторно спрашивать уже полученное конкретное, явно выраженное решение по соответствующей находке и желание немедленной реализации. Общий мандат цели сам по себе не является таким решением для новой находки; при неразрешённом конкретном выборе должен сохраниться предусмотренный FLOW диалог. Прямые человеческие gates ручных init, Show и Resume не отменяются. До фактического наблюдения локального исполнения и предусмотренного решения пользователя runtime остаётся непроверенным; незавершённую проверку нельзя выдавать за полную приёмку.

## Проверенная идентичность leaf

В этой редакции полный raw `task.md` — bytes `[0,8879)`, SHA-256 `0090568f600597e069eeba377667443bfddb295c597c3735363dc08d0080bf9c`. Конкретный raw стабильный префикс `[0,8685)` имеет SHA-256 `6eb23290958376c9e32e88bee76dfd7e3173946af5e5fe77587a51df2b438abe`. Отдельный метод normalized contract — взять bytes до заголовка `## Milestone log`, применить `rstrip()` и добавить один LF; в этой редакции его digest случайно равен raw-префиксу. Это разные методы, не общий raw hash файла. Полный raw префикс до заголовка включает дополнительный LF: `[0,8686)`, SHA-256 `137c06b68d7aa3a176f1224e3f71866648c0f8d126e7772d7e8d4cca0ca79b9a`.

## Идентичности проверенных артефактов

Канонические project-relative пути отсортированы; SHA-256 вычислен по полным raw bytes каждого текущего файла. Для больших действующих документов проверены относящиеся к предмету разделы.

| Path | SHA-256 raw bytes |
| --- | --- |
| `AGENTS.md` | `9e4bd0b0e2a3821a6cb80108e6b089f9499c6999f36072e8099a6b316e8688a8` |
| `GIGACODE.md` | `605a3e660f3d6dc06d0a6d5249e270d985a91b4cd8231986734c92bd9ff4c2ed` |
| `docs/goals/usw-improvement-next.md` | `53b1bdf58c72e914a83984a0ddd695ebcecf71e8939e56e7b0b16ddc68e1ba0f` |
| `docs/goals/usw-product-and-process.md` | `9ea241886921a63639bb7a14545b49501aa6565ca454181954b2290048b058da` |
| `docs/retrospectives/2026-11-11-usw-improvement.md` | `df8c66db60c1dbb1dfa6cc9036096e7a34c365ca83119c0379c0d0c9f1844623` |
| `openspec/changes/preserve-review-walkthrough-origin/.openspec.yaml` | `b8f20def63a86ae4075c5499ff9ed413265d8704692a8493712424dc3f28d8e3` |
| `openspec/changes/preserve-review-walkthrough-origin/design.md` | `a79c4cbd14b99c35c0c05fb9df027ce97318dbedc9a2de6d9fb34858c686ba2b` |
| `openspec/changes/preserve-review-walkthrough-origin/proposal.md` | `66dcaecd52db085b0ece90f821e0afce3b75a162f670df3163906cb28b5dd9f2` |
| `openspec/changes/preserve-review-walkthrough-origin/specs/local-custom-flows/spec.md` | `f846ac62327306c6f53ee4264552af5da9e1aa98bf4ea03124a6cee6e142f6c9` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks.md` | `504a21044d114ae829a131106b18bb756059598d76b38a347f4d1ef5b9e3bcfd` |
| `openspec/changes/preserve-review-walkthrough-origin/tasks/1.1-preserve-origin/task.md` | `0090568f600597e069eeba377667443bfddb295c597c3735363dc08d0080bf9c` |
| `openspec/context/08-process-conventions.md` | `b67958fa9d76909c9ae2a3f540eb69040f6318862433695a12209452d4809ded` |
| `openspec/specs/execution-artifacts/spec.md` | `02b712c178a7083beab91b3442cd1d5e4c8005df446cb74e2151483aa8fb5605` |
| `openspec/specs/flow-examples/spec.md` | `f36b94b953a1328b71367e3a41de3c9b9bc29808556df390a0a6c1fa0199525c` |
| `openspec/specs/live-operation-state/spec.md` | `e6fe4caa5dd4ad1d6336aa0b9cf2f1160603bd641ef59b9e07aafd3e638f92d3` |
| `openspec/specs/local-custom-flows/spec.md` | `2c63fe951d976c057591de114c5a0a7d866873746005edba245bd3d2c6dd8ec1` |
| `openspec/specs/text-flow-execution/spec.md` | `cf539f64222d4ecbd780e150f8433ba9d04ca6f528a96548de674b1b2b513aff` |
| `skills/usw-run-flow/SKILL.md` | `8714d69c97df579a47f6d6cbbe3aa2e121fd35b9e6657d430525d490f523a723` |
| `skills/usw-run-flow/scripts/run_flow.py` | `5c548df7ff72e5fd5eb125c554d6db895749bbcf882a34e5eeeda4321790f67f` |
| `tests/test_flow_orchestrator.py` | `20fce55d8c19ed902ae42c7d75c52433b5a36d1d7b45c117888bb2142ec1c302` |
| `usw.yaml` | `15f44784614012edeaccd0cd8eb94396ae441f928b8fdd96cf21f418586b251f` |
| `usw/BACKLOG.md` | `c80637ef6a700cc54a939a0bf99b345391de06e3e644236bd20d9c8a91ea7cf2` |
| `usw/backlog/AUD-I17.md` | `f8656806f5d5b1b2254b0e127f16acd30777339233cf41ff1a6bf5d1d663b922` |
| `usw/flows/review-walkthrough/FLOW.md` | `f0f133c12789ceb660432f105fd72b93c7c4e061184f83651099d3faea8b16cc` |
