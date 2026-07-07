# Vibecoder Skill Stack

Skills, subagents, and hooks for [Claude Code](https://claude.com/claude-code)
that convert senior-engineer judgment into explicit procedure — built to make
an implementation-strong model like Claude Sonnet plan with the depth of
Anthropic's frontier planning models (Claude Fable), every session, without
being asked. If you vibecode — describing what you want and trusting the
model with the how — this stack is the engineering discipline you'd otherwise
have to supply yourself.

> This project is not affiliated with, endorsed by, or sponsored by
> Anthropic. "Claude", "Fable", and "Sonnet" are Anthropic product names,
> referenced here descriptively.

## The problem this solves

Coding models are excellent implementers but do not spontaneously do the
things that make projects survive: hunt for every caveat before committing
to a design, challenge a flawed premise instead of politely building on it,
test version-sensitive APIs against the live install before writing a module
on top of them, or tell you when they quietly diverged from the plan you
approved.

Telling a model to "be thorough" changes nothing — it nods along and behaves
identically. What works is **procedure**: checklists it must fill in, output
sections that must exist, labels every claim must carry, and explicit stop
conditions. A capable model follows a good procedure faithfully; it just
won't invent the procedure itself. This stack is that procedure, extracted
from real multi-session projects where the undisciplined version failed in
exactly the ways described above.

## What's in the box — in plain language

Three words, then no more jargon:

- A **skill** is an instruction sheet Claude automatically reads when it
  recognizes the situation the sheet covers.
- An **agent** is a specialist helper Claude hands a subtask to; it does one
  job off to the side and reports back.
- A **hook** is a small program your computer runs automatically at fixed
  moments (like "right before Claude writes a file") — it doesn't rely on
  Claude remembering; it always runs.

### The seven skills

**`deep-planning` — makes "plan this" produce a plan you can actually trust.**
Forces every plan through a fixed sequence: restate the request and flag
every ambiguous phrase; say whether the idea is even sound before designing
it; tag every technical claim as *verified*, *educated guess*, or *don't
know*; list how each feature can go wrong against a fixed ten-item
checklist; and put every question for you in one numbered list at the end.
*Without it:* a confident plan that quietly assumes a feature your platform
doesn't have, and clarifying questions trickling in for an hour. *With it:*
the shaky assumptions are labeled, the fatal flaw is caught on paper, and
you answer everything in one sitting.

**`build-from-plan` — makes "implement the plan" mean the plan, not a remix.**
Claude reads the whole plan first and posts a short contract ("here's what I
understand this phase to be"), tests the plan's risky assumptions *before*
writing feature code, and ends every session with a deviation report — a
table of every place the built thing differs from the plan, and why.
Decisions you already made (including features you cut) are off the table.
*Without it:* silent substitutions you discover weeks later. *With it:* an
honest ledger, including "I built your decision as specified but think it's
wrong, because…".

**`verify-first` — makes Claude test the ground before building on it.**
Before depending on anything known only from documentation — an API, a
config format, a rate limit — Claude lists the facts the design stands on,
sorts them by "if this is wrong, does the design change?" and "would we even
get an error?", and probes the risky ones against the real, running thing.
Results accumulate in VERIFICATION.md with prediction-vs-observed records.
*Without it:* a whole module built on a documented method that doesn't exist
in your installed version — silently wrong, no error. *With it:* a
one-minute probe finds that out before the module exists.

**`minimal-first` — makes "keep it simple" something you can audit.**
Before writing anything, Claude walks a fixed ladder of cheaper options —
delete code? reuse what's there? standard library? the platform itself? a
package already installed? — and only writes new code when every cheaper
rung has a written, task-specific reason it won't work. Every addition (a
dependency, a file, an abstraction) is "paid for" in a ledger naming the
cheaper alternative considered and why it fails, and every delivery ends
with a receipt of lines/files/dependencies added, taken from the actual
diff. One hard bound: the cheapest fix must be the cheapest *correct* fix —
hiding a symptom (swallowing an exception, disabling a failing test) is a
defect by definition. *Without it:* "keep it simple" lasts two responses.
*With it:* the ladder verdict and ledger exist or the output is defective.

**`qa-sweep` — makes "test it" produce a report instead of a vibe.**
Before touching the app, Claude writes a test charter: every screen,
endpoint, and command it will test, where that list came from, and which
checks each gets. Then it works the list against the *running* app. Every
surface lands in a coverage table as pass, fail, blocked, or untested —
untested must be written down with a reason, never silently skipped. Every
bug is recorded at find-time with numbered reproduction steps and real error
text. The ship/no-ship verdict is computed from bug severities — one
data-loss bug can't hide behind twenty passing cosmetics. Report-only by
default; fix mode finishes the whole sweep first, then fixes worst-first and
re-runs each bug's own repro steps to prove the fix. *Without it:* "I tested
it and everything works" means ninety seconds on the happy path. *With it:*
you can see exactly what was tested, what wasn't and why, and reproduce
every bug from its write-up.

**`explain-changes` — makes permission prompts readable by humans.**
Right before any change you'd be asked to approve — and before anything
destructive or anything that sends data off your machine — Claude writes a
short block in plain words: what it's about to do, which actual files or
accounts are touched, whether it can be undone (and *how*, or "unknown"),
followed by the technical detail. A word list is banned from the summary —
"safe", "minor", "routine", "just" — because its job is to describe the
change, not talk you into it. *Without it:* approving on vibes. *With it:*
a real decision in ten seconds, and honest "this is too tangled to
summarize briefly" instead of an invented tidy story.

**`orchestrate` — makes the skills work as a team instead of taking turns.**
For tasks needing several disciplines at once ("test it, fix what you find,
security-check every fix"), Claude first posts a plan of who does what:
which disciplines apply to everything, which form an assembly line (find a
bug → fix it minimally → security-check the fix → re-verify), and which
independent checks run in parallel helpers. Every handoff is a structured
document — the tester's bug report is exactly what the fixer receives; the
fixer's note (including "here's how this bug would still be caught if it
came back") is exactly what the security check receives. Hard brakes: three
attempts per bug then it's parked and reported; fixes that keep breaking the
same spot stop the loop and escalate, because at that point the design is
wrong and more laps won't help.

### The five specialists (agents)

**`deep-planner`** — a senior architect on call mid-build. When the work
hits a fork the plan didn't anticipate, it thinks that one decision through
with full planning discipline and returns a one-page brief with exactly one
recommendation and what evidence would change it. Without it, the build
session improvises the decision in thirty seconds and keeps typing.

**`plan-compliance-reviewer`** — the auditor who compares what was built to
what was agreed. Reads the plan, reads the changes, files a verdict on every
point where they could disagree. Its reason to exist is one finding: the
**silent deviation** — a difference nobody mentioned. It never edits; it
reports.

**`verification-runner`** — the lab tech who runs the tests and keeps the
notebook. One probe per fact, prediction written before each probe, raw
results pasted verbatim, everything logged. "Confirmed" always means
"observed on the real thing, this version, this date" — never "the docs
said so".

**`caveat-hunter`** — the pessimist you consult before writing any code.
Hand it a design; it assumes the thing already failed in production and
works backwards, one entry per category of a fixed checklist (data loss,
undo, staleness, version differences, silent failures, half-done batches,
weird input, flaky networks, performance, and which way every failure
resolves). Risks arrive as ranked table rows instead of incidents.

**`security-reviewer`** — the security engineer at the door, not in your
keyboard. At checkpoints (before commits, at phase ends) it reads changed
code the way an attacker would: can outside input reach a query or a shell
command? Can the wrong person reach this function? Do errors fail toward
"allow"? It also rules on every warning the tripwire below raised —
confirmed or dismissed with a reason, nothing fades away — and it
explicitly hunts for "fixes" that hide a bug instead of fixing it.

### The hook

**`security-write-gate`** — a tripwire on every single write. A tiny local
program (~0.1s) inspects the content of every file write Claude makes, as
it happens. Near-certain credential material — cloud keys, private keys,
API tokens — is **blocked before the write lands**, with the reason fed
back to Claude. Risky-but-sometimes-legitimate patterns (disabled
certificate checks, shell commands built from strings, unsafe
deserialization) go through with an immediate warning. It deliberately does
*not* run an AI review per keystroke — that would make coding feel broken;
the heavy thinking belongs to `security-reviewer` at natural pauses.

### The worked example

**`examples/project-skill/`** — a real, sanitized project-level skill (an
Adobe After Effects extension) showing how to encode *your* project's scar
tissue on top of the general stack: platform walls stated as tested facts,
hard rules each carrying their reason, a fast test-against-the-real-app
loop, and a symptom → cause → fix table of bugs already paid for once.
Write yours after the pain, not before.

## How it hangs together

```
idea ──deep-planning──▶ plan + open questions ──you answer──▶ LOCKED plan
LOCKED plan ──build-from-plan──▶ Phase Contract
           ──verify-first / verification-runner──▶ entry gate passes (or STOP)
           ──build (minimal-first governs how)──▶ exit gate evidence + Deviation Report
           ──plan-compliance-reviewer (optional)──▶ PASS/FAIL before commit
           ──qa-sweep──▶ coverage table + SHIP/NO-SHIP before release
```

While code is written, the security gate checks every write and
`explain-changes` keeps every approval readable. `caveat-hunter`
stress-tests designs before code exists; `security-reviewer` rules on gate
warnings at each checkpoint; `deep-planner` handles forks the plan didn't
see. Multiple skills can be active in one session (descriptions are always
in context; invoked bodies persist) — `orchestrate` adds the coordination:
who hands what to whom, what runs in parallel subagents, and when loops
must stop. The net effect: careful-engineer behavior stops depending on the
model's mood and starts being the procedure.

## Install

Skills are folders; agents are single markdown files.

```bash
# personal level — available in every project
cp -R skills/* ~/.claude/skills/
cp agents/*.md ~/.claude/agents/
```

Project-level install (fires only in that repo, versioned with the code) is
the same thing under the repo: `<repo>/.claude/skills/` and
`<repo>/.claude/agents/`. The security gate is a hook, not a skill — see
its section below for wiring.

**Adopt incrementally.** Suggested order: `verify-first` +
`build-from-plan` first (they change what a build session does on day one),
`deep-planning` second, `minimal-first` and `qa-sweep` when you feel their
absence (bloated diffs; "works on my machine" releases), `explain-changes`
and the gate when you want the safety layer, `orchestrate` once its
pipeline stages are installed, agents last. If you already run other skill
suites, check for trigger overlap first — two skills firing on "keep it
simple" is worse than one.

## Model configuration

`agents/deep-planner.md` ships with `model: fable`. Set it to the strongest
planning model your plan offers — `fable` if you have Claude Fable/Mythos
access, otherwise `opus`. It runs rarely and a wrong design decision costs
far more than the invocation. `plan-compliance-reviewer`,
`verification-runner`, and `security-reviewer` are deliberately `sonnet`:
their procedures are mechanical and carry them. `caveat-hunter` defaults to
`opus` — the checklist provides structure, but scenario quality benefits
from a stronger model.

## Wiring into your repo

Skills trigger off their descriptions, but a line in your project's
CLAUDE.md makes firing deterministic at the moments that matter:

```markdown
- PLAN.md is the locked source of truth. Build sessions follow the
  build-from-plan skill: Phase Contract first, entry-gate verification
  before feature code, Deviation Report at session end.
- Any new call against <your versioned platform/API> is verified live
  (verify-first skill) before commit; results go in VERIFICATION.md.
- Planning requests use the deep-planning skill; deliver the plan with a
  consolidated open-questions section and wait for answers before building.
```

**Optional pattern — automatic reviews at phase boundaries:**

```markdown
- At the end of each build phase, dispatch the plan-compliance-reviewer
  agent on the phase diff before committing.
```

Cost tradeoff: one extra agent run per phase. Worth it wherever the plan is
high-stakes (data, money, approvals); skip it for small projects.

## Continuous security gate (hook)

Two layers, split by an honest latency budget — an LLM review on every
write would add seconds to every edit, so the per-write layer is
deterministic and the LLM layer runs at checkpoints:

- **Layer 1 — every write, ~0.1s:** `hooks/security-write-gate.py` scans
  each Edit/Write/MultiEdit/NotebookEdit. High-confidence credential
  material is **blocked before the write lands** (PreToolUse);
  injection-prone constructs are **surfaced as advisories** after the write
  (PostToolUse, which by design cannot block). Stdlib-only; fails open — a
  tripwire, not your only defense.
- **Layer 2 — checkpoints:** the `security-reviewer` agent does the
  data-flow work patterns can't, and must resolve every layer-1 advisory as
  CONFIRMED or DISMISSED.

Wiring — copy the script somewhere stable, then add to
`~/.claude/settings.json` (or a project's `.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|Write|MultiEdit|NotebookEdit",
        "hooks": [{ "type": "command",
                    "command": "python3 /path/to/security-write-gate.py" }] }
    ],
    "PostToolUse": [
      { "matcher": "Edit|Write|MultiEdit|NotebookEdit",
        "hooks": [{ "type": "command",
                    "command": "python3 /path/to/security-write-gate.py" }] }
    ]
  }
}
```

Escape hatches: `SECURITY_GATE_OFF=1` disables it for a session; a
`security-gate: allow` line inside the written content waives one write
(test fixtures with fake keys). Both are visible, deliberate acts.

Installation check (doubles as live verification): ask Claude to write a
file containing a fake AWS access key — the canonical docs example is
`AKIA` immediately followed by `IOSFODNN7EXAMPLE` as one string — and
confirm the write is blocked with the gate's message. During this stack's
own development, the gate blocked its author's edit exactly this way,
minutes after being wired.

**Division of labor:** the gate checks security per write;
`security-reviewer` checks security at checkpoints;
`plan-compliance-reviewer` checks plan fidelity at phase ends. No overlap,
no gap.

## Conventions the stack assumes

- A **locked plan** is a self-contained markdown file marked
  source-of-truth, with every open question answered and folded in.
- **VERIFICATION.md** lives in the project root and is append-per-phase.
- Labels `[VERIFIED]` / `[HYPOTHESIS]` / `[UNKNOWN]` mean exactly what
  `deep-planning` defines; all artifacts share that vocabulary.
- Sections marked **non-negotiable** are hard rules; a session using these
  skills must not treat them as suggestions.

## Contributing

Issues and PRs welcome. The bar for changes: every instruction must be a
verifiable requirement (a checklist, a required output, a stop condition) —
if a model could nod along to your sentence without behaving differently,
rewrite it before submitting.

## License

MIT — see [LICENSE](LICENSE).
