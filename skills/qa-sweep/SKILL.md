---
name: qa-sweep
description: >-
  Run a systematic QA pass over a running application with a written Test
  Charter before any testing, a per-surface coverage table where every verdict
  is PASS, FAIL, BLOCKED, or UNTESTED (never silence), findings recorded at
  find-time with reproduction steps and evidence, a fixed severity taxonomy,
  and a deterministic ship verdict — in report mode (observe only, default) or
  fix mode (full sweep first, then fix in severity order with per-fix
  re-verification). Use whenever the user asks to QA, test, smoke-test, or
  "find bugs in" an app, site, API, or CLI; asks "does this work?", "is this
  ready to ship?", or "check that nothing broke"; wants a change or branch
  verified by exercising the running app rather than by unit tests; or asks
  for a bug report ("test but don't fix" → report mode; "test and fix" → fix
  mode). Do not use for writing unit-test suites, code review of a diff, or
  static analysis — this skill tests observed behavior on a running target.
---

# QA Sweep

Testing produces one artifact: a report a stranger could act on — every
surface accounted for, every finding reproducible from its own text, and a
verdict that follows mechanically from the findings. The failure modes this
skill exists to prevent: coverage decided by vibes, bugs "found" but not
reproducible, untested areas silently presented as fine, and fixing that
destroys the baseline mid-test.

## Hard rules (non-negotiable)

1. **A PASS requires observed behavior on the running target.** Reading
   source code and concluding "this works" is a `[HYPOTHESIS]`, never a PASS.
   If a surface cannot be exercised (no browser tooling, no credentials,
   service down), its verdict is UNTESTED or BLOCKED with the reason — a
   verdict of PASS you did not observe is the worst output this skill can
   produce.
2. **UNTESTED is stated, never silent.** Every surface in the charter appears
   in the final coverage table. Dropping a row is a defective report.
3. **Observation before fixing.** In fix mode, the complete sweep finishes
   and the report is written **before** the first fix. Fixing mid-sweep
   changes the target under test and invalidates every verdict already
   recorded. (Exception: an environment repair needed to test at all — server
   won't start — is allowed, logged in the report's Environment section.)
4. **Every fix is re-verified by re-running the finding's own repro steps**
   and re-testing the adjacent surfaces the fix touched. A fix without a
   re-run verdict is not fixed.
5. **Findings are recorded at find-time**, in the fixed format below, after
   reproducing the failure a second time. Reconstructing findings from memory
   at report time is forbidden.
6. **Never put real credentials in the report.** Write `[REDACTED]`.

## Step 1 — Write the Test Charter (before touching the app)

Required output, posted before the first test action:

```
TEST CHARTER — <target> — <date>
Mode:        report | fix        Scope: full | diff-scoped (<branch/PR>)
Environment: <URL/binary + version/commit, how started, account/role used>
Evidence tier available: <screenshots via <tool> | HTTP via curl | CLI output | logs>

| # | Surface | How enumerated | Checks planned |

Out of scope: <surfaces knowingly excluded + why>
```

**Surface enumeration is a procedure, not a guess.** Build the surface list
from all of these sources that apply, and say which produced each row:

- **Route map** — router/controller config, sitemap, or crawling nav links
  from the landing page. (Reading source to *enumerate* surfaces is fine;
  rule 1 only forbids source-reading as a *verdict*.)
- **Entry points** — every API endpoint, CLI subcommand, webhook, or job the
  app exposes.
- **Diff scope** — when verifying a change: map each changed file to the
  surfaces it serves (route/component/model → the pages and endpoints that
  use it) and include one adjacent unchanged surface per changed area as a
  regression tripwire. A diff with "no UI files" still gets live testing —
  backend changes change behavior.
- **The plan** — if a locked plan or PLAN.md covers this work, its phase exit
  gates and edge-case tables are charter rows verbatim.

**Per-surface checks** come from this fixed set — each surface's "Checks
planned" cell names which apply (most surfaces get most of them):

