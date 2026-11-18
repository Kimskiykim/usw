# Design

## Context

`tests/test_flow_scenarios.py:228–231` проверяет фразу «всех компонентов»
в gate-7.1/7.2. Сохранённая проверка в памяти показала: равнозначное «каждого
компонента» выключает оба phrase guard, сохраняя восемь stable anchors.
Это не модельный/runtime тест. Existing `intent-schema-extra-component`
(`flow.md:1`, `input.txt:1`) адресует только 7.1; missing-delta case также
не доказывает feasibility review. Полный opsx не исполнялся.

База/source и exact basis — как в `.usw/state/i17-two-plans-20261111T201957Z/basis.json`.
Нормы: `normative-text-structure:40–54`, `intent-to-spec-planning:58–71`;
они не меняются, поэтому `skip_specs: true`. Мотивация — proposal.

## Goals / Non-Goals

Снять зависимость guard от prose, сохраняя реальный охват обоих review.
Production FLOW, его gate, source-intent и human choices неизменны.

## Decisions

1. Сначала создать отдельный `intent-feasibility-extra-component` по образцу
   существующего case; не менять ожидания 7.1 так, будто он выполняет 7.2.
   Новый case использует полный контракт поддерживаемой схемы из реального
   CLI, включая все конкретные `existingOutputPaths` glob с минимум двумя
   файлами. Material feasibility finding находится только во втором файле.
   Старый snapshot CLI не выдаётся за проверку живого CLI.
2. До удаления phrase assertion независимый приёмщик должен получить реальное
   native-наблюдение 7.2 по этому case после root install и в свежих сессиях.
   Наличие fixture или отчёт автора сами по себе gate не закрывают.
3. После этого удалить только `assertIn("всех компонентов", review)`;
   сохранить восемь anchors, структурные проверки и существующий case 7.1.
   Не заменять фразу синонимом в assertion и не писать parser семантики flow.
4. Удаление guard меняет source: прежний native proof сохраняется исторически,
   а для конечного кандидата нужны текущие local checks и ограниченное native
   подтверждение обоих review. Это причина второго прогона, не перенос stale
   evidence по совпадению части bytes. Других повторов без причины нет.
5. При findings/rework или запросе принятия drift/oversized остановиться
   перед HUMAN choice. Fixture/модельный ответ не становится реальным human
   вердиктом; частичный review не выдаётся за завершение всего opsx.

## Risks / Trade-offs

- Снятие guard может оставить gap 7.2 → порядок native coverage gate обязателен.
- Более короткий тест не доказывает модельную дисциплину → trace конкретных
  прочитанных файлов, findings и границ, не только маркер ожидаемого ответа.
- Риск локальный: тест/fixture, без production-изменения; исполнитель и один
  независимый приёмщик достаточны, дополнительные роли лишь по конкретному риску.

## Migration Plan

Изменяется тест и scenario-data, не установленный пакет. Применение production
opsx разрешается только после отдельной root установки/fresh-session boundary.
Структурный пункт AUD-I17 остаётся открытым; bookkeeping не объявляет его закрытым.
