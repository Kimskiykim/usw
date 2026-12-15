# AUD-I17 — Область чтения, origin продолжения и структура готовых flow

- Статус: исправлено
- Приоритет: P3
- Категория: рекомендация
- Действие: Разрешить evidence-read вне write-scope review-fix-and-backlog, сохранять origin команды resume review-walkthrough, сократить основной маршрут opsx-intent2spec после исправления контрактов.
- Условие возврата: следующая правка соответствующего flow
- Критерий готовности: связанный код проверяем, локальный flow продолжается как локальный; условие прежнего пункта о storage-конвенции сохраняется.
- Источник: [Аудит и рекомендации](../reviews/skills-prompts-audit-2026-10-03/REVIEW.md)

Часть о сохранении origin продолжения реализована, принята независимым Testing
и локально интегрирована в dev (`c4934fb9850769a1d84c040591175304f3d44c9b`):
[`preserve-review-walkthrough-origin`](../../openspec/changes/archive/2026-11-11-preserve-review-walkthrough-origin/proposal.md).
Фактический local-вызов выдал команду с `--local`; shared-ветка подтверждена
текстом и resolver, отдельное модельное исполнение shared не проверялось.
Чтение связанных доказательств в `review-fix-and-backlog` принято в
[`allow-linked-review-evidence`](../../openspec/changes/archive/2026-11-30-allow-linked-review-evidence/proposal.md).

## Выполнение

- 15 декабря 2026 года. В [opsx-intent2spec](../flows/opsx-intent2spec.md) критерии ревью вынесены из основного маршрута. Тесты последовательности и независимая сверка подтвердили сохранение критериев и явного решения перед шагом 8. Сохранение источника и чтение доказательств сверены с принятыми изменениями выше.
