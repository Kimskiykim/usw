# Design

## Context

Мотивация и границы — [proposal](proposal.md). Наблюдения на
`fe68de1b674853d498867a9b771e67b1b8824c25`:

- `usw/flows/review-walkthrough/FLOW.md`, шаг 4: literal
  `$usw-run-flow --shared review-walkthrough "<ревью>; <slug>"` независимо от origin.
  Раздел «Запуск» показывает корректный пример явного shared-вызова;
  этот пример сам по себе не дефект.
- `skills/usw-run-flow/SKILL.md`, «Разрешение» и «Корневое исполнение моделью»:
  resolver возвращает `origin`, модель получает отдельный `flow_origin`.
  `local-custom-flows` уже определяет `--local`/`-l`, `--shared` и local-first.
- `tests/test_flow_orchestrator.py`,
  `test_local_precedes_shared_and_explicit_shared_wins`: проверяется выбор
  local без selector и shared при явном выборе. Адресных тестов команды
  `review-walkthrough` в `tests/` сейчас нет; поведение модели здесь не прогонялось.
- Это проектный flow, а не один из четырёх устанавливаемых examples
  (`flow-examples`). Шаблон для него не обнаружен; правка установки не нужна.

Принятая база до fixture: `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2`,
558 entries. Фактический источник этой копии:
`usw-source-v1:6b532e4b5441d8ccef28f99d10f58680f89086620d416efd760749e488f72a0f`,
558 entries; отличие — host fixture `handoff: false` в `usw.yaml`.
Описание и исходные bytes — `.usw/state/controller-bootstrap/`.
Fixture не является продуктовым исправлением. Planning home и `usw/flows`
исключены из source manifest, поэтому exact artifact identities нужны отдельно.

## Goals / Non-Goals

Цель дизайна — использовать уже доступный контекст invocation без расширения
runner. Scope и Non-goals — в proposal. Архитектурные основания:
`openspec/context/03-architecture.md` и `ADR/ADR-001-text-first-execution.md`.

## Decisions

1. В шаге 4 заменить безусловную команду двумя явными вариантами по
   `flow_origin`: `local` → `--local`, `shared` → `--shared`. Тот же вход ревью
   и slug остаётся в команде. Вариант без selector отвергнут: будущий lookup
   может выбрать другой origin. Копирование selector входной команды также
   неверно для local-first и для алиаса `-l`.
2. Источник — только уже разрешённый invocation. Не перечитывать entrypoint
   и не вызывать resolver заново ради формирования команды. Вход ревью,
   имя каталога и наличие локальной копии не заменяют `flow_origin`.
   Если доверенный origin недоступен, действует существующая остановка
   `decision_required` при существенной неоднозначности, без догадки.
3. Добавить узкое требование в существующую `local-custom-flows`; её область
   уже владеет local/shared selection. Новая capability или новый formatter
   для одной текстовой команды не нужны. Проверка текста — stable-token,
   разрешения — существующий Python runner; flow не превращается в parser.
4. Сохранить HUMAN-решения шага 3, отделение реализации и завершение запуска
   в шаге 4. Команда — новый вызов с продолжением предметного обсуждения по
   его журналу; это не обещание same-operation Resume и не разрешение apply.
5. Известные изменения main spec и карточки входят в apply до финального
   freeze. В карточке связать только эту часть с change и оставить остальное
   открытым; не создавать преждевременных фактов приёмки. Факты последующей
   независимой приёмки хранятся в существующих excluded evidence/receipts.

## Risks / Trade-offs

- Stable-token тест не доказывает исполнение текста моделью → независимое
  чтение и реальные наблюдения проверяются отдельно по leaf task.
- Source manifest исключает flow → кроме source фиксировать raw identity
  самого `FLOW.md` и каждого проверяемого артефакта.
- Начальный fixture влияет на source → владелец будущего freeze исключает
  его из поставки и пересчитывает source до применимых финальных проверок;
  текущий writer fixture не меняет.
- Полный runtime-сценарий требует явного решения человека → остановиться
  на HUMAN gate; ролевой агент не подставляет ответ за человека.

## Migration Plan

Изменение читаемого при запуске проектного flow не требует переустановки
неизменённых skills. Потребители ранее скопированного local flow обновляют его
только отдельным разрешённым действием; change не переписывает чужие копии.
Откат — вернуть конкретную правку шага 4, нормативного требования и теста,
сохранив историю состоявшихся решений и проверок.
