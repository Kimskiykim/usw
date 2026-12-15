# Review receipt: internal-testing-agentmiracle-20261215T083022Z

- Gate: `internal`
- Owner role: `Testing`
- Subject: `change/serialize-flow-publication`
- Reviewed scope: [Публикация flow](../../../../openspec/changes/serialize-flow-publication/proposal.md) по AUD-S02, AUD-S07 и AUD-S16. Проверены [сценарии изменения](../../../../openspec/changes/serialize-flow-publication/tasks.md), [добавленное требование](../../../../openspec/changes/serialize-flow-publication/specs/local-custom-flows/spec.md) и его совпадение с [опубликованной спецификацией](../../../../openspec/specs/local-custom-flows/spec.md).
- Previous attempt or receipt: в первой проверке субагент передал замечания и результат повторного прогона устно в чате. Отдельной квитанции не было. Здесь зафиксирована новая проверка в чистой копии.
- Reviewer: AgentMiracle, независимый субагент `/root/critic_writer`
- Verdict: `accepted`
- Timestamp: 2026-12-15T08:30:22Z
- Evidence IDs or observed verification: на macOS с Python 3.11.9 в копии без `.git`, `.usw` и `.codex` команда `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -q` завершилась с кодом 0. Прошли все 70 [тестов](../../../../tests/test_flow_orchestrator.py).
- Findings: при первой проверке обнаружены подмена временного файла, смена корня при сохранении пакета и оставшаяся после ошибки блокировка. После исправлений повторные проверки прошли. Блокирующих замечаний в проверенной области нет.

## Наблюдения и границы

Согласно [инструкции по записи](../../../../skills/usw-create-flow/SKILL.md), [команда](../../../../skills/usw-run-flow/scripts/run_flow.py) повторно проверяет цель. Она сопоставляет корень из [конфигурации](../../../../skills/usw-initialize-project/scripts/init_usw.py) с подготовленным и сверяет идентичность объектов через [общий слой доступа](../../../../skills/usw-initialize-project/scripts/safe_access.py). Для обеих раскладок из двух конкурирующих правок одна сохранена, другая получила `stale_flow_target`. Запись другого имени прошла независимо. Подмена цели остановила запись до замены, комментарий в настройке корня не помешал публикации.

Отдельно проверено реальное ожидание занятой блокировки. Через 10 секунд оба способа доступа вернули `flow_locked` с путём. Исходные байты и чужой каталог блокировки сохранились.

Проверены доступ через дескриптор и принудительный доступ по пути на macOS. Нативная Windows и полный набор тестов проекта в этот прогон не входили. Сохраняются [ограничения защиты](../../../../openspec/changes/serialize-flow-publication/design.md) между `mkdir` и первым чтением атрибутов и после последней проверки.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/serialize-flow-publication/design.md` | `26cbc21004a8956d91e100d752431f68c6cff058ad96f66847d40674542595de` |
| `openspec/changes/serialize-flow-publication/proposal.md` | `1d293f692778a71bb8ebe022f5d39091c369387f10be259280fdab61940cdae2` |
| `openspec/changes/serialize-flow-publication/specs/local-custom-flows/spec.md` | `b1cd6cdb7360eaa3f1836efccb0d6e872a0b8e93590258c7b626c0c507f44651` |
| `openspec/changes/serialize-flow-publication/tasks.md` | `baac20420c4b5cc65b1166b0365481367b7c8f758e8501c78433e3cab7bd0ce7` |
| `openspec/specs/local-custom-flows/spec.md` | `50114cafa0afb247f843c839a168a84f1b4bab2fe49555854639fea422c8ff3d` |
| `skills/usw-create-flow/SKILL.md` | `5d15ed292373e8a6ccf0c01f1e7f7d7668ccb9cbe711fd1e2a6bf6c9914437a0` |
| `skills/usw-initialize-project/scripts/init_usw.py` | `71febc3676aa0dcc3592081039d953d86c185411d05b5334fd73af75f691c609` |
| `skills/usw-initialize-project/scripts/safe_access.py` | `ce84fe4439406f363f4297c5cc95a21b98fd4ad0a7c5673a5d1edb556af5e0aa` |
| `skills/usw-run-flow/scripts/run_flow.py` | `a757e6635d6f3f0be1955620e39d92c7091d4cb7a8d54407283c91f5a923a87d` |
| `tests/test_flow_orchestrator.py` | `a666384134369efd1d6d891cf752899593bf391ff5c6aedb1826e9744ef07bd4` |
