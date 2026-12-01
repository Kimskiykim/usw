# Development evidence

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-v1-layout | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | 2026-12-01T21:46:52.238210+00:00 |
| dev-v1-strict | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | 2026-12-01T21:46:52.513991+00:00 |
| dev-v1-diff | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `git diff --check` | passed | 2026-12-01T21:46:52.536348+00:00 |

Проверенный рецепт SHA-256 `53b87e45eb56104d794681dac1fdf371b53d9f2c4ff002ba8e1e2daf960f3ee6`. Все команды выполнены в `/private/tmp/usw-control-20261130-99uj0cq5/aud-f09-product`; точные argv, UTC начала и конца, exit и SHA-256 stdout/stderr: `.usw/state/aud-f09-development/checks.json`. Таблица 39 наблюдений по текущему тексту: `.usw/state/aud-f09-development/39-observations.json` (SHA-256 `c52b97d6ca82f7d9a51d4b99fbc850d4c6a51e2de2d1447edf47c10ded746d94`). Canonical manifest: `.usw/state/aud-f09-development/source.manifest`, 573 записи; от исходного отличаются только два разрешённых product paths.
| dev-r2-v1-layout | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | 2026-12-01T21:52:17.736662+00:00 |
| dev-r2-v1-strict | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | 2026-12-01T21:52:18.000780+00:00 |
| dev-r2-v1-diff | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `git diff --check` | passed | 2026-12-01T21:52:18.018297+00:00 |

Attempt 2: рецепт SHA-256 `bbf24db9a6a7bdffe51c77f4437000be9661f7d7483e493f07e6b30be5532cf1`. Точные argv, UTC, exit и SHA stdout/stderr: `.usw/state/aud-f09-development-repair/checks.json`; проверка подстановок в памяти: `mutation.json` (SHA-256 `d095cd272056e582a347a647eaddbde71f4ebebb78a2a3f9c5a399959b55f0ff`); 39 наблюдений: `39-observations.json` (SHA-256 `a6d152190aa33a1198a0beaf2aa5b679aeb2f4a951f578328cd22794de935917`). Все пути находятся в `.usw/state/aud-f09-development-repair/`. Manifest содержит 573 записи, изменены лишь два разрешённых product paths.
| dev-delivery-v1-layout | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | 2026-12-01T21:57:48.692346+00:00 |
| dev-delivery-v1-strict | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | 2026-12-01T21:57:48.964311+00:00 |
| dev-delivery-v1-diff | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `git diff --check` | passed | 2026-12-01T21:57:48.980229+00:00 |

Delivery Source: рецепт SHA-256 `bbf24db9a6a7bdffe51c77f4437000be9661f7d7483e493f07e6b30be5532cf1`, 573 записи manifest. Точные argv, UTC, exit и SHA stdout/stderr: `.usw/state/aud-f09-development-delivery/checks.json`. От принятого Testing Source изменены только карточка AUD-F09 и индекс backlog; рецепт и тест побайтно сохранены.
