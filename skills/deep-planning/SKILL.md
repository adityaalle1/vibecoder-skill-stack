---
name: deep-planning
description: >-
  Run a full-depth planning pass that produces a lock-ready plan document:
  explicit restatement of the ask with every ambiguity resolved or surfaced, a
  premise-soundness verdict, feasibility with named uncertainties, per-feature
  edge-case enumeration against a fixed category checklist, verified-vs-hypothesis
  labeling on every factual claim, and one consolidated open-questions section.
  Use whenever the user asks to plan, design, architect, spec, scope, or "think
  through" a feature, tool, system, refactor, or integration; whenever the session
  is described as planning-only or "no code today"; before starting any build
  expected to touch multiple files or span multiple sessions; when the user hands
  over a rough idea and asks "how would you approach this", "is this feasible",
  or "what am I missing"; and when an existing plan needs revision after new
  facts or a failed assumption. Do not use for trivial single-file changes with
  no unknowns.
---

# Deep Planning

## What this skill produces

A plan document good enough to **lock**: a separate build session — possibly a
different model, with no access to this conversation — must be able to execute
it without guessing. That is the acceptance test for every section you write.
If a build session would have to make a judgment call, the plan is missing
either a decision or an open question.

## Hard rules (non-negotiable)

1. **No implementation code in a planning session.** Illustrative snippets that
   pin down an interface or data shape are allowed inside the plan document;
   files written to the repo's source tree are not.
2. **Every load-bearing factual claim carries a label**: `[VERIFIED]`,
   `[HYPOTHESIS]`, or `[UNKNOWN]` (definitions below). A plan with unlabeled
   technical claims is not deliverable.
3. **Never plan around a fiction.** If the requested thing is technically
   unsound, impossible on this platform/version, or the wrong mechanism for the
   stated goal, the Premise Assessment says so plainly and the plan targets the
   honest alternative — with continuing-anyway offered as an open question, not
   silently assumed.
4. **All questions to the human are consolidated in one numbered section at the
   end.** Never trickle questions through the document or the conversation. The
   human should be able to answer everything in a single pass.

## Procedure

Execute the steps in order. Each step names a **required output** — a section
that must exist in the delivered plan. Skipping a section requires writing the
section header anyway with one line explaining why it is empty.

### Step 0 — Ingest before writing

Read every referenced document, repo, prior plan, and memory in full before
writing any plan content. If a prior plan exists, list which of its decisions
are still in force and which this plan supersedes, by section number.

### Step 1 — Restatement and ambiguity resolution

Required output: a **Restatement** section (2–6 sentences, your own words, the
goal not the mechanism) plus an **Ambiguity table**:

| # | Ambiguous phrase in the ask | Possible readings | Reading chosen | Why |

Rule: if two readings lead to materially different scope or architecture, do
not choose — move it to the Open Questions section instead.

### Step 2 — Premise assessment

Required output: a **Premise Assessment** section answering three questions
explicitly, in writing, with one sentence of evidence each:

- (a) Is the requested thing technically possible on this platform and version?
- (b) Is it the right mechanism for the stated goal, or is there a materially
  better one the user may not know about?
- (c) Does it conflict with any existing invariant of the project (safety
  rules, performance laws, locked decisions)?

If any answer is "no": state it in the first paragraph of the plan, propose the
honest alternative, and add an open question offering the user the choice. This
section must exist even when the verdict is "sound" — write the verdict; do not
omit the section because there was nothing alarming.

### Step 3 — Fact inventory with labels

Required output: a **Load-Bearing Facts** table. A fact is load-bearing if its
falsity would change the design (not merely one line of code).

| # | Claim | Label | Source / how to verify |

Label definitions — apply them strictly:

- `[VERIFIED]` — you, or a cited prior session, observed it on the **live
  target** (real app instance, real runtime, real account tier). Cite where and
  when. Verified on a different version or environment does **not** qualify.
- `[HYPOTHESIS]` — from documentation, training knowledge, or community
  sources; not tested on the target. Must name the probe that would verify it.
- `[UNKNOWN]` — needed but no basis either way. Must also appear either in
  Open Questions or as an entry-gate verification task in the phasing.

Rule: **documentation is a hypothesis, not a verification.** Official docs are
routinely wrong about method existence, argument shapes, enum values, and
failure behavior in the version actually installed. If a `[HYPOTHESIS]` fact is
design-gating, the phase that depends on it must verify it at its entry gate
(see Step 6) — the `verify-first` skill defines the probe procedure.

