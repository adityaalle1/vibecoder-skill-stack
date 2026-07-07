# Vibecoder Skill Stack

Instructions for [Claude Code](https://claude.com/claude-code) that make it
plan, test, and explain itself like a careful senior engineer — instead of
just writing code and hoping it's right. Built for **vibecoders**: people who
describe what they want and let the AI handle the how, without necessarily
reading every line it writes. This stack is the safety net and discipline
that a human engineer would normally provide.

> This project is not affiliated with, endorsed by, or sponsored by
> Anthropic. "Claude", "Fable", and "Sonnet" are Anthropic product names,
> referenced here only to describe what this project does.

## What problem does this solve?

Left alone, an AI coding assistant will happily build the wrong thing
confidently, skip testing anything but the happy path, quietly change its
mind about a decision you already made, and use words like "safe" and
"minor" to describe changes you never actually got to evaluate.

Just telling it "be careful" doesn't work — it agrees, and then does the
same thing anyway. What actually works is giving it a **checklist it has to
fill out**, not advice it can nod along to. That's what everything in this
stack is: a set of forms Claude has to complete before it's allowed to call
something done.

## Three words you need to know

- **Skill** — a set of instructions Claude reads automatically when it
  recognizes the situation calls for it. You usually don't have to ask for
  it by name; it activates on its own, the same way it decided to read the
  skills below to help write this file.
- **Agent** — a helper Claude sends off to do one specific job (like a
  security check) and report back, so the main conversation isn't cluttered
  with the details.
- **Hook** — a small program that runs automatically at a fixed moment,
  every time, no matter what — like "right before any file gets written."
  Unlike a skill, it doesn't depend on Claude remembering to do something.

## What's included

### Skills — things Claude does automatically as you work

| Skill | What it does | When it kicks in |
|---|---|---|
| `deep-planning` | Turns "plan this" into an actual plan: restates what you asked for, flags anything unclear, labels every claim as confirmed / guessed / unknown, and lists everything that could go wrong before any code gets written. | "Plan X", "how should I approach this", "is this even a good idea" |
| `build-from-plan` | Makes sure a build session builds the plan you approved — not a different one Claude quietly preferred. States its understanding up front, tests risky assumptions before writing code, and reports every place it had to deviate. | Any session working from an approved plan document |
| `verify-first` | Before Claude relies on something it only knows from documentation, it tests that claim against your real, running project instead of trusting the docs. | Whenever code is about to depend on an unverified detail (an API, a setting, a limit) |
| `minimal-first` | Forces the simplest correct solution. Before writing anything new, it checks: can this be deleted instead? Does the code already handle this somewhere else? Only writes new code once every cheaper option is ruled out, in writing. | "Keep it simple", "don't over-engineer", any time a new dependency or file is about to be added |
| `qa-sweep` | Tests your running app systematically instead of a quick click-around, and produces a report you can act on: what was tested, what wasn't, and exact steps to reproduce every bug found. | "Test this", "is this ready to ship", "find bugs" |
| `explain-changes` | Before Claude asks your permission to change something, it explains what that change actually does in plain English — no reassuring words like "safe" or "minor" — next to the technical detail. | Every time Claude is about to make a change that needs your OK |
| `orchestrate` | Coordinates the other skills when a task needs more than one of them: decides what happens first, what happens after, and what can happen at the same time — and passes a clean note between steps instead of a vague summary. | "Test it, fix what you find, and check the fixes"; any multi-step request |

### Agents — helpers Claude sends off to do one job

| Agent | What it does | When Claude uses it |
|---|---|---|
| `deep-planner` | A second opinion on one hard decision mid-project, done with the same rigor as a full planning session. | A build hits a decision the original plan didn't cover |
| `plan-compliance-reviewer` | Compares what was actually built to what was approved, and flags anything that changed without being mentioned. | End of a build phase, before saving the work permanently |
| `verification-runner` | Runs the checks that confirm whether something Claude assumed is actually true, and keeps a written record. | Before Claude builds on an unverified assumption |
| `caveat-hunter` | Looks for everything that could go wrong with a proposed design before any code exists, using a fixed checklist so nothing gets skipped. | Before building a new feature, especially one touching user data or approvals |
| `security-reviewer` | Reviews changed code for security problems the way an attacker would, and double-checks that any bug fix actually fixes the problem instead of just hiding it. | Before code is saved permanently, and whenever the security hook (below) flags something |

### The hook — runs automatically, no request needed

`security-write-gate` checks every single file Claude writes, in a
fraction of a second, the moment it happens. If the content looks like a
real password or access key, the write is **blocked immediately**. Lower-
confidence issues (like a security setting turned off) don't block the
write, but Claude is warned right away. It deliberately skips AI-level
thinking on every write — that would make every edit noticeably slower —
so the deeper judgment calls happen separately, in `security-reviewer`,
at natural stopping points instead of on every keystroke.

### A worked example

`examples/project-skill/` shows how to write down the hard-won rules for
*your own* codebase — the quirks of your platform, the bugs you've already
found once — so future sessions don't rediscover them the hard way. Skills
you install from this stack are general; this is the pattern for writing
one that's specific to your project.

## A worked example: how several of these work together

Say you tell Claude: *"Test my app, fix anything you find, and make sure
the fixes don't introduce new problems."* That one sentence touches four
different skills, in a specific order, each one feeding the next.

To show the mechanics without exposing anyone's real code, here's a stand-in
example: a simple recipe app that lets you flip through a list of recipes.

1. **`orchestrate` goes first, but doesn't test or fix anything itself.**
   It just draws the map: "qa-sweep looks for problems first, then
   minimal-first fixes what's found, then security-reviewer checks the fix
   — in that order, because each step needs the previous one's output before
   it can start."

2. **`qa-sweep` tests the running app and finds a bug.** When the recipe
   list is empty, the app tries to display "recipe number -1", which
   doesn't exist. Instead of a vague "something's off," it writes this down
   with a severity level and the exact steps to make it happen again —
   something a different person (or a future Claude session) could act on
   without needing to ask follow-up questions.

3. **`minimal-first` designs the smallest real fix.** Before writing
   anything, it checks whether the app already handles a similar situation
   elsewhere — and it does: nine other places in the code already stop a
   number from going below zero the same way. So the fix reuses that
   existing approach in one line, instead of introducing a new function,
   a new setting, or a new library nobody asked for.

4. **`security-reviewer` checks the fix before it's trusted.** Its one job
   here is making sure the fix actually corrects the problem instead of
   quietly hiding it — for example, by deleting the check that found the
   bug, or by catching the error and ignoring it. In this example, it also
   traced what the bug would actually have caused if left alone: not just
   an error message, but silent, incorrect data elsewhere in the app with
   no warning to the user — which is worse than a crash, and worth knowing
   before deciding how urgent the fix is.

5. **`explain-changes` writes the plain-English summary you'd actually
   see** before this gets applied: "This changes one line so that flipping
   through an empty recipe list can't quietly corrupt data elsewhere in the
   app. Reversible: yes — this is tracked, and the previous version can be
   restored." The technical detail sits right next to it for anyone who
   wants it.

Nothing above required you to know what an "index," a "null," or a "race
condition" is — each skill translates as it goes. What you get at the end
is a short report you can act on, not a wall of code you have to trust
blindly.

## The general pattern behind all of them

Whatever the task, it tends to follow the same shape:

1. **Something needs deciding** → `deep-planning` (or `deep-planner`,
   mid-project) writes the decision down instead of guessing silently.
2. **You approve a plan** → `build-from-plan` and `minimal-first` make sure
   what gets built matches it, using the least code necessary to do so.
3. **Something needs testing** → `qa-sweep` produces a report, not a vibe.
4. **A bug gets fixed** → `security-reviewer` checks the fix is real before
   anyone trusts it.
5. **Anything risky needs your OK** → `explain-changes` makes the ask
   understandable, while the `security-write-gate` hook is already watching
   every file write in the background, unprompted.
6. **More than one of the above is happening at once** → `orchestrate` is
   what keeps them from tripping over each other.

## Install

A **skill** is a folder; an **agent** is a single file. Both go inside a
hidden `.claude` folder that Claude Code already looks in automatically.

```bash
# personal — available in every project on this machine
cp -R skills/* ~/.claude/skills/
cp agents/*.md ~/.claude/agents/
```

To install into just one project instead of your whole machine, copy into
that project's own `.claude/skills/` and `.claude/agents/` folders instead
of the `~/.claude/` ones above. The hook is wired separately — see
"Continuous security gate" below.

**Don't install everything on day one.** A good order: `verify-first` +
`build-from-plan` first (they change what a build session does
immediately), `deep-planning` second, `minimal-first` and `qa-sweep` once
you notice their absence (bloated code; "works on my machine" surprises),
`explain-changes` and the hook when you want the safety layer, `orchestrate`
once the skills it coordinates are already installed, agents last. If you
already use a different set of AI coding tools, check whether any of their
skills respond to the same trigger words before installing these alongside
them — you don't want two skills answering "keep it simple" at once.

## Which AI model each agent should use

Claude Code lets you assign a different underlying model to each agent.
`deep-planner` is set to `fable` (Claude's strongest planning model) if you
have access to it, otherwise use `opus`, the next strongest. It's used
rarely, and a bad decision here costs far more than the extra expense of a
stronger model. `plan-compliance-reviewer`, `verification-runner`, and
`security-reviewer` are set to `sonnet` on purpose — their jobs are
checklist-driven, so a faster, cheaper model does the job just as well.
`caveat-hunter` uses `opus` as a middle ground: the checklist gives it
structure, but imagining realistic failure scenarios benefits from a
stronger model.

## Making skills trigger reliably in your project

Skills mostly activate on their own, but a short note in your project's
`CLAUDE.md` file (a file Claude Code reads automatically at the start of
every session in that project) makes it happen every time instead of most
of the time:

```markdown
- PLAN.md is the approved plan. Build sessions follow the build-from-plan
  skill: state understanding first, verify risky assumptions before writing
  code, report any deviation at the end.
- Any new use of an external service or API is checked against the real
  thing first (verify-first skill) before it's relied on.
- Planning requests use the deep-planning skill; deliver a plan with open
  questions listed together, and wait for answers before building.
```

**Optional — automatic review at the end of each phase:**

```markdown
- At the end of each build phase, run the plan-compliance-reviewer agent
  on the changes before saving them permanently.
```

This costs one extra check per phase. Worth it for anything touching real
data, money, or user permissions; skip it for small personal projects.

## Continuous security gate (the hook)

This runs in two stages, because checking every single file write with a
full AI review would make coding noticeably slower — so the fast check runs
every time, and the slower, smarter check runs only when needed:

- **Every write, instantly:** `hooks/security-write-gate.py` scans each
  file the moment Claude tries to write it. If it looks like a real
  password or access key, the write is **blocked** before it happens. Less
  certain issues (like a security setting turned off) are allowed through
  but flagged immediately. This part never calls an AI model — it's a fast,
  simple pattern check, and it fails safe: if the check script itself
  breaks, it lets the write through rather than freezing your session.
- **At natural pauses:** the `security-reviewer` agent does the deeper
  thinking a simple pattern check can't — like tracing whether user input
  could reach a database query — and must explicitly clear or confirm
  every warning the fast check raised. Nothing is allowed to just be
  forgotten.

**Setup:** copy `hooks/security-write-gate.py` somewhere on your computer,
then add this to `~/.claude/settings.json` (Claude Code's own settings
file — create it if it doesn't exist yet), replacing the file path with
wherever you saved the script:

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

("PreToolUse" and "PostToolUse" just mean "right before" and "right after"
Claude uses a tool — in this case, any tool that writes a file.)

If it ever blocks something you genuinely meant to write (a fake password
in a test file, for example), you have two ways around it: set
`SECURITY_GATE_OFF=1` to turn it off for that session, or add the line
`security-gate: allow` inside the file content to clear that one write.
Both are visible, deliberate choices — nothing gets silently bypassed.

**To check it's working:** ask Claude to write a file containing a fake
cloud access key (any of the well-known public example keys used in cloud
providers' own documentation will do) and confirm the write gets blocked
with an explanation. This isn't hypothetical — during this stack's own
development, the gate caught exactly this kind of thing by accident within
minutes of being turned on.

**Division of labor, so nothing gets checked twice or missed entirely:**
the hook checks every write for security issues; `security-reviewer`
checks security more deeply at natural pauses; `plan-compliance-reviewer`
checks that the plan was followed, not security at all. Each one has one
job.

## A few definitions this stack relies on

- **Locked plan** — a plan document where every open question has been
  answered and is no longer up for debate. Build sessions treat it as
  final, not as a first draft.
- **`[VERIFIED]` / `[HYPOTHESIS]` / `[UNKNOWN]`** — labels the planning
  skill puts on every technical claim: *verified* means tested against the
  real thing, *hypothesis* means "the documentation says so, but it hasn't
  been tested," and *unknown* means nobody knows yet. All the skills use
  these three labels the same way.
- **Non-negotiable** — a rule marked this way in a skill is a hard rule,
  not a suggestion Claude can weigh against convenience.

## Contributing

Issues and pull requests (proposed changes) are welcome. The bar for any
change: every instruction has to be something Claude can be checked
against — a checklist, a required output, a clear stop condition. If a
sentence is advice a model could nod along to without actually changing
its behavior, rewrite it before submitting.

## License

MIT — see [LICENSE](LICENSE).
