# Review receipt: validate-v1-evidence-before-transfer-c1-v2-transition

- Gate: `transition`
- Owner role: `Testing`
- Subject: `task/validate-v1-evidence-before-transfer/1.1`
- Reviewed scope: основная спецификация execution-artifacts, адресный stable-token тест, исходные V1 strict/targeted/full и наблюдение изолированной передачи, независимые V2 проверки.
- Previous attempt or receipt: первая apply-попытка `c1` по `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/v2-handoff.json`.
- Reviewer: независимый Tester `/root/v2_evidence_transfer_tester`.
- Verdict: `rejected`
- Timestamp: 2026-11-19T02:08:32Z
- Sender: `Development`
- Receiver: `Testing`
- Artifact model: `v1`
- Contract identity: `c1`
- Contract revision: `c1`
- Product source identity: `usw-source-v1:06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191`
- Evidence IDs or observed verification: `dev-v1-targeted`, `dev-v1-full`, `dev-v1-strict`, `dev-v1-transfer-positive`, `dev-v1-transfer-invalid-result`, `dev-v1-transfer-incomplete`, `dev-v1-transfer-wrong-identity`, `test-v2-targeted`, `test-v2-strict`, `test-v2-scope-source`, `test-v2-development-evidence`, `test-v2-transfer`, `test-v2-token-coverage`.
- Findings: [V2-1](../../../../../openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/testing-evidence.md#v2-1).

## Findings

- [V2-1](../../../../../openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/testing-evidence.md#v2-1) блокирует переход. Адресный тест проходит в обоих воспроизведениях ослабления требований к актуальности identities и допустимости результата.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/approved-plan-pre-checkbox.sha256` | `b6949da5e4b1dea5c44c9336719c903705af102e541784ce17de0ca0416b87c6` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/candidate-source-manifest.bin` | `06f4e0b84ef20d44b4d077df77fa379e920592cd98482c4dddccbfc85c150191` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/development-expectations.json` | `f1b6eeee218a6c66a789a8016b64470b053aa65e72bed00cc8ab9f822c057155` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/development-self-check.json` | `627712ace9ed7688c31aee8f9549ed01dde7223a8c903c8389ba0263faf1b5c2` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/fixture-expectations.json` | `1484e636e620c04501e725d4f485e565837d2f782a703662d1c379131d50d8f6` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/full.exit` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/full.log` | `af59e385ea51b2dadc81d5824cc00a7d74401b679c05b8a8e4691fd6d831414d` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/full.utc` | `f98d8e6d0198c22ba6d70e8d878dc8c23f0c5a36cd463778fbe576c31d0dc8da` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/incomplete.parse.json` | `6a8eb9935eb079dd8acd5c760652d906e054671d8f28ad7945a59e45c2561524` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/incomplete.utc` | `7fd17e0f0642f9d57d20f7fb9a72427b94cb3a77d092fc9d781a06dddc13faf4` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/invalid-result.parse.json` | `c770db1bc8fce83d2f18d78998faed70423d1efdccdd0d18e23d086ddc155e02` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/invalid-result.utc` | `7fd17e0f0642f9d57d20f7fb9a72427b94cb3a77d092fc9d781a06dddc13faf4` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/positive.parse.json` | `4a26983124b8ce15aaebc27a0e814b248b7c5484129c7b7336f5f75aea6911c5` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/positive.utc` | `7fd17e0f0642f9d57d20f7fb9a72427b94cb3a77d092fc9d781a06dddc13faf4` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/ready/positive/development-evidence.md` | `06beafb44f00e4d60d89e48ee42d553f2864e481cb598160f97349c6c63eb8b5` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/sender-decisions.json` | `41b8ab4f56a6cec4f6e61ec032490a8feec4c94cd40e2ffc61a4716052c997a5` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/sender/incomplete/development-evidence.md` | `92f6fd97b0e853e80cb93542c7a91cd4678e8490d7821c40a9ba081c42bbd966` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/sender/invalid-result/development-evidence.md` | `3e7da490341b776721ee7526dd45a240586bee4c21a0f8693ebaf03922dfde5b` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/sender/positive/development-evidence.md` | `06beafb44f00e4d60d89e48ee42d553f2864e481cb598160f97349c6c63eb8b5` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/sender/wrong-identity/development-evidence.md` | `319e89226e94a8034d4424999ded8a4e8fd829d338ff62e8fdfced3aa2d5d0d3` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/strict.exit` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/strict.log` | `1ebb8aec7e7863d5f5fcce4a46ab00b1f85a6d014726bd219f0da24053127a4f` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/strict.utc` | `e62247cb4da37f67122fad14fe37831750651f0f1fe315b6adfd657fed53b550` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/targeted.exit` | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/targeted.log` | `db2650555ccf226fa22570d21138b9a3491fa4ba0ffa90d00fe3b8c31e9f0dcf` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/targeted.utc` | `e62247cb4da37f67122fad14fe37831750651f0f1fe315b6adfd657fed53b550` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/v2-handoff.json` | `4f189a84d96a3076fe0be97adbb138cdbdf0ff19a1ca36aa25b780cd2430b676` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/wrong-identity.parse.json` | `59ff8dac4f773fda3175b8a374015d1973c758f705cb6e93e30a3e80abc302b8` |
| `.usw/state/validate-v1-evidence-before-transfer/v1.skydMvwB/wrong-identity.utc` | `7fd17e0f0642f9d57d20f7fb9a72427b94cb3a77d092fc9d781a06dddc13faf4` |
| `openspec/changes/validate-v1-evidence-before-transfer/.openspec.yaml` | `4c809c0a23df2b5d2324425b77ae5ff9b6d93d0a0f8c42e9dc20695839cf2478` |
| `openspec/changes/validate-v1-evidence-before-transfer/design.md` | `e1b6ab7dfad93f8275bac51a69d8da26cbf93815afb0a6eee5c7446fe508dab9` |
| `openspec/changes/validate-v1-evidence-before-transfer/proposal.md` | `2ee69adc5a79f6d15737288b70c3d20e8fd85757f4831ec388cc8c45ebdad9da` |
| `openspec/changes/validate-v1-evidence-before-transfer/specs/execution-artifacts/spec.md` | `77ae19fca82d12cb6773ef9ac5566be9626cfc647054486fda3b3fe3bac39ea9` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks.md` | `dd34a8a0fa878a800e45e55a5c8102519e8b654b925c7927b7c5ff40751ca826` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/development-evidence.md` | `9cf8e21fdf1452ede4e4255c18e2ca0a5df14ebbcd6343904b48a0cb83181056` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/task.md` | `73e8b0473c3fbda1f9dd1897263f54cc0e07d12bca0a5d5e7947e901d0e982f3` |
| `openspec/changes/validate-v1-evidence-before-transfer/tasks/1.1-validate-evidence-before-transfer/testing-evidence.md` | `e0f206726627aafb18d63711b2764ae5b59f069f174db8cad34cf1329fe5e5d1` |
| `openspec/specs/execution-artifacts/spec.md` | `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f` |
| `research/structured-runtime/runtime/artifact_contract.py` | `d54e921c956fbeba9db6e9ed1d6e9c4435629230ac70fa81a154fde42725aae9` |
| `skills/usw-initialize-project/templates/review/receipt.md` | `fcfc93f1ea013867059444a729aaa4e0ae811d7297f5b711a6152be4d658d5b6` |
| `skills/usw-initialize-project/templates/task/development-evidence.md` | `8e08fde49d2e82b5c2f6975d5662f64ca1d72324e65a6275d7e446229a081b2c` |
| `skills/usw-initialize-project/templates/task/testing-evidence.md` | `b3b0239f9d997d80973f10385d501cd236c6ffe3d9d99a2661f4dfac14eaddfd` |
| `tests/test_execution_artifact_transfer_contract.py` | `57b51dd80920d94bd8286d6c68456b13369c079ab6a9048bf2472599541c7685` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
