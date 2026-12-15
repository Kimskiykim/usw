---
name: export-external-sync-bundles
description: Use when exporting, receiving, or converging self-contained .sync packages between Git repositories, including scoped patch handoffs, divergent histories, rename preimages, or a canonical internal tracked-tree snapshot for an external mirror.
---

# Git Sync Bundles

## Выбор режима

Подготовь или проверь локальный пакет `.sync`. Не выполняй передачу, отправку
почты, коммит, push или принудительную синхронизацию.

| Задача | Режим | Инструкция |
|---|---|---|
| Выбранные изменения от известной версии, проверка путей и переименований | patch | [validation-and-outputs.md](references/validation-and-outputs.md) |
| Приведение внешнего зеркала к содержимому внутреннего репозитория | snapshot/converge | [snapshot-converge.md](references/snapshot-converge.md) |

Для обоих форматов проверь [границы записи](references/repository-contract.md).
Выбирай отдельные свободные пути `--report`, `--output` и `--replacement-output`
вне приёмника. При конфликте смотри stderr. Для повтора нужен новый путь отчёта.

Для текста допустим только LF. CR в итоговом тексте останавливает экспорт
с `TEXT_EOL_NOT_LF`. Двоичные файлы с `-text` переносятся байт в байт.

## Выбранные изменения

Команды `scripts/sync_workflow.py export|receive` оставляют приёмник без
изменений. Кандидат для восстановления переименований записывается только
по запросу `--replacement-output`. Проверяй индекс и рабочую копию отдельно.
При `INDEX_CONTRACT_ONLY` остановись с `UNSAFE_STOP`. Если атрибут `-text`
двоичного файла с CR остался вне патча, возможен `ATTRIBUTE_SCOPE_MISMATCH`.
Не создавай пустых файлов вместо исходников переименования, не правь патч
вручную, не используй `--reject` и не применяй `--3way` автоматически.

## Снимок

До экспорта проверь все отслеживаемые файлы выбранного коммита, включая
`.env`. Если в них есть недопустимые данные, остановись.

```bash
python scripts/repo_snapshot_sync.py export CANONICAL_REPO --direction internal-to-external --output PACKAGE.sync --report export.json --acknowledge-full-snapshot
python scripts/repo_snapshot_sync.py inspect PACKAGE.sync
python scripts/repo_snapshot_sync.py plan PACKAGE.sync TARGET_REPO --report plan.json
```

Plan оставляет приёмник без изменений. Покажи пакет, цель, HEAD и списки
`add`, `replace`, `delete`, `unchanged`. Только после отдельного разрешения
на эти изменения используй `usage.apply` из просмотренного отчёта. В примере
замени `PLAN_SHA256` значением `plan_sha256` из него. При `STALE_PLAN` повтори
Plan и запроси подтверждение нового списка.

```bash
python scripts/repo_snapshot_sync.py apply PACKAGE.sync TARGET_REPO --confirm-converge --plan-sha256 PLAN_SHA256 --report apply.json
```

Base85+gzip/tar is transport encoding, not encryption or a security control. No stealth or DLP-evasion behavior is allowed; scanner passage does not mean approval. Review tracked scope and use a corporate-approved channel before any future transfer.

Снимок по умолчанию содержит все отслеживаемые файлы, включая `.gitignore`.
Каталог `.git` и неотслеживаемые файлы исключены. Apply меняет рабочую
копию и индекс, в том числе удаляет отслеживаемые файлы вне снимка.
Посторонние локальные файлы сохраняются.

## Завершение

Выдавай пакет как готовый к применению только после проверки в одноразовой
копии приёмника. Для экспорта снимка или его применения к реальным
репозиториям AEF/PD/ACP требуется отдельное явное разрешение.
