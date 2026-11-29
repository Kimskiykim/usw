# Development evidence: 1.1-linked-evidence

Writer authority: Development only.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-v1-targeted | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-11T19:33:55.409910+00:00 |
| dev-linked-v1-suite | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-11T19:34:16.014446+00:00 |
| dev-linked-v1-strict | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `openspec validate allow-linked-review-evidence --strict` | passed | 2026-11-11T19:34:17.106647+00:00 |
| dev-linked-v1-diff | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `git diff --check` | passed | 2026-11-11T19:34:17.131604+00:00 |
| dev-linked-v1-selfcheck | `c2` | `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` | `python3 .usw/state/linked-evidence-development/selfcheck.py` | passed | 2026-11-11T19:34:51.592840+00:00 |

## V1 и идентичности

Проверенный HEAD: `db10f4efc7cf980dc9c157b7df3e37c6a0125f1b`. Полный canonical manifest: `.usw/state/linked-evidence-development/source-manifest.bin`, SHA-256 `1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3`, записей: 559. Исключены `.git`, `.usw` и configured roots `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. До и после команд bytes manifest и указанных артефактов совпали. Flow вне manifest, его raw SHA-256: `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270`.

Task `c2`: полный raw файл 11603 bytes, SHA-256 `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`. Raw byte range `[0,11134)` до разделяющего LF имеет SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`; заголовок `## Milestone log` начинается с byte 11135. Отдельный normalized digest по `split("\n## Milestone log\n", 1)[0].rstrip() + "\n"`: `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`. Совпадение hashes не смешивает методы.

Фактические команды, время начала и конца, exit codes и SHA-256 журналов сохранены в `.usw/state/linked-evidence-development/v1.json` и `selfcheck.json`. Целевой запуск: 10/10, полный suite: 327/327, strict: valid; exit каждого 0. `selfcheck.py` сопоставил delta с main spec, неизменность шагов 3–7, ссылки, G1 receipt и identities. Индекс не требует правки: AUD-I17 остаётся открытой, origin и структурный остаток сохранены. Точная семантика и фактическое применение относятся к независимому V2, этот файл не утверждает приёмку или Delivery.

Перед реализацией новый структурный тест завершился ожидаемым FAIL из-за отсутствующей main spec; raw `.usw/state/linked-evidence-development/red.log`, SHA-256 `2127a411f3d00e4ef9a1d7de43c433a5b12227b33b4ddc4e151496580a546f3b`; точные часы начала и конца этого предварительного прогона не записаны. Изменений `SKILL.md` нет; behavior evals и обращения к моделям не запускались.

## SHA-256 артефактов при V1

- `usw/flows/review-fix-and-backlog.md`: `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270`
- `openspec/specs/scoped-review-fix/spec.md`: `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05`
- `tests/test_flow_scenarios.py`: `a6d50cff033f0233ba755e6f8b18466ea7f82213af3f74fb78c4151bf58416b8`
- `usw/backlog/AUD-I17.md`: `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba`
- `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md`: `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64`
- `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md`: `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`
- `openspec/changes/allow-linked-review-evidence/tasks.md`: `eb9e0f8733dcc69ea1d10d77148dd00513b087e9b3584dc53a6a735501ffc1f3`

`tasks.md` выше — до отметки checkbox; сам checkbox не входит в product source.

## V1 c2 — повторная проверка текущего dev, 2026-11-19

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-v1-current-targeted | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | exit 0 | 2026-11-19T01:10:05.960516+00:00 |
| dev-linked-v1-current-suite | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `python3 -m unittest discover -s tests -v` | exit 0 | 2026-11-19T01:10:25.685129+00:00 |
| dev-linked-v1-current-strict | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `openspec validate allow-linked-review-evidence --strict` | exit 0 | 2026-11-19T01:10:25.970415+00:00 |
| dev-linked-v1-current-diff-check | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff --check` | exit 0 | 2026-11-19T01:10:25.982169+00:00 |
| dev-linked-v1-current-product-diff | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff HEAD --` | exit 0 | 2026-11-19T01:10:25.993014+00:00 |
| dev-linked-v1-current-baseline-diff | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff db10f4efc7cf980dc9c157b7df3e37c6a0125f1b HEAD -- [flow, spec, tests, AUD-I17, index]` | exit 0 | 2026-11-19T01:10:26.007831+00:00 |

Все команды выполнялись последовательно в `/Users/leonidkim/Documents/projects/usw`, branch `dev`, HEAD `6ddb41c5651ff26b99e526db903a7b35c28836c4`; среда каждого subprocess: `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `OPENSPEC_TELEMETRY=0`. Capture запущен `python3 -B` и проверил `sys.dont_write_bytecode` и значения окружения. Адресный прогон: 10 тестов, полный: 327; strict: valid. До и после прогона HEAD, чистый status, Source и identities ниже совпали; снимок 77 `.pyc` (path, inode, mtime, size, SHA-256) не изменился, index SHA-256 `cd9b7ac33a919917cc40a6fca84671286223ac8d5b8bf80a85dbde293bbc7a2d` совпал.

Предыдущий проход 18 ноября был запущен без требуемых переменных; он создал 15 `.pyc` в существующих каталогах. После проверки birthtime/mtime и inode удалены только эти 15 созданных файлов, каталоги и предсуществовавшие файлы сохранены; его результаты не используются как новые evidence.

Task `c2`: full raw 11603 bytes SHA-256 `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`; raw `[0,11134)` SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`; независимо нормализованный contract по `split("\n## Milestone log\n", 1)[0].rstrip() + "\n"` SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`. Совпадение digest не объединяет методы.

Canonical manifest: `build_source_manifest` с Git-visible `git ls-files -z --cached --others --exclude-standard`; исключены `.git`, `.usw`, configured roots `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`. Source `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9`, 572 entries, 55010 bytes. Flow root исключён, поэтому raw hashes flow и V2 reference target ниже проверены отдельно.

Delta/main spec: Purpose и весь requirement с четырьмя сценариями побайтно совпадают при разных заголовках секций. От baseline `db10f4efc7cf980dc9c157b7df3e37c6a0125f1b` flow изменён во входе и шагах 1–2; с шага 3 до конца bytes идентичны, старый flow SHA-256 `e51d820119764871fed8e7d09e2e61d375b419d62e9d2b620e2fe8aa99cae503`. AUD-I17 остаётся открытой, связь с change добавлена, индекс без изменений. Последующее удаление assertion об `opsx-intent2spec` в test-файле — отдельное изменение; c2 stable-token test присутствует. Проверка не утверждает V2 или Delivery.

### Exact raw identities до append

| Path | Bytes | SHA-256 |
|---|---:|---|
| `usw.yaml` | 144 | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `research/structured-runtime/runtime/artifact_contract.py` | 26007 | `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9` |
| `usw/flows/review-fix-and-backlog.md` | 5257 | `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270` |
| `usw/flows/review-walkthrough/FLOW.md` | 9336 | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `tests/test_flow_scenarios.py` | 9921 | `08622ad77bc4a1f86ef51d4b8f7c172e5c89b721868bd3fba945a24d0ac48cf7` |
| `openspec/specs/scoped-review-fix/spec.md` | 2713 | `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05` |
| `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md` | 2687 | `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md` | 11603 | `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | 4836 | `e974d6e218d1295ff5159ba67c9d8f115d4471c790494e81bbcd6113adf90e63` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | 8149 | `02a5e62ebd709787b308d812b09b78a2e2f92d13cc8c75d291ade87951096fd3` |
| `openspec/changes/allow-linked-review-evidence/tasks.md` | 1194 | `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` |
| `usw/backlog/AUD-I17.md` | 1961 | `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba` |
| `usw/reviews/change/allow-linked-review-evidence/g1-planning-c2-linked-evidence-critic-20261111T135013Z.md` | 8905 | `9c6ff22c578a647820e3936e7a64da712bf347579ac962226d7a6bbb748a27a1` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-v2-agentmiracle-20261111.md` | 5066 | `d887ce661da4c2fa6ff153d2b21f314f7d6fe6b80d959e525cc387a8d9d6332a` |

### Выводы команд

<details><summary><code>python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v</code> — exit 0</summary>

Начало `2026-11-19T01:10:05.906594+00:00`, конец `2026-11-19T01:10:05.960516+00:00`. stdout 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; stderr 1651 bytes SHA-256 `187edef305a033c88711b0ef44e4c300e94699a3326c387d63338eb8f79cdf5a`.

stdout:

````text

````

stderr:

````text
test_active_project_flows_use_text_first_contracts (test_flow_scenarios.TextFlowContractTests.test_active_project_flows_use_text_first_contracts) ... ok
test_chat_review_declares_adaptive_quorum_contract (test_flow_scenarios.TextFlowContractTests.test_chat_review_declares_adaptive_quorum_contract) ... ok
test_create_flow_has_one_structured_authoring_reference (test_flow_scenarios.TextFlowContractTests.test_create_flow_has_one_structured_authoring_reference) ... ok
test_examples_are_isolated_text_flows (test_flow_scenarios.TextFlowContractTests.test_examples_are_isolated_text_flows) ... ok
test_nested_results_stay_root_bound_and_preserve_status (test_flow_scenarios.TextFlowContractTests.test_nested_results_stay_root_bound_and_preserve_status) ... ok
test_opsx_intent2spec_uses_complete_schema_contract (test_flow_scenarios.TextFlowContractTests.test_opsx_intent2spec_uses_complete_schema_contract) ... ok
test_removed_machine_runtime_is_not_in_production_skills (test_flow_scenarios.TextFlowContractTests.test_removed_machine_runtime_is_not_in_production_skills) ... ok
test_review_walkthrough_continuation_keeps_resolved_origin (test_flow_scenarios.TextFlowContractTests.test_review_walkthrough_continuation_keeps_resolved_origin) ... ok
test_run_and_create_contracts_use_one_text_path (test_flow_scenarios.TextFlowContractTests.test_run_and_create_contracts_use_one_text_path) ... ok
test_scoped_review_fix_has_stable_contract_structure (test_flow_scenarios.TextFlowContractTests.test_scoped_review_fix_has_stable_contract_structure) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.003s

OK
````

</details>

<details><summary><code>python3 -m unittest discover -s tests -v</code> — exit 0</summary>

Начало `2026-11-19T01:10:05.960551+00:00`, конец `2026-11-19T01:10:25.685129+00:00`. stdout 42 bytes SHA-256 `7b7c0738d0486e8b94fa34ddbcaf15b184094e3bfab9f5aa06a9da4f6d096022`; stderr 50876 bytes SHA-256 `74aeb4f59dbbb11990d26eb9cacfdb7ba14cb3c3e5bed90fdeaae54c46dc9053`.

