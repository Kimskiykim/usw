# AUD-F09 — В рецепте ревью пересекаются условия веток. Дефект инструкции

- Статус: принято
- Приоритет: P2
- Категория: находка аудита
- Действие: Развести disagreement, согласованное approve/reject и неполный ответ в рецепте subagent-review.
- Условие возврата: следующая правка рецепта
- Критерий готовности: каждая комбинация имеет ровно один исход; политику недоступного reviewer выбирать отдельно.
- Источник: [Аудит F09](/Users/leonidkim/Documents/projects/usw/usw/reviews/skills-prompts-audit-2026-10-03/REVIEW.md:96)
- Результат: сводный GATE отдельно обрабатывает неполный набор, полное одобрение, полное отклонение и расхождение. Доработка возможна по уже согласованной ветке. Действия при технической недоступности reviewer-а по-прежнему задаёт конкретный flow.
- Основание: [OpenSpec clarify-subagent-review-verdicts](../../openspec/changes/archive/2026-12-02-clarify-subagent-review-verdicts/proposal.md), [рецепт ревью субагентами](../../skills/usw-create-flow/references/recipes/subagent-review.md) и [независимая приёмка](../reviews/task/clarify-subagent-review-verdicts/1.1/g4-aud-f09-c1-delivery-20261202.md). Проверены 39 наборов и точные контрактные токены.
