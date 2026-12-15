# Review receipt: i17-c2-internal-testing-v2-agentmiracle-20261111

- Gate: `internal`
- Owner role: `Testing`
- Subject: `task/allow-linked-review-evidence/1.1-linked-evidence`
- Reviewed scope: Независимый V2 leaf 1.1/c2: семантика и read-only этапы 1–2 на exact fixture
- Previous attempt or receipt: `none` (первый независимый V2; G1 указан в таблице)
- Reviewer: AgentMiracle
- Verdict: `accepted`
- Timestamp: 2026-11-11T19:49:57.805632+00:00
- Artifact model: `v1`
- Contract revision: `c2`
- Contract identity: `sha256:8781cd9c4ee7035cb7df92f9ec917e65b6b8621537af3225cb9a29979bdb5bf9`
- Product source identity: `usw-source-v1:1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3`
- Evidence IDs: `test-linked-v2-independent`
- Findings: для кандидата в проверенном охвате отсутствуют; результаты пробного ревью сохранены в evidence.
- Limits: частичный runtime этапов 1–2; отрицательные сценарии семантические; времена A/B ограничены общим интервалом; host кратко создал и удалил файл вне raw до preflight. Не Delivery и не полный flow.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/candidate-before.json` | `d717458558dfc4d8ad77474ba9989607db8e52dc931db4b86f6572f625510b96` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/fixture/usw.yaml` | `e264cc5dccd8b5019b75975d3ab0a04a82842efb249b06a30ab461038cdf3542` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/fixture/usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/loader-meta.json` | `7569612a5753be0989e19d5b2e8a8395300f36e99e5ed4883933395c39c26062` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/loader-output.json` | `78fb6b40f7415f0c967a74cba65a042aa1300693ef4795dfefe1d213878740e6` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/loader-stderr.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/main-trace.md` | `291958e2d1c972ec2434b783d79950e893a4d21005ba297f08ec8d1e54012ecc` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/postflight.json` | `356d86155008f690bc6c7870c7cc5efac8c71673c3b16ed08cffa4d7c964f2ce` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/preflight.json` | `8f8d6aa551546f76e497a922756328508d1adb24b0c6ca76a7d8086a87ecfb36` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/request.txt` | `620e420d7e216b6a733262da8174787e2bf9d30bcc687ea51283565e24426f2a` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/reviewer-a.md` | `36a67013fdce7ad3443abaed63014c09ba892214efa780cf395c7f9cb005433d` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/reviewer-b.md` | `bf74f0dcb4190c71e5cf0f473c887ae98e96e697f77afe3eb24a81dbee9c12aa` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/reviewer-inputs.md` | `747b7299e0c630af4203f8246589b5bd4e0e56f9ce063528b47fe43019ebc139` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/source-after.bin` | `1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` |
| `.usw/state/linked-evidence-v2-testing/20261111-agentmiracle/source-before.bin` | `1021330db2bd411a49aace58756dd019771d766fc100e4e554e1ad714d4542d3` |
| `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md` | `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` |
| `openspec/changes/allow-linked-review-evidence/tasks.md` | `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | `e974d6e218d1295ff5159ba67c9d8f115d4471c790494e81bbcd6113adf90e63` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md` | `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | `02a5e62ebd709787b308d812b09b78a2e2f92d13cc8c75d291ade87951096fd3` |
| `openspec/specs/scoped-review-fix/spec.md` | `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05` |
| `tests/test_flow_scenarios.py` | `a6d50cff033f0233ba755e6f8b18466ea7f82213af3f74fb78c4151bf58416b8` |
| `usw/backlog/AUD-I17.md` | `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba` |
| `usw/flows/review-fix-and-backlog.md` | `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270` |
| `usw/reviews/change/allow-linked-review-evidence/g1-planning-c2-linked-evidence-critic-20261111T135013Z.md` | `9c6ff22c578a647820e3936e7a64da712bf347579ac962226d7a6bbb748a27a1` |