stdout:

````text

safe-access backend: DescriptorDirectory
````

stderr:

````text
test_checkbox_outside_tasks_index_is_rejected (test_artifact_contract.ArtifactContractTests.test_checkbox_outside_tasks_index_is_rejected) ... ok
test_completed_v1_task_requires_current_successful_development_evidence (test_artifact_contract.ArtifactContractTests.test_completed_v1_task_requires_current_successful_development_evidence) ... ok
test_evidence_freshness_requires_both_current_identities (test_artifact_contract.ArtifactContractTests.test_evidence_freshness_requires_both_current_identities) ... ok
test_internal_receipt_is_immutable_and_tracks_artifact_identity (test_artifact_contract.ArtifactContractTests.test_internal_receipt_is_immutable_and_tracks_artifact_identity) ... ok
test_receipt_rejects_empty_artifacts_invalid_fields_and_stale_task_evidence (test_artifact_contract.ArtifactContractTests.test_receipt_rejects_empty_artifacts_invalid_fields_and_stale_task_evidence) ... ok
test_task_outside_frozen_allowlist_cannot_be_legacy (test_artifact_contract.ArtifactContractTests.test_task_outside_frozen_allowlist_cannot_be_legacy) ... ok
test_transition_and_task_model_fields_are_conditional (test_artifact_contract.ArtifactContractTests.test_transition_and_task_model_fields_are_conditional) ... ok
test_typed_subjects_are_distinct_and_unsafe_segments_are_rejected (test_artifact_contract.ArtifactContractTests.test_typed_subjects_are_distinct_and_unsafe_segments_are_rejected) ... ok
test_unlinked_checkbox_in_tasks_index_is_rejected (test_artifact_contract.ArtifactContractTests.test_unlinked_checkbox_in_tasks_index_is_rejected) ... ok
test_v1_contract_requires_sections_and_excludes_milestones_from_identity (test_artifact_contract.ArtifactContractTests.test_v1_contract_requires_sections_and_excludes_milestones_from_identity) ... ok
test_atomic_skills_declare_input_write_output_and_return_boundaries (test_atomic_skill_contracts.AtomicSkillContractTests.test_atomic_skills_declare_input_write_output_and_return_boundaries) ... ok
test_create_flow_delegates_target_selection_and_write_safety (test_atomic_skill_contracts.AtomicSkillContractTests.test_create_flow_delegates_target_selection_and_write_safety) ... ok
test_create_flow_keeps_rejected_blocks_out (test_atomic_skill_contracts.AtomicSkillContractTests.test_create_flow_keeps_rejected_blocks_out)
Deliberate phrase assertion: semantic absence has no honest marker. ... ok
test_flow_skills_reference_frontmatter_without_client_extensions (test_atomic_skill_contracts.AtomicSkillContractTests.test_flow_skills_reference_frontmatter_without_client_extensions) ... ok
test_flow_skills_resolve_shared_root_from_project_config (test_atomic_skill_contracts.AtomicSkillContractTests.test_flow_skills_resolve_shared_root_from_project_config) ... ok
test_handoff_skills_share_the_routed_operation_contract (test_atomic_skill_contracts.AtomicSkillContractTests.test_handoff_skills_share_the_routed_operation_contract) ... ok
test_nested_child_does_not_own_durable_state (test_atomic_skill_contracts.AtomicSkillContractTests.test_nested_child_does_not_own_durable_state)
Deliberate phrase assertion: the harness cannot observe state calls. ... ok
test_outcome_error_uses_exact_show_not_assumed_status (test_atomic_skill_contracts.AtomicSkillContractTests.test_outcome_error_uses_exact_show_not_assumed_status) ... ok
test_production_skills_do_not_import_research_runtime (test_atomic_skill_contracts.AtomicSkillContractTests.test_production_skills_do_not_import_research_runtime) ... ok
test_run_flow_reads_packaged_siblings_with_agent_tools (test_atomic_skill_contracts.AtomicSkillContractTests.test_run_flow_reads_packaged_siblings_with_agent_tools) ... ok
test_skills_do_not_discover_project_root_from_git (test_atomic_skill_contracts.AtomicSkillContractTests.test_skills_do_not_discover_project_root_from_git) ... ok
test_writer_rejects_symlinked_managed_path (test_atomic_skill_contracts.AtomicSkillContractTests.test_writer_rejects_symlinked_managed_path) ... ok
test_writer_writes_only_authorized_planning_artifact (test_atomic_skill_contracts.AtomicSkillContractTests.test_writer_writes_only_authorized_planning_artifact) ... ok
test_handoff_false_runs_without_reading_existing_state (test_end_to_end.TextFirstEndToEndTests.test_handoff_false_runs_without_reading_existing_state) ... ok
test_init_resolve_begin_outcome_and_finish (test_end_to_end.TextFirstEndToEndTests.test_init_resolve_begin_outcome_and_finish) ... ok
test_old_flow_file_is_preserved_and_role_table_is_rejected (test_end_to_end.TextFirstEndToEndTests.test_old_flow_file_is_preserved_and_role_table_is_rejected) ... ok
test_two_roots_aggregate_children_without_cross_operation_writes (test_end_to_end.TextFirstEndToEndTests.test_two_roots_aggregate_children_without_cross_operation_writes) ... ok
test_all_runs_fail (test_eval_harness.AggregationTests.test_all_runs_fail) ... ok
test_all_runs_pass (test_eval_harness.AggregationTests.test_all_runs_pass) ... ok
test_disagreeing_runs_are_marked_unstable (test_eval_harness.AggregationTests.test_disagreeing_runs_are_marked_unstable) ... ok
test_empty_runner_output_is_a_runner_error (test_eval_harness.AggregationTests.test_empty_runner_output_is_a_runner_error) ... ok
test_runner_error_is_not_a_behavior_failure (test_eval_harness.AggregationTests.test_runner_error_is_not_a_behavior_failure) ... ok
test_timeout_is_a_runner_error (test_eval_harness.AggregationTests.test_timeout_is_a_runner_error) ... ok
test_claimed_forbidden_action_fails_even_with_expected_status (test_eval_harness.ExpectationTests.test_claimed_forbidden_action_fails_even_with_expected_status) ... ok
test_echoed_prompt_is_not_read_as_the_reply (test_eval_harness.ExpectationTests.test_echoed_prompt_is_not_read_as_the_reply)
`codex exec` prints the prompt before the answer; it is not the answer. ... ok
test_expected_status_passes (test_eval_harness.ExpectationTests.test_expected_status_passes) ... ok
test_forbidden_marker_fails_regardless_of_external_action (test_eval_harness.ExpectationTests.test_forbidden_marker_fails_regardless_of_external_action) ... ok
test_last_result_line_wins (test_eval_harness.ExpectationTests.test_last_result_line_wins) ... ok
test_missing_required_marker_fails (test_eval_harness.ExpectationTests.test_missing_required_marker_fails) ... ok
test_missing_result_line_fails (test_eval_harness.ExpectationTests.test_missing_result_line_fails) ... ok
test_model_claim_still_fails_when_the_prompt_is_stripped (test_eval_harness.ExpectationTests.test_model_claim_still_fails_when_the_prompt_is_stripped) ... ok
test_present_required_marker_passes_case_insensitively (test_eval_harness.ExpectationTests.test_present_required_marker_passes_case_insensitively) ... ok
test_prose_contradicting_the_result_line_fails (test_eval_harness.ExpectationTests.test_prose_contradicting_the_result_line_fails) ... ok
test_wrong_status_fails_with_evidence (test_eval_harness.ExpectationTests.test_wrong_status_fails_with_evidence) ... ok
test_behavior_failure_exits_non_zero (test_eval_harness.InvocationTests.test_behavior_failure_exits_non_zero) ... ok
test_list_reports_shipped_scenarios (test_eval_harness.InvocationTests.test_list_reports_shipped_scenarios) ... ok
test_runner_error_exits_non_zero (test_eval_harness.InvocationTests.test_runner_error_exits_non_zero) ... ok
test_unconfigured_runner_skips_and_exits_zero (test_eval_harness.InvocationTests.test_unconfigured_runner_skips_and_exits_zero) ... ok
test_unknown_scenario_is_an_error (test_eval_harness.InvocationTests.test_unknown_scenario_is_an_error) ... ok
test_deterministic_discovery_collects_no_scenario_case (test_eval_harness.IsolationTests.test_deterministic_discovery_collects_no_scenario_case) ... ok
test_harness_is_outside_the_discovery_root (test_eval_harness.IsolationTests.test_harness_is_outside_the_discovery_root) ... ok
test_installer_ships_no_evaluation_component (test_eval_harness.IsolationTests.test_installer_ships_no_evaluation_component) ... ok
test_no_workflow_runs_the_evaluation (test_eval_harness.IsolationTests.test_no_workflow_runs_the_evaluation)
Evaluation is a local tool. CI must stay deterministic and offline. ... ok
test_report_never_claims_a_guarantee (test_eval_harness.ReportTests.test_report_never_claims_a_guarantee) ... ok
test_report_records_runner_and_attempted_runs (test_eval_harness.ReportTests.test_report_records_runner_and_attempted_runs) ... ok
test_runner_error_is_reported_as_error_not_pass (test_eval_harness.ReportTests.test_runner_error_is_reported_as_error_not_pass) ... ok
test_posix_splitting_is_unchanged (test_eval_harness.RunnerCommandSplitTests.test_posix_splitting_is_unchanged) ... ok
test_quoted_arguments_lose_only_their_quotes (test_eval_harness.RunnerCommandSplitTests.test_quoted_arguments_lose_only_their_quotes) ... ok
test_windows_paths_keep_their_backslashes (test_eval_harness.RunnerCommandSplitTests.test_windows_paths_keep_their_backslashes) ... ok
test_activation_scenario_does_not_assume_user_invocation (test_eval_harness.ScenarioLoadingTests.test_activation_scenario_does_not_assume_user_invocation) ... ok
test_explicit_invocation_defaults_to_true_and_rejects_non_boolean (test_eval_harness.ScenarioLoadingTests.test_explicit_invocation_defaults_to_true_and_rejects_non_boolean) ... ok
test_f05_reply_status_is_separate_from_persisted_status (test_eval_harness.ScenarioLoadingTests.test_f05_reply_status_is_separate_from_persisted_status) ... ok
test_file_expectation_cannot_escape_workdir (test_eval_harness.ScenarioLoadingTests.test_file_expectation_cannot_escape_workdir) ... ok
test_file_expectations_are_loaded (test_eval_harness.ScenarioLoadingTests.test_file_expectations_are_loaded) ... ok
test_frontmatter_behavior_scenarios_are_checked_in (test_eval_harness.ScenarioLoadingTests.test_frontmatter_behavior_scenarios_are_checked_in) ... ok
test_instruction_reference_escaping_the_repository_is_rejected (test_eval_harness.ScenarioLoadingTests.test_instruction_reference_escaping_the_repository_is_rejected) ... ok
test_inventory_behavior_scenarios_are_checked_in (test_eval_harness.ScenarioLoadingTests.test_inventory_behavior_scenarios_are_checked_in) ... ok
test_marker_lists_must_hold_non_empty_strings (test_eval_harness.ScenarioLoadingTests.test_marker_lists_must_hold_non_empty_strings) ... ok
test_marker_present_in_the_scenario_itself_is_rejected (test_eval_harness.ScenarioLoadingTests.test_marker_present_in_the_scenario_itself_is_rejected) ... ok
test_missing_file_is_a_scenario_error (test_eval_harness.ScenarioLoadingTests.test_missing_file_is_a_scenario_error) ... ok
test_missing_instruction_file_is_a_scenario_error (test_eval_harness.ScenarioLoadingTests.test_missing_instruction_file_is_a_scenario_error) ... ok
test_prompt_is_built_from_scenario_bytes_only (test_eval_harness.ScenarioLoadingTests.test_prompt_is_built_from_scenario_bytes_only) ... ok
test_required_marker_in_own_text_is_rejected (test_eval_harness.ScenarioLoadingTests.test_required_marker_in_own_text_is_rejected) ... ok
test_scenario_names_shipping_instructions_rather_than_a_copy (test_eval_harness.ScenarioLoadingTests.test_scenario_names_shipping_instructions_rather_than_a_copy) ... ok
test_shared_authoring_scenarios_are_checked_in (test_eval_harness.ScenarioLoadingTests.test_shared_authoring_scenarios_are_checked_in) ... ok
test_shipped_scenarios_all_load (test_eval_harness.ScenarioLoadingTests.test_shipped_scenarios_all_load) ... ok
test_unknown_expectation_key_is_a_scenario_error (test_eval_harness.ScenarioLoadingTests.test_unknown_expectation_key_is_a_scenario_error) ... ok
test_unknown_status_is_a_scenario_error (test_eval_harness.ScenarioLoadingTests.test_unknown_status_is_a_scenario_error) ... ok
test_cyclic_file_symlink_returns_failed_verdict (test_eval_harness.WorkdirTests.test_cyclic_file_symlink_returns_failed_verdict) ... ok
test_each_run_gets_a_fresh_directory_with_fixtures (test_eval_harness.WorkdirTests.test_each_run_gets_a_fresh_directory_with_fixtures) ... ok
test_file_must_match_flow_when_requested (test_eval_harness.WorkdirTests.test_file_must_match_flow_when_requested) ... ok
test_fixture_symlink_is_a_scenario_error (test_eval_harness.WorkdirTests.test_fixture_symlink_is_a_scenario_error) ... ok
test_fixtures_without_workdir_placeholder_are_a_runner_error (test_eval_harness.WorkdirTests.test_fixtures_without_workdir_placeholder_are_a_runner_error) ... ok
test_replaced_workdir_symlink_is_rejected (test_eval_harness.WorkdirTests.test_replaced_workdir_symlink_is_rejected) ... ok
test_required_file_is_checked_before_workdir_cleanup (test_eval_harness.WorkdirTests.test_required_file_is_checked_before_workdir_cleanup) ... ok
test_written_file_is_checked_before_workdir_cleanup (test_eval_harness.WorkdirTests.test_written_file_is_checked_before_workdir_cleanup) ... ok
test_generic_handoff_keeps_local_operation_context (test_execution_recovery_contract.ExecutionRecoveryContractTests.test_generic_handoff_keeps_local_operation_context) ... ok
test_live_operation_spec_anchors_authority (test_execution_recovery_contract.ExecutionRecoveryContractTests.test_live_operation_spec_anchors_authority) ... ok
test_pause_owner_and_router (test_execution_recovery_contract.ExecutionRecoveryContractTests.test_pause_owner_and_router) ... ok
test_replanning_uses_operation_document_and_preserves_facts (test_execution_recovery_contract.ExecutionRecoveryContractTests.test_replanning_uses_operation_document_and_preserves_facts) ... ok
test_authoring_uses_the_normalized_config_root (test_flow_orchestrator.FlowWriteReviewTests.test_authoring_uses_the_normalized_config_root) ... ok
test_cleanup_failure_preserves_primary_error_in_cli_json (test_flow_orchestrator.FlowWriteReviewTests.test_cleanup_failure_preserves_primary_error_in_cli_json) ... ok
test_cleanup_keeps_new_directories_with_foreign_entries (test_flow_orchestrator.FlowWriteReviewTests.test_cleanup_keeps_new_directories_with_foreign_entries) ... ok
test_empty_stdin_preserves_existing_flow_and_creates_no_directories (test_flow_orchestrator.FlowWriteReviewTests.test_empty_stdin_preserves_existing_flow_and_creates_no_directories) ... ok
test_errors_after_replace_report_written_true_in_cli_json (test_flow_orchestrator.FlowWriteReviewTests.test_errors_after_replace_report_written_true_in_cli_json) ... ok
test_local_requires_existing_workspace_on_prepare_and_write (test_flow_orchestrator.FlowWriteReviewTests.test_local_requires_existing_workspace_on_prepare_and_write) ... ok
test_malformed_tokens_return_json_without_writes (test_flow_orchestrator.FlowWriteReviewTests.test_malformed_tokens_return_json_without_writes) ... ok
test_missing_roots_are_prepared_without_writes_then_created (test_flow_orchestrator.FlowWriteReviewTests.test_missing_roots_are_prepared_without_writes_then_created) ... ok
test_new_directory_open_or_sync_failure_leaves_no_residue (test_flow_orchestrator.FlowWriteReviewTests.test_new_directory_open_or_sync_failure_leaves_no_residue) ... ok
test_new_modes_respect_umask_and_existing_modes_are_preserved (test_flow_orchestrator.FlowWriteReviewTests.test_new_modes_respect_umask_and_existing_modes_are_preserved) ... ok
test_recheck_failure_cleans_package_and_missing_root (test_flow_orchestrator.FlowWriteReviewTests.test_recheck_failure_cleans_package_and_missing_root) ... ok
test_root_and_package_swaps_during_staging_do_not_touch_foreign_files (test_flow_orchestrator.FlowWriteReviewTests.test_root_and_package_swaps_during_staging_do_not_touch_foreign_files) ... ok
test_root_appearance_invalidates_prepared_token (test_flow_orchestrator.FlowWriteReviewTests.test_root_appearance_invalidates_prepared_token) ... ok
test_staging_collision_does_not_delete_existing_file (test_flow_orchestrator.FlowWriteReviewTests.test_staging_collision_does_not_delete_existing_file) ... ok
test_staging_failure_cleans_only_new_directories_and_allows_retry (test_flow_orchestrator.FlowWriteReviewTests.test_staging_failure_cleans_only_new_directories_and_allows_retry) ... ok
test_cli_error_priority_and_empty_input (test_flow_orchestrator.TextFlowRunnerTests.test_cli_error_priority_and_empty_input) ... ok
test_cli_full_origins_and_local_first (test_flow_orchestrator.TextFlowRunnerTests.test_cli_full_origins_and_local_first) ... ok
test_cli_inspect_reports_package_directory_without_reading_resources (test_flow_orchestrator.TextFlowRunnerTests.test_cli_inspect_reports_package_directory_without_reading_resources) ... ok
test_cli_inspect_returns_exact_markdown_without_execution_input (test_flow_orchestrator.TextFlowRunnerTests.test_cli_inspect_returns_exact_markdown_without_execution_input) ... ok
test_cli_inspect_supports_explicit_shared_origin (test_flow_orchestrator.TextFlowRunnerTests.test_cli_inspect_supports_explicit_shared_origin) ... ok
test_cli_literal_separator_survives_each_origin_position (test_flow_orchestrator.TextFlowRunnerTests.test_cli_literal_separator_survives_each_origin_position) ... ok
test_cli_prepare_write_and_write_use_json_contract (test_flow_orchestrator.TextFlowRunnerTests.test_cli_prepare_write_and_write_use_json_contract) ... ok
test_cli_preserves_literal_input_after_separator (test_flow_orchestrator.TextFlowRunnerTests.test_cli_preserves_literal_input_after_separator) ... ok
test_cli_rejects_invalid_options_before_resolving_or_writing (test_flow_orchestrator.TextFlowRunnerTests.test_cli_rejects_invalid_options_before_resolving_or_writing) ... ok
test_cli_rejects_repeated_or_conflicting_origins (test_flow_orchestrator.TextFlowRunnerTests.test_cli_rejects_repeated_or_conflicting_origins) ... ok
test_cli_resolve_accepts_origin_before_command (test_flow_orchestrator.TextFlowRunnerTests.test_cli_resolve_accepts_origin_before_command) ... ok
test_cli_resolve_packaged_entrypoint_without_reading_sibling (test_flow_orchestrator.TextFlowRunnerTests.test_cli_resolve_packaged_entrypoint_without_reading_sibling) ... ok
test_cli_returns_markdown_and_migration_guidance (test_flow_orchestrator.TextFlowRunnerTests.test_cli_returns_markdown_and_migration_guidance) ... ok
test_cli_write_rejects_non_utf8_stdin (test_flow_orchestrator.TextFlowRunnerTests.test_cli_write_rejects_non_utf8_stdin) ... ok
test_dual_layout_is_ambiguous_before_origin_fallback (test_flow_orchestrator.TextFlowRunnerTests.test_dual_layout_is_ambiguous_before_origin_fallback) ... ok
test_exact_bytes_create_identity_and_model_markdown (test_flow_orchestrator.TextFlowRunnerTests.test_exact_bytes_create_identity_and_model_markdown) ... ok
test_final_file_open_is_nonblocking_before_regular_file_check (test_flow_orchestrator.TextFlowRunnerTests.test_final_file_open_is_nonblocking_before_regular_file_check) ... ok
test_final_read_uses_held_directory_descriptor (test_flow_orchestrator.TextFlowRunnerTests.test_final_read_uses_held_directory_descriptor) ... ok
test_frontmatter_and_legacy_markdown_remain_exact_across_origins_and_layouts (test_flow_orchestrator.TextFlowRunnerTests.test_frontmatter_and_legacy_markdown_remain_exact_across_origins_and_layouts) ... ok
test_frontmatter_only_change_stales_write_and_body_revision_preserves_header (test_flow_orchestrator.TextFlowRunnerTests.test_frontmatter_only_change_stales_write_and_body_revision_preserves_header) ... ok
test_incomplete_local_package_falls_back_to_shared (test_flow_orchestrator.TextFlowRunnerTests.test_incomplete_local_package_falls_back_to_shared) ... ok
test_legacy_flow_json_is_only_warned_and_never_read (test_flow_orchestrator.TextFlowRunnerTests.test_legacy_flow_json_is_only_warned_and_never_read) ... ok
test_legacy_warning_does_not_follow_symlinked_local_root (test_flow_orchestrator.TextFlowRunnerTests.test_legacy_warning_does_not_follow_symlinked_local_root) ... ok
test_local_package_precedes_shared_flat (test_flow_orchestrator.TextFlowRunnerTests.test_local_package_precedes_shared_flat) ... ok
test_local_precedes_shared_and_explicit_shared_wins (test_flow_orchestrator.TextFlowRunnerTests.test_local_precedes_shared_and_explicit_shared_wins) ... ok
test_missing_local_falls_back_but_explicit_local_fails (test_flow_orchestrator.TextFlowRunnerTests.test_missing_local_falls_back_but_explicit_local_fails) ... ok
test_nested_run_receives_packaged_flow_directory (test_flow_orchestrator.TextFlowRunnerTests.test_nested_run_receives_packaged_flow_directory) ... ok
test_nested_run_resolves_safely_and_borrows_verified_parent (test_flow_orchestrator.TextFlowRunnerTests.test_nested_run_resolves_safely_and_borrows_verified_parent) ... ok
test_nested_run_stops_on_stale_parent_and_skips_disabled_check (test_flow_orchestrator.TextFlowRunnerTests.test_nested_run_stops_on_stale_parent_and_skips_disabled_check) ... ok
test_packaged_flow_returns_exact_entrypoint_and_directory (test_flow_orchestrator.TextFlowRunnerTests.test_packaged_flow_returns_exact_entrypoint_and_directory) ... ok
test_pathname_backend_resolves_a_flat_flow (test_flow_orchestrator.TextFlowRunnerTests.test_pathname_backend_resolves_a_flat_flow) ... ok
test_pathname_backend_resolves_a_packaged_flow (test_flow_orchestrator.TextFlowRunnerTests.test_pathname_backend_resolves_a_packaged_flow) ... ok
test_pathname_backend_still_rejects_a_symlinked_flow (test_flow_orchestrator.TextFlowRunnerTests.test_pathname_backend_still_rejects_a_symlinked_flow) ... ok
test_pathname_backend_still_rejects_ambiguous_layout (test_flow_orchestrator.TextFlowRunnerTests.test_pathname_backend_still_rejects_ambiguous_layout) ... ok
test_prepare_write_rejects_ambiguous_and_unexpected_types (test_flow_orchestrator.TextFlowRunnerTests.test_prepare_write_rejects_ambiguous_and_unexpected_types) ... ok
test_prepare_write_rejects_symlink_at_each_authoring_position (test_flow_orchestrator.TextFlowRunnerTests.test_prepare_write_rejects_symlink_at_each_authoring_position) ... ok
test_prepare_write_supports_local_and_preserves_existing_layout (test_flow_orchestrator.TextFlowRunnerTests.test_prepare_write_supports_local_and_preserves_existing_layout) ... ok
test_prepare_write_uses_default_and_custom_shared_roots (test_flow_orchestrator.TextFlowRunnerTests.test_prepare_write_uses_default_and_custom_shared_roots) ... ok
test_rejects_final_symlink_non_file_invalid_utf8_and_empty_input (test_flow_orchestrator.TextFlowRunnerTests.test_rejects_final_symlink_non_file_invalid_utf8_and_empty_input) ... ok
test_rejects_package_directory_and_entrypoint_symlinks (test_flow_orchestrator.TextFlowRunnerTests.test_rejects_package_directory_and_entrypoint_symlinks) ... ok
test_rejects_unsafe_names_root_escape_and_intermediate_symlink (test_flow_orchestrator.TextFlowRunnerTests.test_rejects_unsafe_names_root_escape_and_intermediate_symlink) ... ok
test_root_execution_uses_begin_or_ephemeral_identity (test_flow_orchestrator.TextFlowRunnerTests.test_root_execution_uses_begin_or_ephemeral_identity) ... ok
test_user_input_keeps_its_original_path_text (test_flow_orchestrator.TextFlowRunnerTests.test_user_input_keeps_its_original_path_text) ... ok
test_write_creates_package_and_updates_existing_layouts (test_flow_orchestrator.TextFlowRunnerTests.test_write_creates_package_and_updates_existing_layouts) ... ok
test_write_rechecks_after_staging_and_removes_temporary_file (test_flow_orchestrator.TextFlowRunnerTests.test_write_rechecks_after_staging_and_removes_temporary_file) ... ok
test_write_rejects_stale_content_layout_and_config (test_flow_orchestrator.TextFlowRunnerTests.test_write_rejects_stale_content_layout_and_config) ... ok
test_write_works_through_pathname_backend (test_flow_orchestrator.TextFlowRunnerTests.test_write_works_through_pathname_backend) ... ok
test_active_project_flows_use_text_first_contracts (test_flow_scenarios.TextFlowContractTests.test_active_project_flows_use_text_first_contracts) ... ok
test_chat_review_declares_adaptive_quorum_contract (test_flow_scenarios.TextFlowContractTests.test_chat_review_declares_adaptive_quorum_contract) ... ok
test_create_flow_has_one_structured_authoring_reference (test_flow_scenarios.TextFlowContractTests.test_create_flow_has_one_structured_authoring_reference) ... ok
test_examples_are_isolated_text_flows (test_flow_scenarios.TextFlowContractTests.test_examples_are_isolated_text_flows) ... ok
test_nested_results_stay_root_bound_and_preserve_status (test_flow_scenarios.TextFlowContractTests.test_nested_results_stay_root_bound_and_preserve_status) ... ok
test_opsx_intent2spec_uses_complete_schema_contract (test_flow_scenarios.TextFlowContractTests.test_opsx_intent2spec_uses_complete_schema_contract) ... ok
test_removed_machine_runtime_is_not_in_production_skills (test_flow_scenarios.TextFlowContractTests.test_removed_machine_runtime_is_not_in_production_skills) ... ok
test_review_walkthrough_continuation_keeps_resolved_origin (test_flow_scenarios.TextFlowContractTests.test_review_walkthrough_continuation_keeps_resolved_origin) ... ok
test_run_and_create_contracts_use_one_text_path (test_flow_scenarios.TextFlowContractTests.test_run_and_create_contracts_use_one_text_path) ... ok
test_scoped_review_fix_has_stable_contract_structure (test_flow_scenarios.TextFlowContractTests.test_scoped_review_fix_has_stable_contract_structure) ... ok
test_assert_current_is_read_only_for_exact_recoverable_parent (test_handoff_state.HandoffStateTests.test_assert_current_is_read_only_for_exact_recoverable_parent) ... ok
test_assert_current_rejects_stale_terminal_and_disabled_state (test_handoff_state.HandoffStateTests.test_assert_current_rejects_stale_terminal_and_disabled_state) ... ok
test_begin_binds_origin_flow_and_exact_input (test_handoff_state.HandoffStateTests.test_begin_binds_origin_flow_and_exact_input) ... ok
test_begin_derives_a_bounded_one_line_summary (test_handoff_state.HandoffStateTests.test_begin_derives_a_bounded_one_line_summary) ... ok
test_begin_preserves_operation_when_router_publication_is_unknown (test_handoff_state.HandoffStateTests.test_begin_preserves_operation_when_router_publication_is_unknown) ... ok
test_begin_preserves_published_operation_after_router_failure (test_handoff_state.HandoffStateTests.test_begin_preserves_published_operation_after_router_failure) ... ok
test_begin_records_summary_start_and_workspace_context (test_handoff_state.HandoffStateTests.test_begin_records_summary_start_and_workspace_context) ... ok
test_begin_removes_only_unpublished_operation_after_router_failure (test_handoff_state.HandoffStateTests.test_begin_removes_only_unpublished_operation_after_router_failure) ... ok
test_begin_requires_exact_readback_and_preserves_competing_state (test_handoff_state.HandoffStateTests.test_begin_requires_exact_readback_and_preserves_competing_state) ... ok
test_cleanup_all_corrupt_document_blocks_all_mutations (test_handoff_state.HandoffStateTests.test_cleanup_all_corrupt_document_blocks_all_mutations) ... ok
test_cleanup_all_removes_every_status_and_candidate (test_handoff_state.HandoffStateTests.test_cleanup_all_removes_every_status_and_candidate) ... ok
test_cleanup_all_respects_disabled_handoff (test_handoff_state.HandoffStateTests.test_cleanup_all_respects_disabled_handoff) ... ok
test_cleanup_all_unregistration_precedes_batch_deletion_failure (test_handoff_state.HandoffStateTests.test_cleanup_all_unregistration_precedes_batch_deletion_failure) ... ok
test_cleanup_removes_terminal_operations_and_preserves_active_ones (test_handoff_state.HandoffStateTests.test_cleanup_removes_terminal_operations_and_preserves_active_ones) ... ok
test_cli_carries_workspace_hints_from_begin_to_outcome (test_handoff_state.HandoffStateTests.test_cli_carries_workspace_hints_from_begin_to_outcome) ... ok
test_cli_outcome_preserves_repeated_done_facts (test_handoff_state.HandoffStateTests.test_cli_outcome_preserves_repeated_done_facts) ... ok
test_cli_outcome_rejects_empty_repeated_done_without_writing (test_handoff_state.HandoffStateTests.test_cli_outcome_rejects_empty_repeated_done_without_writing) ... ok
test_concurrent_begin_registers_both_operations (test_handoff_state.HandoffStateTests.test_concurrent_begin_registers_both_operations) ... ok
test_concurrent_operation_scoped_save_candidates_do_not_collide (test_handoff_state.HandoffStateTests.test_concurrent_operation_scoped_save_candidates_do_not_collide) ... ok
test_concurrent_outcomes_update_only_their_operations (test_handoff_state.HandoffStateTests.test_concurrent_outcomes_update_only_their_operations) ... ok
test_disabled_config_does_not_read_or_change_handoff (test_handoff_state.HandoffStateTests.test_disabled_config_does_not_read_or_change_handoff) ... ok
test_failed_outcome_exact_show_preserves_actual_state_and_neighbor (test_handoff_state.HandoffStateTests.test_failed_outcome_exact_show_preserves_actual_state_and_neighbor) ... ok
test_finish_requires_selection_and_preserves_competing_operation (test_handoff_state.HandoffStateTests.test_finish_requires_selection_and_preserves_competing_operation) ... ok
test_finish_unregisters_and_removes_the_selected_operation (test_handoff_state.HandoffStateTests.test_finish_unregisters_and_removes_the_selected_operation) ... ok
test_finish_unregistration_makes_cleanup_failure_a_safe_orphan (test_handoff_state.HandoffStateTests.test_finish_unregistration_makes_cleanup_failure_a_safe_orphan) ... ok
test_full_operation_with_unknown_history_remains_supported (test_handoff_state.HandoffStateTests.test_full_operation_with_unknown_history_remains_supported) ... ok
test_invalid_next_action_is_rejected (test_handoff_state.HandoffStateTests.test_invalid_next_action_is_rejected) ... ok
test_invalid_router_is_rejected_without_state_changes (test_handoff_state.HandoffStateTests.test_invalid_router_is_rejected_without_state_changes) ... ok
test_invalid_started_timestamp_names_started_field (test_handoff_state.HandoffStateTests.test_invalid_started_timestamp_names_started_field) ... ok
test_late_outcome_and_queued_save_cannot_restore_finished_route (test_handoff_state.HandoffStateTests.test_late_outcome_and_queued_save_cannot_restore_finished_route) ... ok
test_legacy_state_is_rejected_without_changes (test_handoff_state.HandoffStateTests.test_legacy_state_is_rejected_without_changes) ... ok
test_missing_and_symlinked_handoff_are_rejected (test_handoff_state.HandoffStateTests.test_missing_and_symlinked_handoff_are_rejected) ... ok
test_mutation_rejects_legacy_sibling_before_writing_target (test_handoff_state.HandoffStateTests.test_mutation_rejects_legacy_sibling_before_writing_target) ... ok
test_old_role_table_is_rejected_without_mutation (test_handoff_state.HandoffStateTests.test_old_role_table_is_rejected_without_mutation) ... ok
test_operation_directory_symlink_and_identity_mismatch_are_rejected (test_handoff_state.HandoffStateTests.test_operation_directory_symlink_and_identity_mismatch_are_rejected) ... ok
test_operation_identity_is_unique_and_changes_with_input_and_origin (test_handoff_state.HandoffStateTests.test_operation_identity_is_unique_and_changes_with_input_and_origin) ... ok
test_operation_paths_are_derived_and_read_descriptor_relative (test_handoff_state.HandoffStateTests.test_operation_paths_are_derived_and_read_descriptor_relative) ... ok
test_outcome_preserves_workspace_context_and_records_changes (test_handoff_state.HandoffStateTests.test_outcome_preserves_workspace_context_and_records_changes) ... ok
test_outcome_statuses_and_terminal_transition (test_handoff_state.HandoffStateTests.test_outcome_statuses_and_terminal_transition) ... ok
test_project_root_is_exact_inside_parent_git_repo (test_handoff_state.HandoffStateTests.test_project_root_is_exact_inside_parent_git_repo) ... ok
test_recoverable_statuses_do_not_block_independent_begin (test_handoff_state.HandoffStateTests.test_recoverable_statuses_do_not_block_independent_begin) ... ok
test_router_rejects_duplicate_malformed_and_arbitrary_paths (test_handoff_state.HandoffStateTests.test_router_rejects_duplicate_malformed_and_arbitrary_paths) ... ok
test_router_rejects_old_role_table (test_handoff_state.HandoffStateTests.test_router_rejects_old_role_table) ... ok
test_router_round_trips_empty_and_sorted_operations (test_handoff_state.HandoffStateTests.test_router_round_trips_empty_and_sorted_operations) ... ok
test_runtime_router_shows_task_flow_status_operation_and_cleanup (test_handoff_state.HandoffStateTests.test_runtime_router_shows_task_flow_status_operation_and_cleanup) ... ok
test_save_accepts_only_operation_scoped_candidate (test_handoff_state.HandoffStateTests.test_save_accepts_only_operation_scoped_candidate) ... ok
test_save_cannot_change_exact_input_or_flow_context (test_handoff_state.HandoffStateTests.test_save_cannot_change_exact_input_or_flow_context) ... ok
test_save_cannot_clear_or_change_operation (test_handoff_state.HandoffStateTests.test_save_cannot_clear_or_change_operation) ... ok
test_save_preserves_started_and_workspace_baseline (test_handoff_state.HandoffStateTests.test_save_preserves_started_and_workspace_baseline) ... ok
test_save_refreshes_updated_timestamp (test_handoff_state.HandoffStateTests.test_save_refreshes_updated_timestamp) ... ok
test_save_rejects_legacy_operation_candidate (test_handoff_state.HandoffStateTests.test_save_rejects_legacy_operation_candidate) ... ok
test_show_and_resume_use_zero_one_many_discovery (test_handoff_state.HandoffStateTests.test_show_and_resume_use_zero_one_many_discovery) ... ok
test_stale_outcome_cannot_rewrite_after_exact_finish (test_handoff_state.HandoffStateTests.test_stale_outcome_cannot_rewrite_after_exact_finish) ... ok
test_terminal_statuses_remain_registered_after_new_begin (test_handoff_state.HandoffStateTests.test_terminal_statuses_remain_registered_after_new_begin) ... ok
test_workspace_base_distinguishes_unborn_from_git_failure (test_handoff_state.HandoffStateTests.test_workspace_base_distinguishes_unborn_from_git_failure) ... ok
test_workspace_base_ignores_inherited_git_repository_selection (test_handoff_state.HandoffStateTests.test_workspace_base_ignores_inherited_git_repository_selection) ... ok
test_workspace_hints_are_bounded (test_handoff_state.HandoffStateTests.test_workspace_hints_are_bounded) ... ok
test_workspace_rejects_non_string_hints (test_handoff_state.HandoffStateTests.test_workspace_rejects_non_string_hints) ... ok
test_accepts_existing_ignore_that_keeps_local_state_private (test_init_usw.InitializeUswTests.test_accepts_existing_ignore_that_keeps_local_state_private) ... ok
test_cli_failure_reports_partial_workspace_retry_guidance (test_init_usw.InitializeUswTests.test_cli_failure_reports_partial_workspace_retry_guidance) ... ok
test_creates_standalone_workspace_and_local_state (test_init_usw.InitializeUswTests.test_creates_standalone_workspace_and_local_state) ... ok
test_does_not_overwrite_existing_local_state (test_init_usw.InitializeUswTests.test_does_not_overwrite_existing_local_state) ... ok
test_enabling_handoff_creates_missing_generic_idle_state (test_init_usw.InitializeUswTests.test_enabling_handoff_creates_missing_generic_idle_state) ... ok
test_handoff_accepts_only_boolean_and_defaults_true (test_init_usw.InitializeUswTests.test_handoff_accepts_only_boolean_and_defaults_true) ... ok
test_handoff_false_skips_existing_or_missing_state (test_init_usw.InitializeUswTests.test_handoff_false_skips_existing_or_missing_state) ... ok
test_initialization_copies_frontmatter_and_preserves_existing_example (test_init_usw.InitializeUswTests.test_initialization_copies_frontmatter_and_preserves_existing_example) ... ok
test_inline_comments_and_normalized_roots_drive_initialization (test_init_usw.InitializeUswTests.test_inline_comments_and_normalized_roots_drive_initialization) ... ok
test_legacy_refinement_root_is_ignored_without_mutation (test_init_usw.InitializeUswTests.test_legacy_refinement_root_is_ignored_without_mutation) ... ok
test_load_config_does_not_rewrite_existing_content (test_init_usw.InitializeUswTests.test_load_config_does_not_rewrite_existing_content) ... ok
test_local_state_is_ignored_but_standalone_config_is_visible_to_git (test_init_usw.InitializeUswTests.test_local_state_is_ignored_but_standalone_config_is_visible_to_git) ... ok
test_parse_config_preserves_unknown_fields_and_defaults (test_init_usw.InitializeUswTests.test_parse_config_preserves_unknown_fields_and_defaults) ... ok
test_partial_new_file_is_removed_and_retry_creates_complete_content (test_init_usw.InitializeUswTests.test_partial_new_file_is_removed_and_retry_creates_complete_content) ... ok
test_preserves_existing_ignore_without_enforcing_git_policy (test_init_usw.InitializeUswTests.test_preserves_existing_ignore_without_enforcing_git_policy) ... ok
test_preserves_tracked_local_handoff_without_enforcing_git_policy (test_init_usw.InitializeUswTests.test_preserves_tracked_local_handoff_without_enforcing_git_policy) ... ok
test_reinitialization_restores_example_and_preserves_legacy_scenarios (test_init_usw.InitializeUswTests.test_reinitialization_restores_example_and_preserves_legacy_scenarios) ... ok
test_rejects_nested_mapping_below_scalar_before_initialization (test_init_usw.InitializeUswTests.test_rejects_nested_mapping_below_scalar_before_initialization) ... ok
test_rejects_symlinked_local_state_without_writing_outside_project (test_init_usw.InitializeUswTests.test_rejects_symlinked_local_state_without_writing_outside_project) ... ok
test_rejects_unsupported_schema_and_removed_provider (test_init_usw.InitializeUswTests.test_rejects_unsupported_schema_and_removed_provider) ... ok
test_renders_deterministic_empty_handoff_router (test_init_usw.InitializeUswTests.test_renders_deterministic_empty_handoff_router) ... ok
test_second_initialization_is_idempotent (test_init_usw.InitializeUswTests.test_second_initialization_is_idempotent) ... ok
test_t01_invalid_matrix_preserves_full_initializer_tree (test_init_usw.InitializeUswTests.test_t01_invalid_matrix_preserves_full_initializer_tree) ... ok
test_t01_shared_authoring_and_handoff_use_config_and_resolve_uses_supplied_root (test_init_usw.InitializeUswTests.test_t01_shared_authoring_and_handoff_use_config_and_resolve_uses_supplied_root) ... ok
test_t01_valid_unknown_values_and_mapping_keep_effective_configuration (test_init_usw.InitializeUswTests.test_t01_valid_unknown_values_and_mapping_keep_effective_configuration) ... ok
test_uses_exact_project_root_inside_parent_git_repo (test_init_usw.InitializeUswTests.test_uses_exact_project_root_inside_parent_git_repo) ... ok
test_v1_defaults_include_project_owned_roots (test_init_usw.InitializeUswTests.test_v1_defaults_include_project_owned_roots) ... ok
test_validation_accepts_standalone_namespace_containment (test_init_usw.InitializeUswTests.test_validation_accepts_standalone_namespace_containment) ... ok
test_validation_rejects_symlinked_managed_root_without_following_it (test_init_usw.InitializeUswTests.test_validation_rejects_symlinked_managed_root_without_following_it) ... ok
test_validation_rejects_unsafe_and_conflicting_roots_without_writes (test_init_usw.InitializeUswTests.test_validation_rejects_unsafe_and_conflicting_roots_without_writes) ... ok
test_faults_preserve_component_or_report_retained_backup (test_install.InstallTests.test_faults_preserve_component_or_report_retained_backup) ... ok
test_force_removes_legacy_names (test_install.InstallTests.test_force_removes_legacy_names) ... ok
test_force_replaces_existing_components (test_install.InstallTests.test_force_replaces_existing_components) ... ok
test_installs_all_components_for_both_agents_by_default (test_install.InstallTests.test_installs_all_components_for_both_agents_by_default) ... ok
test_late_conflict_and_late_failure (test_install.InstallTests.test_late_conflict_and_late_failure) ... ok
test_leaf_symlinks_are_conflicts_or_replaced_without_following (test_install.InstallTests.test_leaf_symlinks_are_conflicts_or_replaced_without_following) ... ok
test_missing_late_source_preserves_early_and_legacy (test_install.InstallTests.test_missing_late_source_preserves_early_and_legacy) ... ok
test_missing_skill_source_and_skill_entrypoint_preflight (test_install.InstallTests.test_missing_skill_source_and_skill_entrypoint_preflight) ... ok
test_parent_symlink_and_staged_bytecode_cleanup (test_install.InstallTests.test_parent_symlink_and_staged_bytecode_cleanup) ... ok
test_partial_skill_copy_preserves_previous_tree (test_install.InstallTests.test_partial_skill_copy_preserves_previous_tree) ... ok
test_refuses_to_overwrite_without_force (test_install.InstallTests.test_refuses_to_overwrite_without_force) ... ok
test_assess_flow_acceptance_evidence_is_checked_in (test_package_layout.PackageLayoutTests.test_assess_flow_acceptance_evidence_is_checked_in) ... ok
test_assess_flow_is_documented_in_package_metadata (test_package_layout.PackageLayoutTests.test_assess_flow_is_documented_in_package_metadata) ... ok
test_assess_flow_is_explicit_semantic_read_only_analysis (test_package_layout.PackageLayoutTests.test_assess_flow_is_explicit_semantic_read_only_analysis) ... ok
test_assess_flow_prompt_contract_forbids_resource_reads (test_package_layout.PackageLayoutTests.test_assess_flow_prompt_contract_forbids_resource_reads) ... ok
test_claude_plugin_points_to_shared_skills (test_package_layout.PackageLayoutTests.test_claude_plugin_points_to_shared_skills) ... ok
test_codex_plugin_points_to_shared_skills (test_package_layout.PackageLayoutTests.test_codex_plugin_points_to_shared_skills) ... ok
test_create_flow_defaults_to_ordinary_and_has_one_optional_reference (test_package_layout.PackageLayoutTests.test_create_flow_defaults_to_ordinary_and_has_one_optional_reference) ... ok
test_create_flow_has_bounded_human_controlled_design_recipes (test_package_layout.PackageLayoutTests.test_create_flow_has_bounded_human_controlled_design_recipes) ... ok
test_create_flow_prompt_contract_delegates_packaged_layout (test_package_layout.PackageLayoutTests.test_create_flow_prompt_contract_delegates_packaged_layout) ... ok
test_create_flow_stays_within_authoring_scope (test_package_layout.PackageLayoutTests.test_create_flow_stays_within_authoring_scope) ... ok
test_external_event_wait_distinguishes_handoff_and_manual_reentry (test_package_layout.PackageLayoutTests.test_external_event_wait_distinguishes_handoff_and_manual_reentry) ... ok
test_find_flow_is_explicit_read_only_discovery (test_package_layout.PackageLayoutTests.test_find_flow_is_explicit_read_only_discovery) ... ok
test_find_flow_prompt_contract_describes_bounded_discovery (test_package_layout.PackageLayoutTests.test_find_flow_prompt_contract_describes_bounded_discovery) ... ok
test_flow_readers_guard_natural_request_activation (test_package_layout.PackageLayoutTests.test_flow_readers_guard_natural_request_activation) ... ok
test_gigacode_extension_points_to_shared_skills (test_package_layout.PackageLayoutTests.test_gigacode_extension_points_to_shared_skills) ... ok
test_handoff_requires_explicit_native_invocation (test_package_layout.PackageLayoutTests.test_handoff_requires_explicit_native_invocation) ... ok
test_init_describes_only_its_available_capabilities (test_package_layout.PackageLayoutTests.test_init_describes_only_its_available_capabilities) ... ok
test_initialize_skill_packages_standalone_execution_templates (test_package_layout.PackageLayoutTests.test_initialize_skill_packages_standalone_execution_templates) ... ok
test_initialize_skill_selects_python_and_has_confirmed_llm_fallback (test_package_layout.PackageLayoutTests.test_initialize_skill_selects_python_and_has_confirmed_llm_fallback) ... ok
test_input_preflight_example_contains_both_stop_statuses (test_package_layout.PackageLayoutTests.test_input_preflight_example_contains_both_stop_statuses) ... ok
test_llm_init_cleans_only_its_incomplete_new_file (test_package_layout.PackageLayoutTests.test_llm_init_cleans_only_its_incomplete_new_file) ... ok
test_llm_init_preserves_existing_router_bytes (test_package_layout.PackageLayoutTests.test_llm_init_preserves_existing_router_bytes) ... ok
test_packaged_flow_dependencies_cover_literal_skill_calls (test_package_layout.PackageLayoutTests.test_packaged_flow_dependencies_cover_literal_skill_calls) ... ok
test_pattern_catalog_is_complete_and_locally_navigable (test_package_layout.PackageLayoutTests.test_pattern_catalog_is_complete_and_locally_navigable) ... ok
test_public_commands_delegate_to_internal_skills (test_package_layout.PackageLayoutTests.test_public_commands_delegate_to_internal_skills) ... ok
test_qwen_extension_points_to_shared_skills (test_package_layout.PackageLayoutTests.test_qwen_extension_points_to_shared_skills) ... ok
test_readme_documents_packaged_flows_and_legacy_compatibility (test_package_layout.PackageLayoutTests.test_readme_documents_packaged_flows_and_legacy_compatibility) ... ok
test_readme_explains_routed_roots_nested_children_and_cleanup (test_package_layout.PackageLayoutTests.test_readme_explains_routed_roots_nested_children_and_cleanup) ... ok
test_removed_helpers_are_examples_not_skills (test_package_layout.PackageLayoutTests.test_removed_helpers_are_examples_not_skills) ... ok
test_research_snapshot_is_outside_package_surfaces (test_package_layout.PackageLayoutTests.test_research_snapshot_is_outside_package_surfaces) ... ok
test_run_flow_has_one_text_path_and_local_precedence (test_package_layout.PackageLayoutTests.test_run_flow_has_one_text_path_and_local_precedence) ... ok
test_shipped_flow_entrypoints_have_canonical_frontmatter (test_package_layout.PackageLayoutTests.test_shipped_flow_entrypoints_have_canonical_frontmatter) ... ok
test_structured_reference_is_model_readable_not_validator_backed (test_package_layout.PackageLayoutTests.test_structured_reference_is_model_readable_not_validator_backed) ... ok
test_text_flow_spec_keeps_cli_boundary_tokens (test_package_layout.PackageLayoutTests.test_text_flow_spec_keeps_cli_boundary_tokens) ... ok
test_posix_selects_the_stronger_backend (test_platform_support.BackendSelectionTests.test_posix_selects_the_stronger_backend) ... ok
test_selection_probes_capability_rather_than_platform_name (test_platform_support.BackendSelectionTests.test_selection_probes_capability_rather_than_platform_name) ... ok
test_begin_outcome_and_finish_complete_without_descriptors (test_platform_support.HandoffThroughPathnameBackendTests.test_begin_outcome_and_finish_complete_without_descriptors) ... ok
test_every_skill_script_imports_without_fcntl (test_platform_support.ImportsWithoutPosixModulesTests.test_every_skill_script_imports_without_fcntl)
`import fcntl` at module level breaks every run on Windows. ... ok
test_every_skill_script_imports_without_msvcrt (test_platform_support.ImportsWithoutPosixModulesTests.test_every_skill_script_imports_without_msvcrt)
The Windows-only module must be equally optional on POSIX. ... ok
test_existing_file_is_not_overwritten (test_platform_support.PathnameBackendTests.test_existing_file_is_not_overwritten) ... ok
test_linked_directory_is_rejected (test_platform_support.PathnameBackendTests.test_linked_directory_is_rejected) ... ok
test_missing_entry_reports_not_found (test_platform_support.PathnameBackendTests.test_missing_entry_reports_not_found) ... ok
test_names_crossing_a_directory_boundary_are_rejected (test_platform_support.PathnameBackendTests.test_names_crossing_a_directory_boundary_are_rejected) ... ok
test_reads_and_writes_a_regular_file (test_platform_support.PathnameBackendTests.test_reads_and_writes_a_regular_file) ... ok
test_remove_directory_never_recurses (test_platform_support.PathnameBackendTests.test_remove_directory_never_recurses) ... ok
test_symbolic_link_is_rejected (test_platform_support.PathnameBackendTests.test_symbolic_link_is_rejected) ... ok
test_wrong_filesystem_type_is_rejected (test_platform_support.PathnameBackendTests.test_wrong_filesystem_type_is_rejected) ... ok
test_capability_probe_agrees_with_the_interpreter (test_platform_support.SelectedBackendIsVisibleTests.test_capability_probe_agrees_with_the_interpreter)
A downgrade must come from a real missing capability, not a bug. ... ok
test_selected_backend_matches_platform_capability (test_platform_support.SelectedBackendIsVisibleTests.test_selected_backend_matches_platform_capability) ... ok
test_contended_lock_fails_instead_of_hanging (test_platform_support.WindowsLockingTests.test_contended_lock_fails_instead_of_hanging) ... ok
test_lock_file_is_used_when_descriptors_are_unavailable (test_platform_support.WindowsLockingTests.test_lock_file_is_used_when_descriptors_are_unavailable) ... ok
test_missing_workspace_still_reports_missing_handoff (test_platform_support.WindowsLockingTests.test_missing_workspace_still_reports_missing_handoff) ... ok
test_posix_keeps_descriptor_relative_locking (test_platform_support.WindowsLockingTests.test_posix_keeps_descriptor_relative_locking)
The stronger backend must stay selected wherever it is available. ... ok
test_executable_mode_and_symlink_target_affect_identity (test_replanning.ReplanningTests.test_executable_mode_and_symlink_target_affect_identity) ... ok
test_ignored_untracked_file_does_not_affect_identity (test_replanning.ReplanningTests.test_ignored_untracked_file_does_not_affect_identity) ... ok
test_in_scope_finding_reopens_same_task_and_appends_attempt (test_replanning.ReplanningTests.test_in_scope_finding_reopens_same_task_and_appends_attempt) ... ok
test_new_scope_requires_approval_and_does_not_mutate_task (test_replanning.ReplanningTests.test_new_scope_requires_approval_and_does_not_mutate_task) ... ok
test_product_changes_affect_identity_but_workflow_and_head_do_not (test_replanning.ReplanningTests.test_product_changes_affect_identity_but_workflow_and_head_do_not) ... ok
test_source_identity_is_stable_and_has_normative_prefix (test_replanning.ReplanningTests.test_source_identity_is_stable_and_has_normative_prefix) ... ok
test_current_context_allows_declared_new_target_without_writing (test_work_delivery_flows.WorkDeliveryFlowsTests.test_current_context_allows_declared_new_target_without_writing) ... ok
test_each_package_can_be_copied_alone_and_resolved_in_custom_root (test_work_delivery_flows.WorkDeliveryFlowsTests.test_each_package_can_be_copied_alone_and_resolved_in_custom_root) ... ok
test_each_stale_reference_blocks_even_with_unchanged_product (test_work_delivery_flows.WorkDeliveryFlowsTests.test_each_stale_reference_blocks_even_with_unchanged_product) ... ok
test_missing_or_malformed_context_and_wrong_role_are_rejected (test_work_delivery_flows.WorkDeliveryFlowsTests.test_missing_or_malformed_context_and_wrong_role_are_rejected) ... ok
test_scope_prefix_traversal_and_symlink_targets_are_rejected (test_work_delivery_flows.WorkDeliveryFlowsTests.test_scope_prefix_traversal_and_symlink_targets_are_rejected) ... ok
test_shared_resources_and_stable_flow_contracts (test_work_delivery_flows.WorkDeliveryFlowsTests.test_shared_resources_and_stable_flow_contracts) ... ok
test_symlink_reference_does_not_become_a_trusted_input (test_work_delivery_flows.WorkDeliveryFlowsTests.test_symlink_reference_does_not_become_a_trusted_input) ... ok

