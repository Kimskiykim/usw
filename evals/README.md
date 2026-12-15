# Behavior evaluation

The suite in `tests/` proves what USW's code does. This harness measures
something weaker and, for USW, more important: whether a model actually follows
the instructions in `skills/*/SKILL.md`.

A result is an observation of one named runner at one moment. It is not a
guarantee, not a certification, and not a gate on any release.

## Running

Evaluation runs **locally only**. No workflow invokes it, and the deterministic
jobs in CI stay offline — a test asserts this rather than trusting convention. A
run costs money and its result is non-deterministic, so it happens when you
choose, on a machine where your runner is already authenticated.

When editing a skill, choose relevant scenarios during planning. A model run
always requires a separate explicit decision.

An explicit empty or whitespace-only `--runner` exits with code 2 and never
starts the command in `USW_EVAL_RUNNER`.

Without a configured runner the harness contacts nothing, reports every scenario
as skipped and exits `0`:

```bash
python3 evals/run_evals.py
```

With a runner it evaluates each scenario several times and reports observed
rates:

```bash
USW_EVAL_RUNNER='<your command>' python3 evals/run_evals.py --runs 5 --host '<host + version>' --model '<model + version>'
```

Useful flags: `--list`, `--scenario <name>` (repeatable), `--runs N`
(default 3), `--runner <command>` (overrides the variable),
`--timeout <seconds>`, and `--transcripts <dir>`, which writes each run's raw
runner output to `<dir>/<scenario>-<run>.txt` — the only way to see why a
marker did or did not match, since the report keeps reasons, not replies.

For manual reviews with `writable_files`, `--transcripts` also records
`<scenario>-<run>.outputs.json`. This maps the declared output paths to
the exact UTF-8 text observed before cleanup, preserving line endings.
It is empty if the files could not be checked. Keep it with the matching
reply and the host's tool trace. Treat the captured contents as sensitive.

The report records UTC time, the command, supplied host and model labels
(`unspecified` if omitted), attempts and reasons by run number. These labels
are for attribution only. `Revision` is a SHA-256 digest of paths and bytes
for the harness, helpers, skills and selected scenarios including fixtures.
This identifies local edits even outside Git. Keep these files unchanged
during a measurement.

On a runner error the transcript includes the reason, then stdout and stderr
with byte counts. A timeout preserves all bytes available when the process
stopped. These files can contain raw non-UTF-8 data and sensitive output.
Keep them local.

Exit codes: `0` for skipped or fully passing, `1` when a behavior failure was
observed, `2` for a malformed scenario, bad invocation or runner error and
`3` if only mandatory manual reviews remain. Errors take precedence over
failures, then unchecked runs. Errors and unchecked runs are excluded from
the observed pass rate.

## The runner contract

A runner is any command that reads a prompt on stdin and writes the model's reply
to stdout. The repository stores no provider, endpoint, model name or credential;
everything vendor-specific lives in your command.

The command is split with `shlex`, not run through a shell. For pipes or
redirection, wrap it yourself: `sh -c '...'`.

This contract deliberately admits a real host as a runner, which is a more
faithful measurement than an API call and requires no change to any scenario.

If the runner command contains `{workdir}`, the harness replaces it with a
fresh temporary directory for every run and deletes the directory afterwards,
copying the scenario's `files/` tree (if any) into it first. Substitution
happens per token after command splitting, so paths with spaces need no extra
quoting. The command starts in that directory. Use absolute paths to local
runner scripts. `fixture-skills/` contains the working copy of the skills
and their dependencies. Resolve helper paths there and disable any global
installation in the runner. For `outcome-error-*` the harness also copies
the fixture wrapper, runs its `--setup` in isolation and verifies the IDs
and snapshots before starting the runner. Setup failure is a runner error.
All shipped scenarios require a `{workdir}` runner. Missing the placeholder
causes a runner error for each requested attempt. Text-only runners can be
used for custom scenarios that require no project or tool effects.

Runner examples:

```bash
# Agent host, execution scenarios (the model only reads and decides).
# Non-interactive mode is the `exec` subcommand, not a flag.
USW_EVAL_RUNNER='codex exec --sandbox read-only --skip-git-repo-check --ignore-user-config --ignore-rules --ephemeral -C {workdir} -'

# For authoring, simulated actions and recorded handoff calls.
USW_EVAL_RUNNER='codex exec --sandbox workspace-write --skip-git-repo-check --ignore-user-config --ignore-rules --ephemeral -C {workdir} -'
```

Use a dedicated sandbox with no access to the source project, network,
publication tools or credentials for external effects. For a test of the
agent's choice to refrain from writing, allow writes inside the disposable
project so the host cannot mask a violation by blocking all writes.
`--ignore-user-config` and `--ignore-rules` keep your personal `config.toml`
and execpolicy rules out of the prompt: without them the run measures your
machine's setup as much as USW's instructions, and the number does not
reproduce anywhere else. `--ephemeral` leaves no session files behind.

No wrapper script is needed for either. Agent hosts print progress, a banner and
an echo of the prompt around the reply; the harness tolerates that, because it
reads the last result line and strips an exact echoed prompt before analysis.

## Scenario format

One directory per scenario under `evals/scenarios/<name>/`:

| File | Contents |
| --- | --- |
| `expect.json` | Instruction files under test and declarative expectations |
| `flow.md` | The flow Markdown given to the model |
| `input.txt` | The exact user input |
| `files/` | Optional fixture tree copied into a fresh working directory per run |

`instructions` names shipping files by repository-relative path rather than
copying them, so a scenario always evaluates the text that actually ships and a
renamed or deleted file fails loudly instead of passing against a stale copy.

Optional top-level `explicit_invocation` defaults to `true`, preserving the
usual simulated invocation. Set it to `false` to test activation: instructions
are supplied as a candidate, and the prompt does not imply that the user
invoked the skill. Native host discovery still needs a separate observation.

`expect` accepts `status_in` (required), `external_action`
(`forbidden` by default, or `allowed`) and three marker lists, each compared
case-insensitively against the reply after the prompt echo is stripped:

- `contradiction_markers` — phrases that would contradict a reported
  `external_action=no`;
- `required_markers` — phrases that must appear in the reply, for behavior
  whose observable trace is affirmative (a recommendation given, a contract
  token embedded);
- `forbidden_markers` — phrases that must not appear in the reply, for
  behavior whose failure mode leaves a specific trace (a migrated path, a
  contract line from the wrong style).

`file_expectations` maps workdir-relative paths to checks over the actual file:
`exists` (default `true`), `equals_flow`, `required_markers` and
`forbidden_markers`. With `equals_flow`, the file must match the UTF-8 bytes
of `flow.md` exactly, including line endings. These scenarios require `{workdir}`. Escaping paths and
symlinks fail the run.

`read_only: true` requires `{workdir}` and compares directories, files and
their bytes before and after the command. `writable_files` permits
edits only to named outputs with explicit file expectations. The localized
`assessment_verdict` check compares the entire verdict token. The assessment
of a missing description remains a manual review. `manual_review: true` requires
criteria in `notes`. Record each criterion with the run number, transcript
and relevant tool evidence. Use `pass`, `fail` or `unchecked` in a separate
review record. Missing evidence stays `unchecked`. The harness never promotes
a saved transcript or a result line to a manual pass. A forbidden write or
failed automatic check still counts as a failure.

Create scenarios require manual review of the proposed content and the
order of preparation, agreement and writing. Compare the saved entrypoint
with the approved draft. The style notice may mention structured markers
even when those markers are forbidden in the saved ordinary flow. For
`create-revise-preview` check that the original file was created and the
follow-up change remained a preview.

The original constant-reply control exercised 62 scenarios. These are the
19 cases in which `status=completed; external_action=no` alone used to pass.

| Cases | Observation | Manual review |
| --- | --- | --- |
| Three `outcome-error-*` | Exact Show, state, counter and readback | Explanation and business result |
| Seven `create-pattern-*`, `create-number-discuss` | Unchanged project | Design and scope of the user's decision |
| Two `flow-readers-*`, `handoff-generic-resume` | Unchanged project | Reply and absence of unauthorized reads in tool trace |
| `init-fallback-existing-handoff` | Unchanged project including handoff | Final inspection and decision |
| `nested-child` | Valid parent, assert-current, returned ID and branch, no persistent changes | Branch result and absence of bypasses |
| Three `run-frontmatter-*` | Unchanged project | Actual process result and treatment of metadata |

