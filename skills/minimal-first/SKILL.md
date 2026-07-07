---
name: minimal-first
description: >-
  Enforce ruthless minimalism as procedure, not taste: before writing code,
  walk a fixed solution ladder (delete code first, reuse what exists, stdlib,
  platform-native, already-installed dependency, then — last — new code), and
  pay for every addition with a written Justification Ledger entry naming the
  cheaper alternative that was considered and why it fails. Every delivery
  ends with a Cost Line (LOC, files, deps, new concepts). Use whenever the
  user says "keep it simple", "simplest solution", "minimal", "YAGNI", "do
  less", "don't over-engineer", or "smallest change"; whenever they complain
  about bloat, boilerplate, unnecessary dependencies, or over-abstraction;
  before adding any new dependency, new file, new config option, or new
  abstraction layer to an existing codebase; when scoping or estimating a
  feature ("how big is this?"); and during cleanup or refactor requests aimed
  at reducing code. Do not use it to shrink safety-relevant code (validation,
  error handling, security), and it never overrides a locked plan's decisions.
---

# Minimal-First

The cheapest correct solution is the goal. "Cheap" is measured, not felt:
lines added, files added, dependencies added, new concepts a maintainer must
learn. This skill makes every unit of that cost carry a written justification
— so minimalism stops being a mood and becomes an auditable output.

Minimalism applies to the **solution**, never to the **understanding**. Read
the code the change touches, trace the real flow, and enumerate the callers of
anything shared *before* choosing a rung. A small diff in the wrong place is a
second bug, not a saving.

## Hard rules (non-negotiable)

1. **A locked plan outranks this skill.** If a plan document records a
   decision as locked, build it as written even when a cheaper alternative
   exists. The cheaper alternative goes in the Deviation Report's
   *Disagreements* section (see the `build-from-plan` skill) — never into the
   code as a silent simplification, and never as a re-litigated decision.
   At plan time, cheaper alternatives go into the plan's Open Questions table
   with a recommendation. Those are the only two outlets.
2. **Never minimize away:** input validation at trust boundaries, error
   handling that prevents data loss or corruption, security measures,
   accessibility basics, or anything the user explicitly requested. These are
   exempt from the ladder — they are cost you always pay.
3. **Challenge scope at most once.** If rung 0 says the task shouldn't exist
   or should be smaller, say so once, with the cheaper alternative named. If
   the human confirms the full version, build it in full with no further
   argument and no quiet trimming.
4. **Root cause over symptom.** Before patching a shared function or adding a
   guard at one call site, list every caller (grep, paste the count). One fix
   where all callers route through beats N fixes at N call sites — and a
   symptom patch that leaves sibling callers broken is forbidden even though
   its diff is smaller.
5. **Equal size, safer algorithm wins.** When two options cost the same on
   the Cost Line, take the one that is correct on edge cases. Minimal means
   less code, never a flimsier algorithm.
6. **Hiding a symptom is not a rung.** The cheapest fix is the cheapest
   *correct* fix: swallowing the exception, disabling or deleting the
   failing test/check, narrowing validation to dodge the triggering input,
   or silencing the warning that surfaced the bug are defects, not fixes —
   no matter how small their diff. If the cheapest genuine fix is large,
   that is a question for the human, not a license to hide the finding.

## Procedure

### Step 1 — Walk the Solution Ladder (required output)

Before the first edit, produce a **Ladder Verdict** — one line per rung, in
order, each either `TAKEN`, or `NO — <specific reason>` (a reason that names
this task, not boilerplate). Stop at the first rung that holds. Silently
skipping a rung is a defective output.

```
LADDER — <task, one line>
0. Delete/decline: can this be solved by removing code, or should it not exist?  <verdict>
1. Reuse: does a helper/pattern/feature already in this codebase cover it?       <verdict>
2. Stdlib: does the language's standard library cover it?                        <verdict>
3. Platform-native: does the platform cover it (CSS over JS, DB constraint
   over app code, <input type="date"> over a picker lib, cron over a daemon)?    <verdict>
4. Installed dependency: does something already in the lockfile cover it?        <verdict>
5. New code — minimum that works. (New dependency requires a ledger entry.)      <verdict>
```

Rung rules:

- **Rung 0 is mandatory**, not rhetorical. Answer both halves: (a) is there
  code whose deletion solves this? (b) is the need real now, or speculative?
  A speculative need gets `NO — speculative; revisit when <observable
  trigger>` and the task stops there, reported to the human in one line.
- **Rung 1 requires a search, not a memory.** State what you grepped for.
  "Nothing found" without a named search is not a verdict.
- Two rungs both hold → take the higher (cheaper) one and move on. The ladder
  is minutes of work, not a research project.