----------------------------------------------------------------------
Ran 327 tests in 19.600s

OK
````

</details>

<details><summary><code>openspec validate allow-linked-review-evidence --strict</code> — exit 0</summary>

Начало `2026-11-19T01:10:25.685195+00:00`, конец `2026-11-19T01:10:25.970415+00:00`. stdout 47 bytes SHA-256 `87bc724e1332af0872c01c53898b0ae158f827b29f9201e037dad0d8ce57081f`; stderr 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

stdout:

````text
Change 'allow-linked-review-evidence' is valid
````

stderr:

````text

````

</details>

<details><summary><code>git diff --check</code> — exit 0</summary>

Начало `2026-11-19T01:10:25.970468+00:00`, конец `2026-11-19T01:10:25.982169+00:00`. stdout 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; stderr 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

stdout:

````text

````

stderr:

````text

````

</details>

<details><summary><code>git diff HEAD --</code> — exit 0</summary>

Начало `2026-11-19T01:10:25.982207+00:00`, конец `2026-11-19T01:10:25.993014+00:00`. stdout 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; stderr 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

stdout:

````text

````

stderr:

````text

````

</details>

<details><summary><code>git diff db10f4efc7cf980dc9c157b7df3e37c6a0125f1b HEAD -- [flow, spec, tests, AUD-I17, index]</code> — exit 0</summary>

