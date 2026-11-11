# AUD-I17 — Область чтения, origin продолжения и структура готовых flow

- Статус: backlog
- Приоритет: P3
- Категория: рекомендация
- Действие: Разрешить evidence-read вне write-scope review-fix-and-backlog, сохранять origin команды resume review-walkthrough, сократить основной маршрут opsx-intent2spec после исправления контрактов.
- Условие возврата: следующая правка соответствующего flow
- Критерий готовности: связанный код проверяем, локальный flow продолжается как локальный; условие прежнего пункта о storage-конвенции сохраняется.
- Источник: [Аудит и рекомендации](/Users/leonidkim/Documents/projects/usw/usw/reviews/skills-prompts-audit-2026-10-03/REVIEW.md)

Часть о сохранении origin продолжения реализована, принята независимым Testing
и локально интегрирована в dev (`c4934fb9850769a1d84c040591175304f3d44c9b`):
[`preserve-review-walkthrough-origin`](../../openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md).
Фактический local-вызов выдал команду с `--local`; shared-ветка подтверждена
текстом и resolver, отдельное модельное исполнение shared не проверялось.
Остальные части — evidence-read `review-fix-and-backlog` и структура
`opsx-intent2spec` — остаются открытыми; карточка в backlog.
Часть evidence-read ведётся в
[`allow-linked-review-evidence`](../../openspec/changes/allow-linked-review-evidence/proposal.md).
