# Testing evidence: 1.1

Writer authority: Testing only.

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| literal-c2-af33-testing-native-v2 | `c2` | `usw-source-v1:0aa4d0448e3bb8ad9f4370bb3c79d5111e9728d80b61936c25bf9efb5d2c4db8` | `Read-only сверка трёх первичных native сессий и stdout с историческим native-input` | passed | none | 2026-11-29T22:49:24.417574+00:00 |

Поведенческий V2 по трём случаям пройден. Отправитель засвидетельствовал тексты назначений; сами сообщения в первичной истории зашифрованы и их содержание отдельно не расшифровывалось. Подробности и ограничения проверки, точные события и независимая сверка — в `.usw/state/native-v2/Outcome.md`, `thread-{1,2,3}.json` и `checks.json`. Прямые вызовы Development V1 отдельно. Это evidence роли, не формальный receipt и не отметка Development.

## Независимая сверка V2 на конечном Source

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| literal-c2-final-testing-native-v2 | `c2` | `usw-source-v1:c7b48f3143d6e8ecac08ab0170f822427d820ef524f4ddd35d63d4058e7a611e` | `Независимая сверка применимости трёх native сессий к конечному Source после sync спецификации` | passed | none | 2026-11-29T22:59:09.545365+00:00 |

Полный product manifest сверён побайтно с конечным manifest; единственное отличие от проверенного ранее Source — синхронизация основного текста спецификации. Стабильный контракт, SKILL и resolver не изменились, их установленные SHA повторно проверены. Прежние три native сессии не повторялись; их записи и границы атрибуции запросов сохранены в [исходном Outcome](/Users/leonidkim/Documents/projects/usw/.usw/state/controller/2026-11-30/run-testing/Outcome.md). Независимая сверка доступна в `.usw/state/final-testing/verification.json`; проверены также актуальные Development IDs и хеши записанных ими stdout/stderr. Это результат Testing в области V2, не отметка завершения Development и не приёмка Delivery.