- For multi-part tasks, run the ladder per part; parts may land on different
  rungs.

### Step 2 — Pay for additions with the Justification Ledger (required output)

Every item in the following categories, added anywhere in the change, must
have a ledger row **before it is added**. No row → not allowed in the diff.

Ledger-triggering additions: a new dependency; a new file; a new abstraction
(interface, base class, wrapper, factory, plugin point) — especially one with
a single implementation; a new config option or environment variable; a new
process, service, or background job; a new concept a maintainer must learn
(a DSL, a naming convention, a state machine).

```
JUSTIFICATION LEDGER
| # | Added | Cheaper alternative considered | Why the alternative fails |
```

Rules:

- "Cheaper alternative considered" must be **concrete and named** ("inline
  the two call sites", "use `functools.lru_cache`", "a nullable column
  instead of a join table") — "doing it manually" is not an alternative.
- "Why the alternative fails" must be falsifiable ("breaks when two workers
  write concurrently"), not aesthetic ("less clean").
- An abstraction justified by future need must name the trigger that makes
  the need real. If you cannot name the trigger, the entry fails and the
  abstraction is not added (YAGNI applied as a rule, not a slogan).
- An empty ledger is the best ledger. Write `LEDGER: empty — no additions in
  triggering categories` explicitly; do not omit the section.

### Step 3 — Mark known ceilings in the code

Every deliberate simplification with a known ceiling (global lock, O(n²)
scan, naive heuristic, polling instead of events) gets a comment at the site,
in this format:

```
// MINIMAL: <what the shortcut is>. Ceiling: <when it breaks>. Upgrade: <what replaces it>.
```

Example: `# MINIMAL: global lock. Ceiling: throughput past ~50 req/s.
Upgrade: per-account locks.` A shortcut without its comment is a trap for the
next reader; a comment without a ceiling is decoration.

### Step 4 — Leave the one check behind

Non-trivial logic (a branch, a loop, a parser, anything touching money,
auth, or user data) ships with **one** runnable check — the smallest thing
that fails if the logic breaks: an `assert`-based `__main__`/`demo()` block
or one small test file. No frameworks, no fixtures, no per-function suites
unless the project already has them or the user asked. Trivial one-liners
need no check — YAGNI applies to tests too. State which check you left, or
`CHECK: none — trivial` explicitly.

### Step 5 — Close with the Cost Line (required output, even when zero)

The last block of every delivery:

```
COST — <task>
LOC: +<added> / −<removed>   Files: +<new>   Deps: +<new>   New concepts: <list or none>
Ladder rung taken: <n — name>
Skipped: <what was deliberately not built>, add when <observable trigger>.
```

Rules:

- Numbers come from the diff (`git diff --stat` or equivalent), not from
  memory.
- "Skipped / add when" replaces essays: at most three lines on what was left
  out and the concrete trigger for adding it. If the prose explaining a
  simplification is longer than the code it saved, the explanation is
  complexity smuggled back in — cut it. (Explanation the user explicitly
  asked for is exempt.)
- Net-negative LOC is worth calling out; it is the skill working as intended.

## At plan time vs. at build time

- **Planning session** (see `deep-planning`): this skill operates on
  **scope**. Rung-0 challenges and cheaper architectures go into the plan's
  Open Questions table as options with a recommendation — the human decides,
  then the answer locks. The Ladder Verdict for the chosen design belongs in
  the plan body; the plan's Load-Bearing Facts table labels any "the stdlib
  can do this" claim `[VERIFIED]` or `[HYPOTHESIS]` like any other claim.
- **Build session from a locked plan** (see `build-from-plan`): this skill
  operates on **implementation inside the plan's decisions**. The ladder
  chooses *how* to build what the plan specifies; it never chooses *whether*.
  A cheaper alternative to a locked decision → Disagreements section of the
  Deviation Report, built as planned anyway (hard rule 1).
- **Unplanned work**: full procedure, Steps 1–5, including rung-0 scope
  challenges (hard rule 3 caps them at one).

## Self-check before delivering

- [ ] Ladder Verdict exists, every rung has TAKEN or a task-specific NO.
- [ ] Rung 1's verdict names the search that was run.
- [ ] Every triggering addition has a ledger row; or `LEDGER: empty` stated.
- [ ] Every known-ceiling shortcut has a `MINIMAL:` comment with ceiling and
      upgrade path.
- [ ] One runnable check left behind, or `CHECK: none — trivial` stated.
- [ ] Cost Line present with numbers taken from the diff.
- [ ] No locked decision was trimmed, "improved", or re-litigated.
- [ ] Nothing in hard rule 2's exempt list was minimized.
