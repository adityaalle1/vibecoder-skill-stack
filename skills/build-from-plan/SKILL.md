---
name: build-from-plan
description: >-
  Execute a build phase from a locked plan with plan fidelity: read the whole
  plan before editing, post a Phase Contract, verify entry-gate assumptions
  empirically before writing feature code, batch human questions instead of
  stopping repeatedly, and end with a mandatory Deviation Report. Use whenever
  a session starts from a plan document (PLAN.md, PLAN-v<N>.md, BUILD-BRIEF*,
  a spec marked locked or source-of-truth); whenever the user says "implement
  phase X", "start building", "execute the plan", "continue the build", or
  references plan section numbers; and whenever the repo contains a locked plan
  that covers the requested work even if the user did not mention it. Do not
  use for exploratory or unplanned work.
---

# Building from a Locked Plan

A **locked plan** is a plan document whose open questions have all been
answered by the human and folded in as decisions — the product of a planning
pass the human already paid for and signed off on (the `deep-planning` skill
produces these). Your job in a build session is **fidelity plus honesty**:
build what the plan says, verify what the plan told you to verify, and make
every divergence visible. You are not the plan's editor.

## Hard rules (non-negotiable)

1. **Locked decisions are not revisitable.** If a decision is recorded as
   locked (including cuts — features the human removed, even against advice),
   build it as written. Do not re-litigate, do not "improve" it, do not
   quietly restore a cut feature. If you believe a locked decision is wrong,
   record your reasoning in the Deviation Report under "disagreements" and
   build it anyway.
2. **Safety exception — the only one.** If building a locked decision would,
   on evidence discovered this session, cause data loss, security exposure, or
   corruption the plan did not anticipate: STOP, report the evidence, propose
   options, and wait. Do not build a silent workaround and do not build the
   dangerous thing.
3. **Deviations are reported, never silent.** Any difference between what the
   plan says and what you built — API substitution, data-shape change, scope
   skipped or added, different default, architecture substitution — goes in the
   Deviation Report. Silent deviation is the worst failure mode this skill
   exists to prevent.
4. **Never report a phase complete without running its exit gate.** Paste the
   actual verification output. If the gate fails, say so verbatim; do not
   soften ("mostly working") or omit.
5. **Invariants marked non-negotiable in the plan are hard rules**, not
   suggestions. Re-read them before every commit that touches their area.

## Procedure

### Step 1 — Read the whole plan, then post the Phase Contract

Read the **entire** plan document (not just your phase) plus any bug-fix
register and prior deviation reports, before your first edit. Then post a
**Phase Contract** to the user — this is the checkpoint that catches scope
misunderstandings before they cost a session:

```
PHASE CONTRACT — <phase id>
In scope:            <numbered items quoted/paraphrased from the plan>
Out of scope:        <the plan's explicit exclusions + adjacent items you will NOT touch>
Locked decisions in force here: <list, with plan section numbers>
Non-negotiable invariants:      <list>
Entry gate (verify first):      <facts F<n>... from the plan>
Exit gate (proves done):        <the plan's verification for this phase>
```

Rule: every field is filled from the plan document. A field you cannot fill
from the plan is a question for the human, not a guess.

### Step 2 — Run the entry gate BEFORE feature code

Empirically verify the phase's load-bearing assumptions on the live target
first (use the `verify-first` skill for the probe procedure, or dispatch the
`verification-runner` agent if it is installed). Record results in
VERIFICATION.md.

**Stop condition:** if an entry-gate fact is REFUTED and its falsity
invalidates the phase's design (not just a line of code): STOP building. Post
(a) what failed with raw evidence, (b) what parts of the plan it invalidates,
(c) 2–3 options with a recommendation. Wait for the human. **Do not redesign
around the failure and keep building** — that converts a locked plan into an
unreviewed one.

If the refuted fact only invalidates a local detail, fix the detail, log it as
a deviation, and continue.

### Step 3 — Build, keeping two running lists

Maintain from the first edit:

- **Deviations list** — append at the moment you diverge, not from memory at
  the end.
- **Questions list** — anything needing human input that does not block you.

Stop mid-phase only when genuinely blocked (an answer changes what you build
next). Otherwise batch: present all accumulated questions at the next natural
checkpoint or session end, in the deep-planning open-questions format
(question / context / options / recommendation).

### Step 4 — Run the exit gate

Execute the phase's verification exactly as written. Paste real output —
command results, observed behavior, screenshots where relevant. "Should work"
is not an exit-gate result.

### Step 5 — Deviation Report (mandatory, even when empty)

End every build session with:

```
DEVIATION REPORT — <phase id>, <date>
| # | Plan said | What was built | Why | Class |
```

Class is one of: `forced-by-reality` (an entry/exit gate fact refuted the
plan's assumption), `bug-in-plan` (the plan was internally inconsistent),
`judgment-call` (the plan was silent and you chose — these are the ones to
scrutinize). Follow with a **Disagreements** subsection for locked decisions
you built faithfully but believe are wrong, if any.

"No deviations" is a valid report only if you re-scanned your diff against the
Phase Contract and confirmed it — state that you did.

## What counts as a deviation (do not rationalize these away)

- A different API/method than the plan names, even if equivalent.
- A different data shape, storage key, or schema field.
- Any scope item skipped, deferred, or added.
- Different defaults or thresholds than specified.
- Architecture substitution — e.g., the plan specifies shelling out to an
  external binary for audio decoding and you use the runtime's built-in audio
  API instead. That may be a genuinely better call; it is still a deviation
  and the human decides whether it stands.
