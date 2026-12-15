# Review receipt: internal-testing-agentmiracle-20261215T091723Z

- Gate: `internal`
- Owner role: `Testing`
- Subject: `change/serialize-flow-publication`
- Reviewed scope: повторная проверка [публикации flow](../../../../openspec/changes/serialize-flow-publication/proposal.md) по AUD-S02, AUD-S07 и AUD-S16 после правок переносимости тестов. Проверены [сценарии записи](../../../../openspec/changes/serialize-flow-publication/tasks.md), поведение CLI с UTF-8, LF и CRLF и соответствие реализации требованию.
- Previous attempt or receipt: [предыдущее ревью Testing](internal-testing-agentmiracle-20261215T090515Z.md).
- Reviewer: AgentMiracle, независимый субагент `/root/critic_writer_retest`
- Verdict: `accepted`
- Timestamp: 2026-12-15T09:17:23Z
- Evidence IDs or observed verification: на macOS с Python 3.11.9 в чистой копии рабочего дерева без `.git`, `.usw` и `.codex` команда `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -q` дважды завершилась с кодом 0. В обычном окружении и при `PYTHONIOENCODING=cp1252` прошли все 70 тестов за каждый прогон.
- Findings: [прежние замечания](internal-testing-agentmiracle-20261215T083022Z.md) о подмене временного файла, смене корня при сохранении пакета и оставшейся после сбоя блокировке повторно проверены. Исправления действуют. Новых замечаний нет.

## Сверка версии

Из 11 файлов предыдущей квитанции изменился только [модуль тестов](../../../../tests/test_flow_orchestrator.py). В нём для записи заданы LF, для проверки CLI передаются байты через stdin, а для текстового обмена в `FlowWriteReviewTests.cli` указана UTF-8. В [основной спецификации](../../../../openspec/specs/local-custom-flows/spec.md) требование «Согласованная публикация flow» встречается один раз и вместе с тремя сценариями побайтно совпадает с [дельтой](../../../../openspec/changes/serialize-flow-publication/specs/local-custom-flows/spec.md).

## Результаты

В восьми дополнительных проверках [команда записи](../../../../skills/usw-run-flow/scripts/run_flow.py) получила через stdin текст в UTF-8 с кириллицей и эмодзи. Проверены плоская и пакетная раскладки, LF и CRLF, значения `ascii` и `cp1252` для `PYTHONIOENCODING`. Байты файла и значение Markdown из JSON после кодирования в UTF-8 совпали с входными байтами. Повтор с прежним токеном вернул код 2 и `stale_flow_target`, сохранив файл.

На обоих [способах доступа](../../../../skills/usw-initialize-project/scripts/safe_access.py) и в обеих раскладках из двух конкурирующих правок сохранилась первая. Второй процесс получил `stale_flow_target`. Запись другого имени прошла независимо. Подмена каталога или временного файла остановила замену и сохранила чужие объекты. Смена корня в [настройках](../../../../skills/usw-initialize-project/scripts/init_usw.py) остановила запись до замены, эквивалентная правка пути с комментарием позволила её завершить.

После однократного сбоя чтения атрибутов блокировки повтор с исходным токеном прошёл. В обеих раскладках и на обоих способах доступа блокировка сохранялась при перечитывании результата и исчезала после возврата из функции.

При занятой блокировке получен `flow_locked` с путём, как указано в [инструкции записи](../../../../skills/usw-create-flow/SKILL.md). Без подмены часов ожидание заняло 10,020 с при доступе через дескриптор и 10,009 с при доступе по пути. Исходный файл, его байты и чужой каталог блокировки сохранились.

## Границы

Оба способа доступа проверены на macOS. Нативная Windows и полный набор тестов проекта в эти прогоны не входили. Сохраняются [ограничения защиты](../../../../openspec/changes/serialize-flow-publication/design.md) между созданием каталога и первым чтением атрибутов и после последней проверки.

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
| `tests/test_flow_orchestrator.py` | `d404730cccbc3b23a7803fd1bd4e0c9e92a36ce402cd2d67a0d879f3f6a640e8` |
| `usw/reviews/change/serialize-flow-publication/internal-testing-agentmiracle-20261215T083022Z.md` | `96f103c133f9a7f753b8ce97da1bec61765f877bfa8a976283ba6826c2dd581f` |
| `usw/reviews/change/serialize-flow-publication/internal-testing-agentmiracle-20261215T090515Z.md` | `a53f41b4149fbf2099766d650112f599bce33a1bdce7d055c817a7657efa6094` |
