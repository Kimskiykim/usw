# Task 1.1 — Однозначное сведение вердиктов

## Artifact model

- `v1`

## Result

В примере `subagent-review.md` для каждого объявленного набора независимых проверяющих срабатывает ровно одна из четырёх веток сведения.

## Scope

Один блок `GATE` и минимальное пояснение комплектности в `skills/usw-create-flow/references/recipes/subagent-review.md`. Адресное дополнение существующего `tests/test_package_layout.py` защищает только стабильные токены примера.

## Non-scope

Другие рецепты и карточки, `SKILL.md`, `chat-review`, runtime, выбор числа проверяющих, политика их технической недоступности, каталог 3.2, AUD-F09, внешние действия и установка.

## References

[Постановка](../../proposal.md), [конечная таблица](../../design.md), [delta guided-flow-authoring](../../specs/guided-flow-authoring/spec.md), [AUD-F09](../../../../../../usw/backlog/AUD-F09.md).

## Dependencies

Независимый G1 по точной редакции c1 и отдельное разрешение на apply. После apply Development и независимый Testing проверяют один и тот же актуальный Source. Объём укладывается в один малый PR.

## Definition of done

1. Один reviewer по умолчанию и допустимые два или три сохранены. Состав известен до сведения. Полный `approve` или `reject` опирается на ответ с обоснованием.
2. Сверены все 39 упорядоченных наборов с одним, двумя и тремя ожидаемыми ответами. Для каждого сохранены набор, ровно одна ветка и наблюдаемый исход. Включены `AR`/`RA`, обе семьи смешанных троек, неполнота с `reject`, неполнота со смешением.
3. Полное одобрение даёт продолжение. Полное отклонение даёт сводный отрицательный результат и `decision_required`. Расхождение даёт один `decision_required` с обеими позициями. Неполнота сообщает недостающее и сохраняет полученные замечания без фиктивного решения или автоповтора.
4. Доработка следует только уже согласованной ветке конкретного flow. Пример не назначает замену, восстановление или иной способ обработки технической недоступности. Стабильные токены остаются дословными при переносе примера в прозу.
5. Адресный тест защищает `GATE`, `approve`, `reject` и `decision_required` в блоке. Формулировки произвольной прозы и отдельные маркеры ради теста не фиксируются. Смысл и эксклюзивность условий подтверждает таблица из пункта 2.

## Verification

### V1 — Development

- Run: `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v`
- Run: `openspec validate clarify-subagent-review-verdicts --strict`
- Run: `git diff --check`

Сохранить Source, точные UTC, argv и exit, контрольную сумму проверенного рецепта и таблицу 39 наблюдений. В Development evidence для каждой обязательной команды сохранить уникальный ID и буквальный `Check`, соответствующий `Run`. Подтвердить ожидаемый scope diff.

### Независимый Testing

По точным байтам кандидата самостоятельно сверить исчерпываемость таблицы, единственность ветки и сохраняемые границы полномочий. Предел G1 на этапе плана — четыре класса, исходы текущего контракта, отсутствие новой политики/эффекта и пригодность этого Proof. После реализации Testing привязывает вывод к текущему Source. Наблюдения относятся к тексту и детерминированным проверкам. Отдельных модельных прогонов нет.

## Contract revision

- `c1`

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
| --- | --- | --- | --- | --- | --- |
| 1 | scoped apply и V1 | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | Development passed; ожидает независимый Testing | dev-v1-layout, dev-v1-strict, dev-v1-diff |
| 2 | blocking finding | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | reopened | usw/reviews/task/clarify-subagent-review-verdicts/1.1/g4-aud-f09-c1-c9144-20261202.md |
| 2 | repair F09-T1 и V1 | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | Development passed; ожидает независимый Testing | dev-r2-v1-layout, dev-r2-v1-strict, dev-r2-v1-diff |
| 3 | delivery Source reconciliation | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | Development passed; ожидает независимый Testing | dev-delivery-v1-layout, dev-delivery-v1-strict, dev-delivery-v1-diff |
