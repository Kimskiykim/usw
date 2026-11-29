# Task 1.1: Передать буквальный ввод из инструкции Run

## Artifact model

- `v1`

## Result

Run передаёт один точный input после разделителя, даже когда строка выглядит как параметр.

## Scope

`skills/usw-run-flow/SKILL.md`, контракт шаблона в `tests/test_atomic_skill_contracts.py`, [дельта](../../specs/text-flow-execution/spec.md).

## Non-scope

Python parser, формат envelope, порядок выбора flow, изменения handoff и внешняя поставка.

## References

[Постановка](../../proposal.md), [дизайн](../../design.md), [исходный прогон](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-26/primary-instruction-audit-b036a59/controller-literal-resolver.json).

## Dependencies

Независимое G1. Старые затронутые вызовы возвращают Outcome/readback до отдельно разрешённой смены установки. После неё создаётся свежая независимая сессия. `skills/usw-run-flow/SKILL.md` также входит в F04, поэтому перед работой нужен подтверждённый текущий preimage и один владелец общей установки. Сборка F04 и любые её разрешения рассматриваются отдельно.

## Definition of done

1. Блок селекторов проверяет снятый флаг только среди управляющих аргументов. Показанный шаблон передаёт выделенный input одним буквальным аргументом после `--`. Origin указан до разделителя.
2. Обычный вход, `--experimental-structured` и `--origin=local` возвращаются дословно с заданным shared origin.
3. Независимый V2 фиксирует фактические argv и возвращённые identities с актуальной установкой и без необоснованного обращения к recovery.

## Verification

### V1

- `openspec validate document-literal-resolver-invocation --strict`.
- Добавить проверку порядка исполняемых элементов показанного шаблона. Она падает на существующей инструкции и проходит после правки.
- `python3 -B -m unittest discover -s tests -p test_atomic_skill_contracts.py -v`.
- `python3 -B -m unittest discover -s tests -p test_flow_orchestrator.py -k test_cli -v`. В отчёте подтвердить наличие положительных literal cases и отрицательных `test_cli_rejects_invalid_options_before_resolving_or_writing`, `test_cli_error_priority_and_empty_input` и `test_cli_rejects_repeated_or_conflicting_origins`.
- При отдельном адресном запуске уже установленного resolver записать его SHA, argv, exit и результат по показанной форме. Эта проверка относится к CLI. Фактическое следование новой инструкции покрывает V2.

### V2

После возврата старых вызовов и подтверждённой установки независимый получатель в свежей сессии сверяет SHA установленного SKILL.md и resolver. Выбирает лёгкую read-only задачу с общим flow и эффективным `handoff: false`. Фиксирует ожидаемые origin и identity до проверки. Штатный Run вызывается по обычному пользовательскому запросу без подсказки о внутреннем argv. Для обычного входа с пробелами, буквального `--experimental-structured` и буквального `--origin=local` получает актуальные argv, exit, stdout, origin, identity и точный input. В каждом полученном argv input должен быть одним аргументом после `--`. Прямой вызов loader фиксируется отдельно. Если требуемое наблюдение или установка недоступны, V2 остаётся открытым.

Development и Testing ведут собственное evidence на текущих contract revision и Source. При назначенном парсере перед передачей автор проверяет точные байты и ожидаемые IDs. Независимая приёмка и Delivery сохраняют отдельные квитанции. Поведенческий eval harness и внешние CLI/API inference или probes не входят в проверку по мандату пользователя. Обычная свежая сессия V2 остаётся обязательной.

## Contract revision

- `c2`

## Milestone log

| Attempt | Trigger | Contract | Source | Outcome | References |
| --- | --- | --- | --- | --- | --- |
| 1 | Завершение Development после V1 и независимого V2 | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | Development завершён; независимая приёмка и Delivery открыты | [Development evidence](development-evidence.md), [Testing evidence](testing-evidence.md) |
| 2 | Sync принятой дельты и повторные local checks на конечном Source | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | V1 Development подтверждён; актуальный V2 и полное завершение DoD открыты | [Development evidence](development-evidence.md), [предыдущее Testing evidence](testing-evidence.md) |
