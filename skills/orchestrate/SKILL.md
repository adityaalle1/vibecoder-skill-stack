---
name: orchestrate
description: >-
  Coordinate multiple stack disciplines on one task: classify each involved
  skill/agent as ambient, sequenced, or parallel; run find→fix→check
  pipelines with structured handoffs (QA finding → minimal fix → security
  check → re-verify); dispatch genuinely independent checks as parallel
  subagents; and enforce stop conditions so loops always terminate. Use
  whenever the user asks for several disciplines at once ("test it, fix what
  you find, and security-check the fixes", "run X while Y", "keep going until
  it's clean"), whenever qa-sweep runs in fix mode alongside security
  review, and whenever two or more stack skills are active on the same task
  with outputs feeding each other. Do not use for single-discipline tasks —
  one skill needs no orchestration.
---

# Orchestrate

Multiple skills *can* be active at once — descriptions are always in
context, and each invoked skill's instructions persist for the session. What
the platform does not supply is coordination: who produces what, who
consumes it, in what order, and when to stop. This skill supplies exactly
that, reusing the stack's existing output contracts instead of inventing new
ones.

One physics fact governs everything here: **the main session is a single
actor.** Two disciplines "running at once" in the main session is
interleaving. True parallelism means subagents dispatched together — and a
causal chain (the check must see the fix, the fix must see the finding) is a
pipeline no matter how much it gets described as "simultaneous".

## Step 1 — Post the orchestration plan (required output)

Before any pipeline work, classify every involved discipline and post:

```
ORCHESTRATION — <task>
Ambient:  <disciplines governing every action; no handoffs needed>
Pipeline: <stage → stage → stage, named by skill/agent>
Parallel: <subagent dispatches with no data dependency this round, or "none">
Stop conditions: <per-finding and per-pipeline bounds from Step 4>
```

Classification rules:

- **AMBIENT** — applies to every action, produces no handoff artifact:
  `minimal-first` (governs *how* all code in the run is written, including
  fixes), `explain-changes`, the security write gate (a hook; always on if
  wired). Confirm these are active; they need no sequencing.
- **SEQUENCED** — one discipline's required output is another's input.
  Always a pipeline (Step 2).
- **PARALLEL** — read-only, no shared mutable target, and neither output
  feeds the other *this round*. Dispatch these subagents **in one message**.
  Legitimate examples: `security-reviewer` over the pre-existing codebase
  while the main session runs a `qa-sweep` charter; `verification-runner`
  probing entry-gate facts while `caveat-hunter` pre-mortems the next
  phase's design. Never parallelize a writer with a reader of the same
  files.

## Step 2 — The find→fix→check pipeline (canonical loop)

Stage contracts reuse the stack's existing formats — a stage that emits
anything else is defective.

**FIND** — `qa-sweep` (report mode). Output: the coverage table plus QA-NNN
finding blocks. A finding enters the pipeline only if it passes qa-sweep's
self-containment test (reproducible from its own text).

**FIX** — `minimal-first` discipline, one finding at a time, severity order.
Input: one QA-NNN block. Output, appended per fix:

```
FIX — QA-<NNN>
Root cause: <what was actually wrong — one line, not the symptom>
Change: <files touched + one-line diff summary> (commit <hash>)
Ladder rung: <n>   Cost: +<loc>/−<loc>
Detection preserved: <the specific test/check/log that would catch this
finding if it regressed — see the guardrail; "n/a" is not a value>
```

**CHECK** — `security-reviewer` agent. Input: the fix commit(s), the FIX
note, and the original QA-NNN block. Output: its standard SECURITY REVIEW
contract, which must rule on finding-suppression (its checklist requires
this). Then:

- `CLEAR` → re-run the finding's own repro steps on the running target
  (qa-sweep fix-mode rule). Passes → finding CLOSED. Fails → the fix
  attempt counter increments and FIX runs again.
- `FINDINGS` → each security finding becomes a new pipeline item with its
  own ID, entering at FIX.

Batching: CHECK may cover a batch of small same-area fixes in one dispatch
(cheaper), but every QA-NNN in the batch still gets an individual verdict
line — no batch-level "all clear".

## Step 3 — The simplest-CORRECT-fix guardrail (non-negotiable)

A finding is resolved when its **cause is corrected and its detection still
works**. It is never resolved by making it undetectable. Banned resolutions —
each one is a new defect, not a fix:

- swallowing or blanket-catching the exception that surfaced it;
- deleting, disabling, or skipping the failing test or check;
- narrowing input validation so the triggering input is rejected earlier
  for an unrelated reason;
- suppressing the log/warning/error channel that exposed it;
- special-casing the exact repro input while the general case stays broken.

If the cheapest *genuine* fix is large or architectural, that is a question
for the human (batch it per build-from-plan), not a license to hide the
symptom. Enforcement is triple-layered: `minimal-first`'s ladder has no
"hide it" rung (its hard rules say so), the FIX note's "Detection preserved"
field must name the surviving check, and `security-reviewer` explicitly
hunts suppression at CHECK.

## Step 4 — Stop conditions (non-negotiable)

- **Per finding:** 3 fix attempts (qa-sweep's rule), then PARK it — status
  OPEN, attempts listed. Move on.
- **Per pipeline:** if CHECK produces findings on the *same code region*
  twice in a row, stop the loop and report — a fix↔finding oscillation
  means the design is wrong, which is `deep-planner`'s job, not lap three's.
- **End state:** the pipeline ends when every item is CLOSED or PARKED.
  Final output: qa-sweep's FIX PASS table extended with a security-verdict
  column, plus the parked list. Never keep looping past these bounds "to
  finish the job" — the bounds are the job.