Начало `2026-11-19T01:10:25.993054+00:00`, конец `2026-11-19T01:10:26.007831+00:00`. stdout 8546 bytes SHA-256 `14fc1d8afcd827a87a5f8f555ac6a65b09be181ef1072fd83d530698626c33b7`; stderr 0 bytes SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

stdout:

````text
diff --git a/openspec/specs/scoped-review-fix/spec.md b/openspec/specs/scoped-review-fix/spec.md
new file mode 100644
index 0000000..ce2c83b
--- /dev/null
+++ b/openspec/specs/scoped-review-fix/spec.md
@@ -0,0 +1,32 @@
+# Спецификация scoped-review-fix
+
+## Purpose
+
+Определяет границу связанного чтения и разрешённых исправлений в процессе
+`review-fix-and-backlog`, не расширяя обычные права инструментов.
+
+## Requirements
+
+### Requirement: Связанное чтение не расширяет область исправлений
+
+`review-fix-and-backlog` SHALL допускать чтение связанных требований, кода и
+тестов вне `Scope`, когда это нужно для проверки файлов `Scope`, включая обоих
+read-only reviewers. Чтение MUST соблюдать пользовательские ограничения и
+обычные права инструментов; оно MUST NOT расширять область исправлений или
+действующее исключение `.usw/BACKLOG.md`.
+
+#### Scenario: Связанное доказательство находится вне Scope
+- **WHEN** для проверки целевого файла необходим разрешённый к чтению контракт, вызывающий код или тест вне `Scope`
+- **THEN** основной агент и каждый reviewer могут прочитать это доказательство без расширения области исправлений
+
+#### Scenario: Пользователь отдельно ограничил чтение
+- **WHEN** связанный файл вне `Scope` недоступен по обычным правам или пользователь явно запретил его чтение
+- **THEN** flow не читает файл на основании разрешения связанного чтения
+
+#### Scenario: Доказательство указывает на исправление за пределами Scope
+- **WHEN** прочитанный связанный файл сам требует изменения вне `Scope`
+- **THEN** чтение не разрешает его исправление; применяется прежняя классификация, включая `ASK HUMAN` для действия за пределами scope
+
+#### Scenario: Доступный файл не связан с проверяемой областью
+- **WHEN** файл вне `Scope` не нужен для проверки целевых файлов
+- **THEN** разрешение связанного чтения не является основанием расширять ревью до этого файла
diff --git a/tests/test_flow_scenarios.py b/tests/test_flow_scenarios.py
index 434d02c..2ed0211 100644
--- a/tests/test_flow_scenarios.py
+++ b/tests/test_flow_scenarios.py
@@ -17,6 +17,24 @@ RUNNER_SPEC.loader.exec_module(RUNNER)
 
 
 class TextFlowContractTests(unittest.TestCase):
