# AUD-I13 — Разрешения на внешние действия и ожидание событий

- Статус: исправлено
- Приоритет: P3
- Категория: рекомендация
- Действие: External-action-approval/external-event-wait/input-preflight: учитывать действующее разрешение на точный эффект, не обещать durable resume без handoff, различать ответ человека и внешний blocker.
- Условие возврата: следующая правка рецептов
- Критерий готовности: нет повторного запроса того же разрешения или необоснованного обещания восстановления.
- Источник: [Аудит и рекомендации](../reviews/skills-prompts-audit-2026-10-03/REVIEW.md)
- External-event-wait: [рецепт](../../skills/usw-create-flow/references/recipes/external-event-wait.md) различает ручной повторный вход при выключенном handoff и восстановление по действующему контракту при включённом; [change](../../openspec/changes/archive/2026-11-10-condition-external-event-resume/proposal.md).
- Input-preflight: [route-missing-input-by-owner](../../openspec/changes/archive/2026-11-11-route-missing-input-by-owner/proposal.md); различение ответа человека и внешнего препятствия принято независимой проверкой и интегрировано в dev (`fe68de1b674853d498867a9b771e67b1b8824c25`). На этом этапе оставалось уточнить разрешения в external-action-approval.

## Выполнение

- 15 декабря 2026 года. В external-action-approval отделены запрошенное действие, подтверждённая область и отсутствие разрешения. Добавлены проверки с локальным имитатором.
