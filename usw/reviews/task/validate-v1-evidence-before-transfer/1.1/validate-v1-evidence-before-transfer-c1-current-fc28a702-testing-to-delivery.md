# Review receipt: validate-v1-evidence-before-transfer-c1-current-fc28a702-testing-to-delivery

- Gate: `transition`
- Owner role: `Delivery`
- Subject: `task/validate-v1-evidence-before-transfer/1.1`
- Reviewed scope: Точная локальная поставка Process task `validate-v1-evidence-before-transfer/1.1 c1`: raw scope/source, актуальные Development и Testing evidence, 14 закреплённых identity V2 receipt, положительный и три удержанных сценария, исторические префиксы и receipts, применимость к целевому `dev`, а также основная execution-artifacts spec.
- Previous attempt or receipt: Current independent Testing receipt `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-current-fc28a702-transition.md`, SHA-256 `7db84b922daeb775f9e435ecc6b49bdbeeacd033f157636bf5054f9e5551c90e`; verdict `accepted`, Source `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd`.
- Sender: `Testing`
- Receiver: `Delivery`
- Reviewer: AgentMiracle, receiving Delivery
- Verdict: `accepted`
- Timestamp: `2026-11-25T23:57:48Z`
- Artifact model: `v1`
- Contract revision: `c1`
- Contract identity: `c1` in `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/task.md`
- Product source identity: `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` (573 entries)
- Evidence IDs: `dev-current-targeted`, `dev-current-full`, `dev-current-strict`, `dev-current-positive`, `dev-current-invalid-result`, `dev-current-incomplete`, `dev-current-wrong-identity`, `test-current-source-scope`, `test-current-development-evidence`, `test-current-transfer`, `test-current-history`
- Observed verification: `candidate.json` SHA-256 `3d079ee8c4a56c15d21972f241a389f45afb0966f942a240b5d7c4f9d91e9014`; все 13 candidate raw SHA-256 совпали со snapshot. Patch SHA-256 `73542e1b280014e5403f8ddfaa56c8f7c5e05094ad3597bc70688cc1e8814431`, 556 изменённых строк; целевой `/Users/leonidkim/Documents/projects/usw` на HEAD `ee8a65329f89f1dbbefa82221b84d158ca0addc3`. Read-only `git apply --check --index` завершился с кодом 0; три unrelated файла на целевом `dev` совпали со своими pinned SHA и не пересекаются с 13 путями. Source manifest snapshot повторно дал `usw-source-v1:fc28a70268cf0791f919e9c01f96170c699697b2528126360658617660ad70bd` / 573 entries. Текущий V1 evidence содержит 7/7 proof IDs и сохранённые логи; полный unittest — 329/329, exit 0, strict change exit 0. Новых запусков suite не выполнял. Current Testing receipt совпадает с SHA `7db84b922daeb775f9e435ecc6b49bdbeeacd033f157636bf5054f9e5551c90e`; его 14/14 artifact pins и три raw testing pins совпали с байтами. Предыдущие Development и Testing evidence сохранены как точные префиксы (7637 и 10048 bytes), обе предыдущие transition receipts побайтно сохранены. Raw V2 подтверждает положительный input SHA `d344b09ab862e2f33863a24b865522ed3595456369fd85262c2ba0446629e554`, 6/6 ожидаемых ID и идентичные предъявленные/полученные bytes; три отрицательных варианта удержаны: invalid-result 0/6, incomplete 5/6 и wrong-identity 5/6 при шести распознанных. Author trace фиксирует positive publish и withholding всех трёх негативных. Parser provenance SHA `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9` совпал с `git show 6ddb41c5651ff26b99e526db903a7b35c28836c4:research/structured-runtime/runtime/artifact_contract.py`; изолированные fixtures разбирались только через `EVIDENCE_ROW_RE.finditer`, снятый `_validate_completed_v1_task` не использовался как продуктовый gate. `openspec instructions apply --change validate-v1-evidence-before-transfer --json` сообщил `all_done`, 1/1. Обычный `openspec validate execution-artifacts` valid на текущей базе и candidate. Основная spec сохраняет базовые bytes целым префиксом; добавлен ровно один requirement, побайтно равный delta. Strict до/после одинаково завершился с exit 1 и теми же шестью исходными warning identities (requirements 0, 1, 3, 4, 5, 8); новых strict warnings нет.
- Findings: Препятствий для локальной передачи точного пакета не найдено. Strict warnings являются неизменённым baseline; основная spec проходит обычную валидацию. Предыдущие warnings не исправлялись и scope не расширялся.
- Limits: Receipt выпускает точный пакет в локальную ответственность Delivery. Target worktree, staging, commit и network не менялись; полный suite не повторялся.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `.usw/state/opsx-feasibility-gate-plan/restart-20261126/next-delivery-preflight/process-delivery/candidate.json` | `3d079ee8c4a56c15d21972f241a389f45afb0966f942a240b5d7c4f9d91e9014` |
| `.usw/state/opsx-feasibility-gate-plan/restart-20261126/next-delivery-preflight/process-delivery/candidate.patch` | `73542e1b280014e5403f8ddfaa56c8f7c5e05094ad3597bc70688cc1e8814431` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | `98100f796771d9bb7064b9aa8eeba7f7cd4b37562c9c4a10e8bd5fc0b722afcd` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | `2fb8f23fe5b97f7778c587f1cded9e8ccdfa08c8cb5af0f3bdd15bbddc4a2b11` |
| `openspec/changes/validate-v1-evidence-before-transfer/.openspec.yaml` | `4c809c0a23df2b5d2324425b77ae5ff9b6d93d0a0f8c42e9dc20695839cf2478` |
| `openspec/changes/validate-v1-evidence-before-transfer/design.md` | `e1b6ab7dfad93f8275bac51a69d8da26cbf93815afb0a6eee5c7446fe508dab9` |
| `openspec/changes/validate-v1-evidence-before-transfer/proposal.md` | `2ee69adc5a79f6d15737288b70c3d20e8fd85757f4831ec388cc8c45ebdad9da` |
| `openspec/changes/validate-v1-evidence-before-transfer/specs/execution-artifacts/spec.md` | `77ae19fca82d12cb6773ef9ac5566be9626cfc647054486fda3b3fe3bac39ea9` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks.md` | `dd34a8a0fa878a800e45e55a5c8102519e8b654b925c7927b7c5ff40751ca826` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/development-evidence.md` | `b295cb30bd20408f1864f3c8373821f6606ecb2ccdf09220deabcdc68825395b` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/task.md` | `d2e251d8d492822407f810bbcdf881d3e90f0e5f1bd86861d2522bb915b848f5` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/testing-evidence.md` | `33da3fc933900a546bc36d7deea741a87174bcfdee499f540ea5ffad6f2ed97b` |
| `openspec/specs/execution-artifacts/spec.md` | `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f` |
| `tests/test_execution_artifact_transfer_contract.py` | `5c589137c86f131c4d7ce99a54878383aeb962704a2f9cd88a19e28be6d93da4` |
| `usw/reviews/task/allow-linked-review-evidence/1.1-linked-evidence/i17-c2-internal-testing-v2-agentmiracle-20261119.md` | `ef40e5dfc39e5d02cee4b01bc4b1ff1209eb8505deac8f03fadebe8d20d5b0a1` |
| `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-current-fc28a702-transition.md` | `7db84b922daeb775f9e435ecc6b49bdbeeacd033f157636bf5054f9e5551c90e` |
| `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-v2-transition-r2.md` | `a915b944b842cae0fd27646ebb8c32c751c528d08897d77b29af80f01aa4cc66` |
| `usw/reviews/task/validate-v1-evidence-before-transfer/1.1/validate-v1-evidence-before-transfer-c1-v2-transition.md` | `2b04f3e8725a818bde218bb8fd40143127677ad5c0cec1eb4e6c2f19c2f4c829` |