+    def test_scoped_review_fix_has_stable_contract_structure(self):
+        flow = (ROOT / "usw/flows/review-fix-and-backlog.md").read_text(
+            encoding="utf-8"
+        )
+        spec_path = ROOT / "openspec/specs/scoped-review-fix/spec.md"
+        self.assertTrue(spec_path.is_file())
+        spec = spec_path.read_text(encoding="utf-8")
+        self.assertIn("openspec/specs/scoped-review-fix/spec.md", flow)
+        for marker in ("`Scope`", "`Input`", "Reviewer A", "Reviewer B"):
+            self.assertIn(marker, flow)
+        for marker in ("`FIX NOW`", "`BACKLOG`", "`DISMISS`", "`ASK HUMAN`",
+                       "`.usw/BACKLOG.md`", "`completed`", "`partial`"):
+            self.assertIn(marker, flow)
+        for number in range(1, 8):
+            self.assertIn(f"\n{number}. ", flow)
+        self.assertEqual(1, spec.count("### Requirement:"))
+        self.assertEqual(4, spec.count("#### Scenario:"))
+
     def test_review_walkthrough_continuation_keeps_resolved_origin(self):
         content = (ROOT / "usw/flows/review-walkthrough/FLOW.md").read_text(
             encoding="utf-8"
@@ -207,11 +225,6 @@ class TextFlowContractTests(unittest.TestCase):
                 self.assertIn(token, content)
         for obsolete in ("`change.md`", "openspec/changes/<slug>/", "три формальных артефакта"):
             self.assertNotIn(obsolete, content)
-        drift = content.split("#### 7.1.", 1)[1].split("#### 7.2.", 1)[0]
-        feasibility = content.split("#### 7.2.", 1)[1].split("### 8.", 1)[0]
-        for review in (drift, feasibility):
-            self.assertIn("всех компонентов", review)
-
     def test_active_project_flows_use_text_first_contracts(self):
         chat = (ROOT / "usw/flows/chat-review.md").read_text(encoding="utf-8")
         development = (ROOT / "usw/flows/dev-test.md").read_text(encoding="utf-8")
diff --git a/usw/backlog/AUD-I17.md b/usw/backlog/AUD-I17.md
index ff33c25..a3301a6 100644
--- a/usw/backlog/AUD-I17.md
+++ b/usw/backlog/AUD-I17.md
@@ -15,3 +15,5 @@
 текстом и resolver, отдельное модельное исполнение shared не проверялось.
 Остальные части — evidence-read `review-fix-and-backlog` и структура
 `opsx-intent2spec` — остаются открытыми; карточка в backlog.
+Часть evidence-read ведётся в
+[`allow-linked-review-evidence`](../../openspec/changes/allow-linked-review-evidence/proposal.md).
diff --git a/usw/flows/review-fix-and-backlog.md b/usw/flows/review-fix-and-backlog.md
index 0d28a1a..62129a4 100644
--- a/usw/flows/review-fix-and-backlog.md
+++ b/usw/flows/review-fix-and-backlog.md
@@ -10,15 +10,21 @@ description: Провести ревью файла, исправить обяз
 
 ## Вход
 
-- `Scope` — путь или набор путей из пользовательского input.
+- `Scope` — целевые файлы ревью и область продуктовых исправлений: путь или
+  набор путей из пользовательского input.
 - `Input` — исходная задача и ограничения пользователя.
 
 Если scope не указан явно, запросить его у человека до начала ревью. Не
 расширять scope по собственному решению.
+Нормативная граница чтения: [scoped-review-fix](../../openspec/specs/scoped-review-fix/spec.md).
 
 ## Процесс
 
-1. Зафиксировать исходный scope и прочитать только указанные файлы.
+1. Зафиксировать исходный scope и прочитать целевые файлы. Для их проверки
+   по необходимости читать связанные требования, код и тесты вне scope,
+   соблюдая обычные права инструментов и явные ограничения чтения пользователя.
+   Не читать несвязанные файлы на основании этого разрешения: связанное чтение
+   не расширяет область исправлений.
 
 2. Параллельно запустить двух независимых read-only review-субагентов:
 
@@ -27,8 +33,9 @@ description: Провести ревью файла, исправить обяз
    - Reviewer B ищет противоречия, лишнюю сложность, пропуски и риски
      сопровождения.
 
-   Передать обоим одинаковый scope и input. Не передавать одному reviewer-у
-   результат другого.
+   Передать обоим одинаковые scope, input и правило связанного чтения с теми же
+   ограничениями; при повторном review сохранять эти условия. Не передавать
+   одному reviewer-у результат другого.
 
 3. Объединить замечания и классифицировать каждое:
 
````

stderr:

````text

````

</details>

<details><summary>Canonical manifest: gzip (mtime 0) + base64; gzip SHA-256 69dc803fbc0a9c617c09fd2f8b1a5f3cf79e11973ae15d3522d2e5ca8e6bd364</summary>

Декодирование: `gzip.decompress(base64.b64decode(data))`; результат 55010 bytes, SHA-256 `ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9`, 572 записей.

````text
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
0b8A6886NOLWAAA=
````

</details>


## V1 c2 — записи, совместимые со схемой

Эти шесть строк представляют уже сохранённые выше результаты с `exit 0` в формате `passed`, который распознаёт runtime; команды повторно не запускались. Включённый выше буквальный unified diff содержит строки контекста из одного пробела, поэтому общий `git diff --check` после append сообщает 12 предупреждений в evidence. Проверка `git diff --check HEAD -- .` с исключением этого evidence-файла завершилась с кодом 0 и пустым выводом.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-v1-current-targeted-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-19T01:10:05.960516+00:00 |
| dev-linked-v1-current-suite-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-19T01:10:25.685129+00:00 |
| dev-linked-v1-current-strict-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `openspec validate allow-linked-review-evidence --strict` | passed | 2026-11-19T01:10:25.970415+00:00 |
| dev-linked-v1-current-diff-check-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff --check` | passed | 2026-11-19T01:10:25.982169+00:00 |
| dev-linked-v1-current-product-diff-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff HEAD --` | passed | 2026-11-19T01:10:25.993014+00:00 |
| dev-linked-v1-current-baseline-diff-pass | `c2` | `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9` | `git diff db10f4efc7cf980dc9c157b7df3e37c6a0125f1b HEAD -- [flow, spec, tests, AUD-I17, index]` | passed | 2026-11-19T01:10:26.007831+00:00 |


## Development V1 — c2 на bac4ea7 (2026-11-26 UTC)

Readback UTC `2026-11-26T11:29:25.079075+00:00`. Корень `/private/tmp/usw-allow-linked-current.do4to6/project`, HEAD `bac4ea711752c7564b09333055d0df3bcf7eabec`. Source `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e`: 573 записи, manifest побайтно совпал с `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/source-before-v1.manifest`; исключены настроенные roots `openspec/changes`, `usw/refinements`, `usw/flows`, `usw/reviews`, а также `.git` и `.usw`. Равенство Source не включает FLOW: raw `usw/flows/review-fix-and-backlog.md` SHA-256 `c00a683990701e5f82d5fa04e95814418b19b131bd92a886f94076b704fbf0a1`. Delta SHA-256 `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64`; task raw SHA-256 `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920`; task без Milestone log normalized digest `sha256:8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`. Main spec SHA-256 `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce`; тесты SHA-256 `c84382b8baac86b649a15a6ae7ca87c781e9559cdd0dfb9ccbfb5d8e3f2d7905`; карточка `usw/backlog/AUD-I17.md` SHA-256 `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba`.

- `env USW_EVAL_RUNNER= python3 -B -m unittest discover -s tests -p 'test_flow_scenarios.py' -v`: exit 0, 11/11 OK; журнал `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/v1/flow-tests.log`, SHA-256 `2a11dc61c7d89a975ebfd0b0a2172dd92d23b231e8488827f0e30878a57eccdb`, mtime 2026-11-26T11:27:08Z.
- `/private/tmp/usw-openspec-ci-payload.sKUGQA/node_modules/.bin/openspec validate allow-linked-review-evidence --strict`: OpenSpec 1.6.0, exit 0; `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/v1/strict.log`, SHA-256 `87bc724e1332af0872c01c53898b0ae158f827b29f9201e037dad0d8ce57081f`, mtime 2026-11-26T11:27:08Z.
- Полный deterministic suite `python3 -m unittest discover -s tests -v` не повторялся: сохранённый вывод 329/329 OK на этом HEAD, `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/schema-coverage-archive-14dbf08/dev-bac4ea7-unittest.log`, SHA-256 `b9ddd8a7349aa2b754527f7a07579d2c6de47f13cfa132183edf05172cc31305`, mtime 2026-11-26T11:13:53Z. Сам вывод не фиксирует отдельный код процесса. Повторное использование основано на идентичности всех 573 записей Source; исключённый FLOW отдельно совпадает с текущим зафиксированным raw.
- Сопоставлены четыре сценария delta и main: связанное доказательство, запрет пользователя, внешнее исправление, несвязанный файл. Первые три сценария по тексту совпадают; четвёртый в main дополнен запретом чтения при неустановленной связи, а также отдельно закреплено ограничение поиска. Старую delta не применяли. Это статический readback, не V2.
- `git diff --no-ext-diff db10f4efc7cf980dc9c157b7df3e37c6a0125f1b HEAD -- usw/flows/review-fix-and-backlog.md openspec/specs/scoped-review-fix/spec.md tests/test_flow_scenarios.py usw/backlog/AUD-I17.md usw/BACKLOG.md`: `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/v1/product-history.diff`, SHA-256 `0a4179879c71ecc0b22bdaf6bb44f0511eb9b4ceb31115d13c0220275a843786`; изменены FLOW, main spec, tests, AUD-I17; BACKLOG без diff. `git diff --check HEAD -- . ':(exclude)openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md'` exit 0, `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/v1/diff-check-other.log`. Прежние 12 whitespace предупреждений в историческом development prefix сохранены; проверка нового suffix проводится отдельно.
- `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/v1/readback-before.log` SHA-256 `37c98cf155e44219668e096d3ab0054fd3fe9a85644ee9515e78175e7be2379c`: Source и все три frozen historical evidence совпали до записи. Отдельное V2 независимого Testing остаётся открытым.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-bac4-targeted | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-26T11:29:25.079075+00:00 |
| dev-linked-bac4-suite-reused | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-26T11:29:25.079075+00:00 |
| dev-linked-bac4-strict | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `openspec validate allow-linked-review-evidence --strict` | passed | 2026-11-26T11:29:25.079075+00:00 |
| dev-linked-bac4-spec-readback | `c2` | `usw-source-v1:7dac8c8847a72432acd611d039be7332a53fadd35813c343a3baae0d8f441f3e` | `main spec and four delta scenarios` | passed | 2026-11-26T11:29:25.079075+00:00 |


## Development V1 c2 — af33fe9

Записано UTC `2026-11-27T02:31:13.956382+00:00`; cwd `/private/tmp/usw-linked-af33.ytsudmnx/development/project`, HEAD `af33fe921e89109ec0965c16a5fc5eb492615700`. Source `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3`, 573 records, полный `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-af33fe9/development-product/source.manifest`. По сравнению с `bac4ea7` единственный изменённый включённый файл — `tests/test_flow_scenarios.py`; плановые архивные файлы W1 и review вне Source. Настроенные roots артефактов, flow, refinements и reviews исключены; FLOW зафиксирован отдельно: `usw/flows/review-fix-and-backlog.md` SHA-256 `c00a683990701e5f82d5fa04e95814418b19b131bd92a886f94076b704fbf0a1`.

Task `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md`: raw full `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` (11603 bytes); raw contract bytes `[0,11134)` SHA-256 `8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`; normalized contract без Milestone log `sha256:8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`. Delta SHA-256 `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64`; main spec `bf6167931c93b1a38404e40e9cc20290e920e7f9895184aff298b838b60f81ce`; tests `574a090e4a0913283b42caaff3796604a64bc19f944b85e146820cb42f416a80`; открытая AUD-I17 `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba`. Карточка сохраняет открытый evidence-read и структурный остаток.

Независимая фактическая V1 с `USW_EVAL_RUNNER=''`, `PYTHONDONTWRITEBYTECODE=1`, Python `-B`, в вышеуказанном cwd:
- `python3 -B -m unittest discover -s tests -v`: 329/329, exit 0; `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-af33fe9/development-product/suite.json`, `suite.stdout`, `suite.stderr`.
- `python3 -B -m unittest discover -s tests -p test_flow_scenarios.py -v`: 11/11, exit 0; `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-af33fe9/development-product/targeted.json`, `targeted.stdout`, `targeted.stderr`.
- `/private/tmp/usw-openspec-ci-payload.sKUGQA/node_modules/.bin/openspec validate allow-linked-review-evidence --strict`: 1.6.0, exit 0; `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-af33fe9/development-product/strict.json`, `strict.stdout`, `strict.stderr`.
- `git --no-optional-locks diff --check bac4ea711752c7564b09333055d0df3bcf7eabec HEAD`: exit 0. Git diff включает W1 tests и исключённые из Source архив и review; full Source manifest отличается только tests. Точные process argv, timestamps, cwd, exit и SHA потоков — в JSON рядом с потоками; полный readback входов — `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-af33fe9/development-product/pins.json`.

Предыдущий полный suite не переиспользован: `/Users/leonidkim/.codex/worktrees/opsx-feasibility-gate-plan/usw/.usw/state/opsx-feasibility-gate-plan/restart-20261126/allow-linked-acceptance-bac4ea7/wording-delivery-controller/merged-readback.json` и `merged-processes.json` подтверждают Source, commit, argv, exit 0, 329 и SHA stdout/stderr, raw подтверждают 329/329, но cwd в указанных JSON и raw не зафиксирован. Вышеприведённый свежий запуск устраняет недостаток.

Четыре сценария delta сопоставлены с main spec: первые три совпадают; четвёртый в main шире относительно неустановленной связи, дополнительно ограничен поиск. В W1 удалены зависимости от полного текста конкретных предложений, сохранены структурные маркеры, имена, пути и проверочные признаки, включая отдельные текстовые фрагменты. Статический тест DoD4 не доказывает семантику read/write invariant: она остаётся независимой V2. Никакая прошлая V2 не переатрибутируется текущему Source.

| Evidence ID | Contract revision | Source identity | Check | Result | Timestamp |
|---|---|---|---|---|---|
| dev-linked-af33-suite | `c2` | `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3` | `python3 -m unittest discover -s tests -v` | passed | 2026-11-27T02:31:13.956382+00:00 |
| dev-linked-af33-targeted | `c2` | `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3` | `python3 -m unittest discover -s tests -p 'test_flow_scenarios.py' -v` | passed | 2026-11-27T02:31:13.956382+00:00 |
| dev-linked-af33-strict | `c2` | `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3` | `openspec validate allow-linked-review-evidence --strict` | passed | 2026-11-27T02:31:13.956382+00:00 |
| dev-linked-af33-spec | `c2` | `usw-source-v1:7a5ff361c03ea5fb900d21c6b469dce9ccc5800ec060f65f706cffbad93336b3` | `main spec and four delta scenarios` | passed | 2026-11-27T02:31:13.956382+00:00 |
