---
gate: internal
owner_role: Development
subject: change/reject-overlapping-install-targets
reviewer: AgentMiracle
verdict: accepted
timestamp: 2026-11-30T01:08:01.575030+00:00
---

# C‑01 — final current local Verify G4

Subject identity: `usw-source-v1:88f8126c2b075bb7d2539745ac6e0e9a5241df3f937d09e5d0148d079975ba8c` /573, HEAD `48a5bf7dcc2abbafc63202d8135d9396a1cf97ad`, exact active planning/task manifest ниже.
Reviewed scope: local active C‑01 candidate6/6, component preflight and compatibility, P2 printf closure; non-task change review, без sender/receiver и без вымышленных task-v1 fields.
Previous attempt: `.usw/state/controller/2026-11-30/c01-apply/p2-critic/Outcome.md`, SHA `767bbf4d888425121ab3fa7bba5ff2e7234d1a20fbbe686dd051275c87ad630e`; previous pre-fix P2 is closed.
Findings: none open. Report: `.usw/state/c01-current-verify/Verify.md`, SHA `42894649f69a7347af761f9026a121f1a026be1a8b45ee90f44bc8275ebd6823`.

## Short proofs

- 1.1: Development initial RED/GREEN + raw qwen/claude,codex; independent mode snapshots; P2 fresh4 exact stderr/before=after.
- 1.2: install.sh:94–110,174–190 preflight before writes; exact one printf change; sh/dash -n observed exit0.
- 2.1: raw distinct48/48, selected16/16, force48/32/16 ordered; independent mode-target relation to unchanged mechanics.
- 2.2: current P2 installer.log:14/14 actually executed, including source/occupied/fault/rollback/cleanup/symlink/legacy methods.
- 2.3: test_package_layout.py:17–31; independent layout35/35 actually executed, unchanged bytes; current full suite includes this module.
- 3.1: P2 full.log:334/334 actual exit0 on current source; fresh final local scoped1/1 and all28/28; no suite replay.

Fresh command cwd: `/private/tmp/usw-control-20261130-99uj0cq5/c01-p2-critic`; exact argv/time/exit in `.usw/state/c01-current-verify/checks.json`, SHA `3bfda337f21941c6308c3f6569cae80c5f19bd9497969ee0deef61ef7d878577`. Version1.6.0; scoped strict1/1, final local all strict28/28, status/instructions6/6, diff/index checks exit0. Actual Dev334/14 and independent Testing4subcases proved by raw immutable files below; no suite/install/native replay. Checked vs open and full Verify dimensions documented in Verify.md.

Receipt accepts exactly this local active6/6 candidate. Archive/sync/installation/hostedCI are not performed or accepted. Receipt immutable; changes to source or any reviewed artifact require a new applicable currentness result.

## Sorted reviewed artifact identities

Canonical project-relative paths; SHA-256 of raw bytes. `.usw/state/controller/...` raw inputs were read at those paths in MAIN and may be materialized unchanged under the same address in the receiving copy. Reviewer state files must be copied unchanged to `.usw/state/c01-current-verify/`. No external temp path is an artifact identity.

