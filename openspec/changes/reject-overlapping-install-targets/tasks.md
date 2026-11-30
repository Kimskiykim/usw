## 1. Регрессия и минимальный preflight

- [x] 1.1 В `tests/test_install.py` добавить sandboxed fixture для exact C‑01: одинаковые `QWEN_HOME`/`CLAUDE_HOME`, отдельные Codex назначения, `all` без `--force`; добавить вариант `QWEN_HOME=${HOME}/.agents` с пересечением только skills Qwen/Codex; DoD: исходный код воспроизводит дефект, новый код даёт ненулевой exit до первой записи, 0 активаций, stderr называет путь и обоих агентов. Proof: сохранённые команда, exit, stdout/stderr, полное дерево типов/bytes/symlink до и после; только временные назначения внутри fixture.
- [x] 1.2 В `install.sh` до `install_agent` проверять повторы вычисленных строк current skill/command target выбранных агентов без `--force`; DoD: нет mkdir/staging/legacy cleanup до отказа, существующий source/target preflight не ослаблен, нет новых зависимостей/канонизации. Proof: regression 1.1 зелёная, проверка `sh -n install.sh`, scoped diff.

## 2. Совместимость и контракт

- [x] 2.1 Добавить fixture-проверки обычного `all` (48 уникальных активаций), совпадения только с невыбранным Claude при `qwen` (16 активаций), общего Qwen/Claude с `--force` (48 активаций, 32 пути, 16 повторов); DoD: exit 0, bytes и типы каждого результата соответствуют исходникам, bytecode отсутствует. Proof: локальные transcript и сравнение деревьев без host targets.
- [x] 2.2 Сохранить проверки занятых target без force, позднего исходника и позднего конфликта, per-component отказов/backup/cleanup/смешанной редакции, existing/dangling leaf symlink в обоих режимах и parent-symlink тест; DoD: действующие гарантии `component-installation` не изменились. Proof: весь `tests/test_install.py` проходит в sandboxed fixtures.
- [x] 2.3 Обновить или дополнить stable-token тесты уточнённого нормативного требования и сценариев; DoD: проверяются новый контракт и сохранённые contract tokens без копирования формулировок в skills. Proof: релевантные stable-token тесты зелёные. `SKILL.md` не меняется; behavior evals для этого scope не требуются.

## 3. Локальная приёмка будущей реализации

- [x] 3.1 Запустить `python3 -m unittest discover -s tests -v` и strict OpenSpec validate; DoD: все детерминированные проверки зелёные, сохраняются точные команды, exit и полный итог. Proof: воспроизводимый локальный report с SHA установщика, точными аргументами, изолированными `HOME`, `QWEN_HOME`, `CODEX_HOME`, `CLAUDE_HOME`, всеми назначениями внутри временного корня и before/after manifest; реальная установка, внешние вызовы и новая сессия агента не используются как критерий приёмки.
