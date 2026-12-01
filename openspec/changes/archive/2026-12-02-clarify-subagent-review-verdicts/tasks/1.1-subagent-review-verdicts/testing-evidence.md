# Testing evidence

Writer authority: Testing only.

| Evidence ID | Contract revision | Source identity | Check | Result | Finding | Timestamp |
|---|---|---|---|---|---|---|
| test-v1-layout | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | none | 2026-12-01T21:49:42.332929+00:00 |
| test-v1-strict | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | none | 2026-12-01T21:49:42.455261+00:00 |
| test-v1-diff | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `git diff --check` | passed | none | 2026-12-01T21:49:42.470561+00:00 |
| test-v1-matrix | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `independent GATE review of all 39 ordered sets` | passed | 39 из 39 имеют ровно один исход; ограничения полномочий сохранены | 2026-12-01T21:50:26.515939+00:00 |
| test-v1-tokens | `c1` | `usw-source-v1:c9144e2746b7567e9f265e04d9ab4f7b330e3547ff9d5cc0de883be2d21642d9` | `literal tokens and ordinary prose contract review` | failed | F09-T1: approve и reject в GATE без обратных кавычек; assertIn допускает approved и rejected; перенос в прозу не защищён | 2026-12-01T21:50:26.515939+00:00 |
| test-r2-v1-layout | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | none | 2026-12-01T21:54:24.892720+00:00 |
| test-r2-v1-strict | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | none | 2026-12-01T21:54:25.176600+00:00 |
| test-r2-v1-diff | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `git diff --check` | passed | none | 2026-12-01T21:54:25.196375+00:00 |
| test-r2-v1-matrix | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `independent GATE review of all 39 ordered sets` | passed | 39 из 39 имеют ровно один исход и прежние значения; полномочия сохранены | 2026-12-01T21:55:16.205869+00:00 |
| test-r2-v1-tokens | `c1` | `usw-source-v1:8e194cda373b31f443db4ef9ac3e38c7f0190b488da986acd20fa970fad8b3f2` | `literal tokens and in-memory mutation review` | passed | F09-T1 устранён; точные токены обозначены; пять отрицательных вариантов отклонены | 2026-12-01T21:55:16.205869+00:00 |
| test-delivery-v1-layout | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p test_package_layout.py -v` | passed | none | 2026-12-01T22:00:19.207079+00:00 |
| test-delivery-v1-strict | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `openspec validate clarify-subagent-review-verdicts --strict` | passed | none | 2026-12-01T22:00:19.380873+00:00 |
| test-delivery-v1-diff | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `git diff --check` | passed | none | 2026-12-01T22:00:19.397255+00:00 |
| test-delivery-v1-proof | `c1` | `usw-source-v1:f9c661c057d4667f11cb0a9a97a372021332b4585c64252b8e4491b5f1d9860c` | `current source proof binding and card index review` | passed | 39 исходов и F09-T1 proof действуют по идентичным байтам; delta только card и index | 2026-12-01T22:00:19.397801+00:00 |