| Path | SHA-256 |
|---|---|
| `.usw/state/c01-current-verify/Verify.md` | `42894649f69a7347af761f9026a121f1a026be1a8b45ee90f44bc8275ebd6823` |
| `.usw/state/c01-current-verify/checks.json` | `3bfda337f21941c6308c3f6569cae80c5f19bd9497969ee0deef61ef7d878577` |
| `.usw/state/c01-current-verify/current-readback.json` | `fd98ba696a2aac22a7a7a3a8f0e1eb0c90e00eeb79a08abf58ba482e413f04f5` |
| `.usw/state/c01-current-verify/diff-check.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/diff-check.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/index.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/index.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/input-readback.json` | `e2c2f51d05e040f74ff480fc545c48c02ea4bc63f65e32c747cf2eef5e3fef5f` |
| `.usw/state/c01-current-verify/instructions.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/instructions.stdout` | `37d39283465a40621ea27c2652a191cd327ae9b167ee96fddbf126b13edf4c14` |
| `.usw/state/c01-current-verify/list.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/list.stdout` | `949ef9f1e4bb6cdfd354f960871409d39f1c093afbaedcd47e3408d78b3d033c` |
| `.usw/state/c01-current-verify/status.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/status.stdout` | `6673caefa383b5596f91d9e50f600f8c2380670fcddb694693b502ee0195ebca` |
| `.usw/state/c01-current-verify/strict-final-all.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/strict-final-all.stdout` | `ffb55eb9e50ca73852184b09f727274ec76a170924bf0609c7d93369bcbbe373` |
| `.usw/state/c01-current-verify/strict-scoped.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/strict-scoped.stdout` | `ba22d4f4cf8a89a2c57638252bba2f2ee5c290925baff7c89123f2b9934a4ad3` |
| `.usw/state/c01-current-verify/verification-readback-attempts.json` | `0ad72b6ed89e9635a9070189daed76f0f03a246066c0354da354a2e18134a6da` |
| `.usw/state/c01-current-verify/version.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.usw/state/c01-current-verify/version.stdout` | `cb1d9a30bc4ab8a397f39b7d786bb82aca0b816077eefc35d7c822017d75f6a5` |
| `.usw/state/controller/2026-11-30/c01-apply/closure/Outcome.md` | `513cfa38df2a936f1d57bfa4a938bf6773c3f2b852f35934e746c64293536345` |
| `.usw/state/controller/2026-11-30/c01-apply/closure/readback.log` | `c9f74c905f644d33dfebf092ab3987c63a0aa6dd6c2580776627e6b07bbc6662` |
| `.usw/state/controller/2026-11-30/c01-apply/development/Outcome.md` | `51b1eca09d7023d9442f878bddf6adefd22056f17571f51d28f1a0254c6fc586` |
| `.usw/state/controller/2026-11-30/c01-apply/development/distinct-all.json` | `169f1f1e8cccf083d8ee775116f809e6f14397bfef76c470bb09c4883967bd2c` |
| `.usw/state/controller/2026-11-30/c01-apply/development/forced-overlap.json` | `82c25501e4d62062a21a2ac319b728c9b917155fd7ee8d997bb489ef77233166` |
| `.usw/state/controller/2026-11-30/c01-apply/development/green.log` | `5dcdcaf4b1c5c5899dd5d31bb85bfdc7424005620ce0bef12fc3bc46b2b9e54f` |
| `.usw/state/controller/2026-11-30/c01-apply/development/qwen-claude.json` | `b9c4fde9a956cd8989218886e7fd3792165f04bed0d3b3fe1fec7369d30cb9d6` |
| `.usw/state/controller/2026-11-30/c01-apply/development/qwen-codex.json` | `57fa02f839da96121860da67988a1841b530f2c91d35811fe4f997c17ec5ba43` |
| `.usw/state/controller/2026-11-30/c01-apply/development/red.log` | `35a6aa5795ddd1e57cf886090844f8f01c26f257c489c2f4e56ff4d600b01e43` |
| `.usw/state/controller/2026-11-30/c01-apply/development/unselected-claude.json` | `3336a38ba25084e483afedd44a1713a3dac757abd8385c1d6da13297d9373ced` |
| `.usw/state/controller/2026-11-30/c01-apply/final-current-input.json` | `e2c2f51d05e040f74ff480fc545c48c02ea4bc63f65e32c747cf2eef5e3fef5f` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-critic/Outcome.md` | `767bbf4d888425121ab3fa7bba5ff2e7234d1a20fbbe686dd051275c87ad630e` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/Outcome.md` | `73a683cbed9a710fc5c54fbe5caccdec1a8737616df182f7255b8231d6a705fe` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/full.log` | `cf6b9a94bb08721f4e70a664dea10918d78abc4faf05a3284d4a6c0ebe4af524` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/green.log` | `e21e783f35d7d670e1b52e7e5da844d9311cfa070f750d247c8bca162f948e50` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/installer.log` | `a2653a4dd13d2c22a45226b43777f7fd272cdc032a825d6748a8c793528f8369` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/p2.diff` | `9c048729bf91eda19dd004c6722d2ab58b490bd50be5beb65edc2802db286395` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/red.log` | `ad5eac67c58de7a19470611c8b2742f7917543b0775ea91d2cfa104bc37b6c92` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-development/source-after.manifest` | `88f8126c2b075bb7d2539745ac6e0e9a5241df3f937d09e5d0148d079975ba8c` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/Outcome.md` | `d3ffc6b0a6606b0f330b91b79373052eda864197c0a027101630f35f539a9e01` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/checks.json` | `1a7483c30c5612ef64e32f895e59c8bfc5f9471bbabefe3d6ddc73b383766bfd` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/fresh/p2-dash-c.json` | `b05f562c8cd706b07fb06b3e7a2f27564dbb83a2857743911d11db5a47cddd02` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/fresh/p2-dash-t.json` | `0f4e92f5ebf7fb824924273f0b86bf32cbced300bd3ccc42ac40f89d3a13026b` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/fresh/p2-default-c.json` | `104dfbfe1e2e5571e21c5b2643c173e128004ec94883c101eb8664c4506c3831` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/fresh/p2-default-t.json` | `debe10bc18ce827f68e98b1345aca2a991336d73d60e536666ef099b44e716e0` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/mode-target-readback.json` | `b6d291792db6644c74d5645b72e5bde16e3f43c55216bcbf84f05c069d548868` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/targeted.stderr` | `f19985dc863fc69a660a2494af86dd8b15001fe6600cd2f1934b16762734700f` |
| `.usw/state/controller/2026-11-30/c01-apply/p2-testing/terminal-readback.json` | `748e656bf20a58f706beb2845dae331cbf61f61b815f94a594fa1dc835867b56` |
| `.usw/state/controller/2026-11-30/c01-apply/testing/Outcome.md` | `0f4012e32665bddd329a044ff31ad6d06d38e22ea470653e96d6ffb9e469f70a` |
| `.usw/state/controller/2026-11-30/c01-apply/testing/installer.log` | `735907038d782c9ea2e4794e34e644a703ec426d5680b8296737b5920616739e` |
| `.usw/state/controller/2026-11-30/c01-apply/testing/layout.log` | `0934500b8c70f0ea325e4c335c0345bc280c146e3c70583b6162d96cd2f65bbc` |
| `.usw/state/controller/2026-11-30/c01-apply/testing/modes.log` | `2d8fbeaed5cf4ef11b31bed2d30b380597a47051ed73b53439630302682e08ec` |
| `.usw/state/controller/2026-11-30/c01-apply/testing/report.md` | `fdbbd277518986439a9791674f778e2ee15df08c3e2c96432d592d254a3359a3` |
| `install.sh` | `e9d9ede97434e01e4d3bf8f05c8d5bfd2f721b25d56ad3fc0b801305fe7f66ff` |
| `openspec/changes/reject-overlapping-install-targets/.openspec.yaml` | `8b9ca21166cdd3c46632a2940df3f168401ed9ca6c4739046c69727cb80aad68` |
| `openspec/changes/reject-overlapping-install-targets/design.md` | `043b2517cf1a2d8942f70086e158da3446e3962e361931d5ea24418f45648599` |
| `openspec/changes/reject-overlapping-install-targets/proposal.md` | `daf00654a66e12cf70df6ec4418c8f3316798b205a95665d8c590727acdc81e9` |
| `openspec/changes/reject-overlapping-install-targets/specs/component-installation/spec.md` | `46ba455b1c4012aa9d0a8db09bc4cc317c2d6332b4ea58374e60303f3af8cd84` |
| `openspec/changes/reject-overlapping-install-targets/tasks.md` | `fcfff2e9dca58f7e811090232e366ed4b0add5c5ace3325323abb0dd099bb0b1` |
| `openspec/specs/component-installation/spec.md` | `bf9eb15b741683f3c95b4d3899dd58c5a801b6a96cc8bd1e971c0c7ef7b8313f` |
| `openspec/specs/execution-artifacts/spec.md` | `71ee0690855a49e7c1f48b3d246827854112c42afe63cbfae135d34165189f8f` |
| `openspec/specs/work-delivery-flows/spec.md` | `d81d51afe5c290f077a9c0201de0307e626883c6addd2c00e615f70447d1265e` |
| `tests/test_install.py` | `f02233803bdd160040d47c82de9927d4b16b6fff09b6288ad0691a59f1f6f945` |
| `tests/test_package_layout.py` | `8905ca5705c6833450c808f447877f102d32a7f706d271aeca0d5ff804c14ddd` |
| `usw/backlog/AUD-F16.md` | `9a35c78d03d20c1a86084c6bbf41ac554327b1483777943bb04ee84c5fff5238` |
