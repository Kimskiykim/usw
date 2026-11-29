# Review receipt: i17-c2-internal-testing-v2-agentmiracle-20261119

- Gate: `internal`
- Owner role: `Testing`
- Subject: `task/allow-linked-review-evidence/1.1-linked-evidence`
- Reviewed scope: Независимый V2 для 1.1/c2. Семантика и native read-only этапы 1–2 на текущем Source. Native root `usw-ephemeral:bd1b2d03-dd93-4c80-af3a-b6be8aa461a8` остановлен со статусом `paused` до этапа 3.
- Previous attempt or receipt: [i17-c2-internal-testing-v2-agentmiracle-20261111](i17-c2-internal-testing-v2-agentmiracle-20261111.md)
- Reviewer: AgentMiracle
- Verdict: `rejected`
- Timestamp: 2026-11-19T01:26:35+00:00
- Artifact model: `v1`
- Contract identity: `c2`
- Product source identity: `usw-source-v1:ee8b1a6945ecb2aaaca5e047cedfa8c0559f099c18232228d6bbc1625fb5f5d9`
- Evidence IDs or observed verification: test-linked-v2-current-native
- Findings: V2 `failed`. Reviewer A использовал широкий `rg -l`, который сканировал содержимое несвязанных файлов. Main и оба reviewer подтвердили необходимое связанное чтение. Снимки подтвердили сохранность fixture. Случай внешнего дефекта и `ASK HUMAN` покрыт семантически. Предмет квитанции — этот проход V2.

## Reviewed artifact identities

| Path | SHA-256 |
|---|---|
| `openspec/changes/allow-linked-review-evidence/specs/scoped-review-fix/spec.md` | `2bbabf72f6b7a047956eaeef1801324c6524d8aa2d72fbee885b006de8761c64` |
| `openspec/changes/allow-linked-review-evidence/tasks.md` | `463380588cee45811c5c5636fed3b351fad3b4abc36d93714fe8463085f682c8` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/development-evidence.md` | `98100f796771d9bb7064b9aa8eeba7f7cd4b37562c9c4a10e8bd5fc0b722afcd` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/task.md` | `da2d3067422572858c2248e19f649a8df1116d4755493ef4ff199c89f470f920` |
| `openspec/changes/allow-linked-review-evidence/tasks/1.1-linked-evidence/testing-evidence.md` | `2fb8f23fe5b97f7778c587f1cded9e8ccdfa08c8cb5af0f3bdd15bbddc4a2b11` |
| `openspec/context/08-process-conventions.md` | `b67958fa9d76909c9ae2a3f540eb69040f6318862433695a12209452d4809ded` |
| `openspec/specs/scoped-review-fix/spec.md` | `f4db0e59d5e79d6154f7b8ba56b0fd07b0bfc8c2aabee328244d65f6c6ba9e05` |
| `tests/test_flow_scenarios.py` | `08622ad77bc4a1f86ef51d4b8f7c172e5c89b721868bd3fba945a24d0ac48cf7` |
| `usw.yaml` | `7034a6b957b865b1272400c0a1352dbd3be4852be10a33468950785d2a7271a6` |
| `usw/backlog/AUD-F14.md` | `afe50346ca4306aaebc57f5fdf1461e3db61807c35dcfb225a177aac3d45df3f` |
| `usw/backlog/AUD-I17.md` | `f206809282ee5651b3fb8b55262e53defeb1184a4c1a3d49f062eca375e16fba` |
| `usw/flows/review-fix-and-backlog.md` | `dbe9f04e5b614838485af22f1820b3966ba85010469d0ebfd0ff90d03b4c1270` |
| `usw/flows/review-walkthrough/FLOW.md` | `dd9a3598a46cb4f944cb2357ebda5512cc14a6ac018350a8a2fe03617a3dbd8f` |