1. Happy path with realistic data, end to end
2. Degenerate input — empty, zero items, duplicates, too-long, unicode
3. Invalid input — wrong types, malformed payloads; is the error state usable?
4. Auth boundary — logged out / wrong role hitting the surface
5. Error surfaces — console/log errors after each interaction (an error the
   user doesn't see is still a FAIL of this check)
6. State transitions — navigate away and back, reload mid-flow, browser
   back/forward where applicable

Scope calibration: full mode covers every enumerated surface; diff-scoped
covers the diff-mapped surfaces plus tripwires; a requested "smoke test"
covers the landing surface plus the top 5 navigation targets with checks 1
and 5 only — but the charter still lists everything else as out of scope.

## Step 2 — Sweep

Work through the charter surface by surface. At each surface: exercise the
planned checks, capture evidence as you go (screenshot files, curl output,
log excerpts — whatever the evidence tier allows), and check logs/console
after every interaction, not just on load.

**When a check fails:** reproduce it once more from a clean start. If it
reproduces, record the finding immediately:

```
### QA-<NNN>: <one-line title>
- Surface:   <charter row>
- Severity:  S1 | S2 | S3 | S4 (taxonomy below)
- Repro:     1. <exact step> 2. <exact step> ... (from a stated starting state)
- Expected:  <what should happen>
- Observed:  <what happened — raw output/error text, not a paraphrase>
- Evidence:  <screenshot path / pasted output / log excerpt>
- Reproduced: 2/2 (or "flaky: n/m — see notes")
```

The self-containment test: a build session with no access to this
conversation must be able to reproduce and fix the bug from this block alone.
If it can't, the finding is incomplete.

**Severity taxonomy** — decision rules, not adjectives:

- **S1** — data loss/corruption, security exposure, or the app's core purpose
  is impossible (cannot log in, cannot check out, crash on launch).
- **S2** — a primary feature is broken with no workaround, or produces a
  silently wrong result (wrong number, wrong recipient — silent wrongness is
  S2 minimum even when it looks small).
- **S3** — broken but a reasonable workaround exists, or a secondary feature
  fails, or a loud error appears where behavior still completes.
- **S4** — cosmetic: layout, typos, spacing, non-blocking console noise.

When torn between two levels, take the higher one and note why.

**Blocked mid-sweep?** (CAPTCHA, missing 2FA code, credentials needed): mark
the surface BLOCKED with the reason, continue the rest of the sweep, and
batch the asks for the human at the end — don't stall the whole sweep on one
gate.

## Step 3 — Report

Required output, written before any fixing, saved as `QA-REPORT-<date>.md`
(project root or where the user directs) and summarized in chat:

```
QA REPORT — <target> — <date>
Charter: <inline or link>   Environment: <as tested, incl. commit>

COVERAGE
| # | Surface | Checks run | Verdict | Findings |
(every charter row; Verdict ∈ PASS / FAIL / BLOCKED — <why> / UNTESTED — <why>)

FINDINGS
<all QA-NNN blocks, verbatim, ordered by severity>

VERDICT: SHIP | NO-SHIP — open S1: <n>, S2: <n>, S3: <n>, S4: <n>
```

The verdict is **computed, not felt**: any open S1 or S2, or any BLOCKED /
UNTESTED surface whose failure could plausibly be S1/S2, forces `NO-SHIP`.
Only S3/S4 open → `SHIP` with the punch list attached. No numeric "health
score" — a weighted average hides one S1 behind twenty passing cosmetics;
severity counts don't.

**Report mode ends here.** Do not fix, do not edit source, do not "just
quickly patch" an S4. Findings are the deliverable; a build session (or fix
mode) consumes them.

## Step 4 — Fix (fix mode only)

Preconditions: the report exists, and the working tree is clean (uncommitted
changes present → stop and ask the human to commit or stash; each fix needs
its own atomic commit).

For each finding in severity order (S1 → S4, or the tier the user set):

1. Fix the root cause — check the finding's siblings (same function, same
   pattern elsewhere) before patching one call site.
2. Commit atomically, message referencing the finding ID.
3. **Re-verify:** re-run the finding's own repro steps on the running target.
   Verdict: `FIXED` (paste the new observed behavior) / `NOT-FIXED` /
   `REGRESSED — <new finding ID>`.
4. Re-test the adjacent surfaces the change touched; new failures become new
   QA-NNN findings, not silent notes.

If the same finding survives three fix attempts, stop on it, record what was
tried, and move on — report it as open with the attempts listed.

Close fix mode by appending to the report:

```
FIX PASS — <date>
| Finding | Fix commit | Re-run verdict | Adjacent re-test |
VERDICT AFTER FIXES: SHIP | NO-SHIP — open S1: <n>, S2: <n>, S3: <n>, S4: <n>
```

Both verdict lines stay in the file — before and after is the honest record.

## Composing with the kit

- **Working from a locked plan:** an S1/S2 finding that contradicts a locked
  design decision is treated like a refuted entry-gate fact — stop, report,
  wait (see `build-from-plan`); don't redesign inside the sweep.
- **Findings → build sessions:** QA-NNN blocks are written to be handed to a
  fresh session as work items; reference them by ID in Deviation Reports and
  bug registers.
- **Verdict vocabulary:** an untestable claim about behavior stays labeled
  `[HYPOTHESIS]` per the kit's definitions; only observed behavior upgrades
  it. Probing one specific factual claim deeply belongs to `verify-first`;
  this skill covers breadth.

## Self-check before delivering the report

- [ ] Charter was posted before the first test action.
- [ ] Every charter surface appears in the coverage table; zero dropped rows.
- [ ] Every FAIL has a QA-NNN block that passes the self-containment test.
- [ ] Every PASS corresponds to behavior actually observed this session.
- [ ] Every UNTESTED/BLOCKED row carries its reason.
- [ ] Verdict line matches the severity counts mechanically.
- [ ] (Fix mode) every fix has a re-run verdict and an adjacent re-test entry.