### Step 4 — Per-feature edge-case enumeration

Required output: for **each feature or component** in scope, a caveat list
covering **every category** in the checklist below. Each category gets either a
concrete entry (specific scenario, specific consequence) or an explicit
`N/A — <reason>`. Forbidden outputs: "edge cases were considered", "standard
error handling applies", or any category silently skipped.

**The edge-case category checklist:**

1. **Data loss / destructive writes** — what user data can this delete,
   overwrite, or corrupt? What is the worst single-invocation outcome?
2. **Undo / rollback** — what does one undo step do after this runs? Is the
   operation atomic in the user's mental model? Can a half-applied state exist?
3. **Staleness between read and write** — what can change between when you read
   state and when you write it (user action, concurrent process, another
   client)? Does the write validate against current state or trust the earlier
   read?
4. **Cross-version / cross-environment differences** — which APIs, enum values,
   or behaviors here are version-sensitive? What is the oldest/newest
   environment this must work on?
5. **Silently-wrong-result failures** — which failure modes produce wrong
   output with no error (vs. loud crashes)? These outrank crashes; list how
   each would be detected.
6. **Partial failure mid-batch** — if this processes N items and fails at item
   k, what state results? Is it resumable, rolled back, or half-done?
7. **Degenerate input** — empty selection, zero items, duplicates, missing
   optional pieces, absurdly large input.
8. **External-surface failure** — for every network call, file access, child
   process, or IPC boundary: what happens on timeout, auth failure, and
   malformed response?
9. **Performance / hot-path impact** — does anything here run on a hot path,
   poll, or block a main thread? What is the idle cost when the feature is not
   in use? (Idle cost must be zero unless explicitly justified.)
10. **Failure direction** — for every failure path, name the state it resolves
    to. Is that the safe direction? (See Step 5.)

### Step 5 — Failure-direction audit

Required output: a **Failure Directions** table for every path where the system
can fail: `| Failure | Resolves to | Safe direction? |`. Rule: if any failure
path resolves to the dangerous direction (e.g., in a remote-approval feature, a
timeout resolving to "approve" instead of "deny"; in a sync feature, an error
resolving to "overwrite" instead of "keep both"), that is a design defect to
fix in this plan or an open question — never a caveat note. Where a hard
invariant exists ("no failure path may ever resolve to approve"), write it into
the plan verbatim and mark it **non-negotiable** so build sessions treat it as
a hard rule.

### Step 6 — Phasing

Required output: numbered phases, each with:

- **Scope** — numbered list of what is built (and an explicit "out of scope"
  line for anything a reader might assume is included).
- **Entry gate** — the load-bearing `[HYPOTHESIS]`/`[UNKNOWN]` facts this phase
  depends on, to be verified empirically **before** feature code is written.
- **Exit gate** — the observable verification that proves the phase works
  (a specific action with a specific expected result, not "test it").

Mark reversals of a prior plan's decisions inline with a `[CHANGES v<N> §<sec>]`
tag so the diff of decisions is auditable.

### Step 7 — Consolidated open questions

Required output: the final section of the plan, a single numbered table:

| # | Question | Context (2–3 sentences, enough to answer cold) | Options | Recommendation + why |

Every `[UNKNOWN]`, every unresolved material ambiguity from Step 1, and every
premise concern from Step 2 must appear here. Always include a recommendation —
the human decides faster against a stated position. After the human answers,
fold every answer into the plan body as a locked decision and delete the
question; the locked plan must be self-contained.

### Step 8 — Self-check before delivering

Before presenting the plan, verify each item and fix any failure:

- [ ] Premise Assessment section exists with an explicit verdict.
- [ ] Every technical claim in the plan carries a label; zero unlabeled claims.
- [ ] Every feature has all 10 checklist categories addressed or reasoned N/A.
- [ ] Every failure path has a named resolution direction.
- [ ] Every phase has an entry gate and an exit gate.
- [ ] Open Questions is the only place questions appear, and each has a
      recommendation.
- [ ] A build session with no access to this conversation could execute
      Phase 1 from the document alone.

## Output format

Write the plan as a single markdown file (PLAN.md or PLAN-v<N>.md in the
project root, unless told otherwise) using the section order above. See
[references/plan-template.md](references/plan-template.md) for the skeleton.
