# Review receipt: internal-testing-agentmiracle-20261215T090515Z

- Gate: `internal`
- Owner role: `Testing`
- Subject: `change/serialize-flow-publication`
- Reviewed scope: повторная проверка [публикации flow](../../../../openspec/changes/serialize-flow-publication/proposal.md) по AUD-S02, AUD-S07 и AUD-S16 после переноса редакторских правок `clarify-state-requirements`. Проверены [сценарии записи](../../../../openspec/changes/serialize-flow-publication/tasks.md), реализация и совпадение требования с основной спецификацией.
- Previous attempt or receipt: [предыдущее ревью Testing и его замечания](internal-testing-agentmiracle-20261215T083022Z.md).
- Reviewer: AgentMiracle, независимый субагент `/root/critic_writer_retest`
- Verdict: `accepted`
- Timestamp: 2026-12-15T09:05:15Z
- Evidence IDs or observed verification: на macOS с Python 3.11.9 в чистой копии рабочего дерева без `.git`, `.usw` и `.codex` команда `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -q` вернула код 0. Прошли все 70 [тестов](../../../../tests/test_flow_orchestrator.py).
- Findings: прежние замечания о подмене временного файла, смене корня при сохранении пакета и оставшейся после сбоя блокировке повторно проверены. Исправления действуют. Новых замечаний нет.

## Сверка спецификации

Из десяти файлов предыдущей рецензии изменился только [основной текст local-custom-flows](../../../../openspec/specs/local-custom-flows/spec.md). Блок «Согласованная публикация flow» встречается один раз. От заголовка до конца третьего сценария он побайтно совпадает с [добавленным требованием](../../../../openspec/changes/serialize-flow-publication/specs/local-custom-flows/spec.md).

## Проверка записи

В обеих раскладках из двух процессов с общим токеном первый сохранил свои байты, второй получил `stale_flow_target`. Запись другого имени прошла, пока первое имя было занято. При подмене каталога или временного файла [команда записи](../../../../skills/usw-run-flow/scripts/run_flow.py) остановилась до замены и сохранила чужие объекты. Смена корня из [конфигурации](../../../../skills/usw-initialize-project/scripts/init_usw.py) остановила запись. Эквивалентная правка пути с комментарием позволила её завершить.

Дополнительно на обоих [способах доступа](../../../../skills/usw-initialize-project/scripts/safe_access.py) и в обеих раскладках проверен однократный сбой чтения атрибутов блокировки. После ошибки каталог блокировки исчез, повтор с исходным токеном прошёл. При перечитывании сохранённого Markdown блокировка ещё существовала и после завершения записи была снята.

При занятой блокировке без подмены часов получен `flow_locked` с путём, как указано в [инструкции записи](../../../../skills/usw-create-flow/SKILL.md). Ожидание заняло 10,009 с при доступе через дескриптор и 10,018 с при доступе по пути. Исходный файл, его содержимое и чужой каталог блокировки сохранились.

## Границы

Оба способа доступа проверены на macOS. Нативная Windows и полный набор тестов проекта в этот прогон не входили. Сохраняются [ограничения защиты](../../../../openspec/changes/serialize-flow-publication/design.md) между созданием каталога и первым чтением атрибутов, а также после последней проверки.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/serialize-flow-publication/design.md` | `26cbc21004a8956d91e100d752431f68c6cff058ad96f66847d40674542595de` |
| `openspec/changes/serialize-flow-publication/proposal.md` | `1d293f692778a71bb8ebe022f5d39091c369387f10be259280fdab61940cdae2` |
| `openspec/changes/serialize-flow-publication/specs/local-custom-flows/spec.md` | `b1cd6cdb7360eaa3f1836efccb0d6e872a0b8e93590258c7b626c0c507f44651` |
| `openspec/changes/serialize-flow-publication/tasks.md` | `baac20420c4b5cc65b1166b0365481367b7c8f758e8501c78433e3cab7bd0ce7` |
| `openspec/specs/local-custom-flows/spec.md` | `52e4070ea7d9297fb58fef5cb99f9d39033805d42363708a752060725a850908` |
| `skills/usw-create-flow/SKILL.md` | `5d15ed292373e8a6ccf0c01f1e7f7d7668ccb9cbe711fd1e2a6bf6c9914437a0` |
| `skills/usw-initialize-project/scripts/init_usw.py` | `71febc3676aa0dcc3592081039d953d86c185411d05b5334fd73af75f691c609` |
| `skills/usw-initialize-project/scripts/safe_access.py` | `ce84fe4439406f363f4297c5cc95a21b98fd4ad0a7c5673a5d1edb556af5e0aa` |
| `skills/usw-run-flow/scripts/run_flow.py` | `a757e6635d6f3f0be1955620e39d92c7091d4cb7a8d54407283c91f5a923a87d` |
| `tests/test_flow_orchestrator.py` | `a666384134369efd1d6d891cf752899593bf391ff5c6aedb1826e9744ef07bd4` |
| `usw/reviews/change/serialize-flow-publication/internal-testing-agentmiracle-20261215T083022Z.md` | `96f103c133f9a7f753b8ce97da1bec61765f877bfa8a976283ba6826c2dd581f` |
