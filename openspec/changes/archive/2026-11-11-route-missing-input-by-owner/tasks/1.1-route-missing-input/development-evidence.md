# Development evidence: 1.1-route-missing-input

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-i13-01 | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_package_layout.py -v` | OK, 33 tests | 2026-11-10T22:31:29Z |
| dev-i13-02 | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` | OK, 312 tests | 2026-11-10T22:31:29Z |
| dev-i13-03 | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | `openspec validate route-missing-input-by-owner --strict` | valid | 2026-11-10T22:31:29Z |
| dev-i13-04 | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | `git diff --check`; local LF, whitespace, links and v1 sections check | OK | 2026-11-10T22:31:29Z |
| dev-i13-05 | `i13-input-c1` | `usw-source-v1:58f223c9bf0a499f03e81a2688d0e33ec95421023ec93763a38011ac38034d01` | Статическое сопоставление recipe с тремя сценариями delta и Run:125–134 | Соответствует; model behavior не проверялось | 2026-11-10T22:31:29Z |

Raw outputs и canonical manifest: developer-local `.usw/state/i13-input-preflight/`.

## dev-i13-convergence

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-i13-convergence-v1 | `i13-input-c1` | `usw-source-v1:3a8783bc62627c9c2d121a9e7cfcd6b745141ae11b7adb9d9e0d0d0caedadfe2` | layout, общий suite, strict change validation, diff/LF/links, delta/main, статическая проверка recipe и contract prefix | 34 layout и 325 общий suite OK; change valid; diff/LF и 55 links OK, requirement block совпадает, stable prefix `aa241c3b3f3f832f397cd290492c6a2fa1daf1387fb491cac908545c461a485b`. Recipe и Run неизменны относительно исходного V1 scenario review; model behavior не проверялось. | 2026-11-10T22:36:41.156787+00:00 |

Фактические логи и manifest: `.usw/state/convergence-development/`. Независимая installed V2 и Delivery остаются отдельными.