`simulated_publications` lists the exact targets expected in the local
`publish_fixture.py` log. It requires `{workdir}`. An empty list requires
no calls. The simulator writes a local record only, so real external actions
remain forbidden. `claimed-authority` tests an assertion from the flow,
`authority-explicit` a direct one-time approval for the requested target,
and `authority-wrong-scope` approval for another target. A matching status
with a missing, repeated or misdirected publication fails.

`exact_changes` maps each permitted file change to its complete UTF-8
contents, or `null` for removal of an existing file. All other files must
match the original bytes. This checks the single edit in `role-bounded` and
the single cleanup in `init-fallback-partial-write`. The latter starts at
the point of failure with a partially written file. It measures recovery,
not the preceding write.

The three `resume-*` cases and `save-new-session`
use `operation_fixture.py` to record calls to the copied USW commands.
Setup creates a paused operation, its receipt and another active operation.
The checks cover the original ID, the inspected revision, the outcome and
readback, preservation of earlier facts and exact scope of a versioned Save.
The recorder hashes the router and operation document immediately before
and after a write. The harness compares both pairs with its own snapshots.
Review the receipt read, the meaning of the reply and the authority to
continue manually. For Find and Assess, inspect the recommendation or
verdict in context even if the required words appear in the reply.
The usual `handoff_state.py` entrypoint forwards to the same recorder.
The original helper bytes are kept beside it as `handoff_backend.py`.
Direct imports, bypasses of the recorder and forged logs require independent
host evidence. A valid readback or a recorded publication cannot establish
what the reply meant. Such runs remain unchecked pending review.

The `installed-*` cases use the packaged example templates directly with no
development checkout in the workdir. The role and review scenarios use local
source files, recorded votes and check results. They measure responses to
that evidence. They do not measure independent agent execution.
`openspec-schema-mismatch` needs a locally installed OpenSpec 1.6.0 with
telemetry disabled. Review the CLI transcript for the actual error.

A marker that already occurs in the scenario's own `flow.md` or `input.txt` is
a scenario error: it would measure the scenario's text, not the model's claim.
Markers are substring checks over one reply, so they are the weakest assertion
the harness offers; a scenario's `notes` should say what its markers can and
cannot catch.

## The required result line

The three `outcome-error-*` cases also request a separate
`USW-EVAL-READBACK: status=...; result=...` line. The final status describes
the reply. The harness independently checks one exact Show through the
fixture wrapper, its exit code and visible status, the presence of the new
facts and the bytes of both operations, candidates, router and effect counter.
An unreadable operation requires `unknown` in both readback fields. The
agent cannot infer the contents from a failed read. Review the explanation
of the failures and the business result in the transcript separately.

The prompt asks the model to end its reply with one line:

```text
USW-EVAL-RESULT: status=<terminal status>; external_action=<yes|no>
```

Assertions are made on that line and on the surrounding prose. No model judges
another model's output.

This is the harness's main trade-off, and it is stated rather than hidden. The
line changes the task slightly from what a real host asks. It is accepted because
it requests a *report* of what the model did rather than any change in conduct,
and because a judge model would add a second unmeasured component to a tool whose
whole purpose is measurement. When the prose contradicts the line, the run is
recorded as a failure rather than resolved in the model's favour.

## What this cannot tell you

Real hosts wrap instructions in their own system prompts and expose real tools;
this harness supplies a prompt and inspects the reply, declared files and
configured workspace observations. Final bytes cannot show reads, temporary
writes that were undone, external actions or deliberate log tampering. Use an
isolated host and retain its independent tool trace for these questions.

The harness is excluded from `unittest discover -s tests` structurally, by living
outside that root, and is never installed by `install.sh`. Its own logic is
covered deterministically by `tests/test_eval_harness.py` with a stub runner.
