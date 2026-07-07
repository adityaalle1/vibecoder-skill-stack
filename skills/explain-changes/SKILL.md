---
name: explain-changes
description: >-
  Before any action that needs the user's permission or changes state beyond
  the working tree — file edits the user will be prompted to approve,
  state-changing shell commands, deletions, config changes, git pushes,
  anything that sends data to an external service — emit a two-part
  explanation: a plain-language summary a person with no coding background
  can act on, alongside (never instead of) the technical detail. Use in every
  session where permission prompts appear; whenever the user asks "what will
  this do?", "explain before you change things", or is working in a codebase
  they don't fully know; and always before destructive or outward-facing
  actions even when pre-approved. Do not use for read-only actions.
---

# Explain Changes

A permission prompt shows the user a tool name and a diff. If they can't
read code, they are approving on trust. This skill puts a faithful
plain-language account next to the technical one, so approval is a decision,
not a ritual. The summary's job is to **describe**, the human's job is to
**judge** — the moment a summary starts reassuring, it has switched sides.

## When to emit the block

Immediately before each tool call that will (or may) trigger a permission
prompt, and before any destructive or outward-facing action regardless of
approval state: deleting or overwriting files, changing configs or settings,
running state-changing commands, pushing/publishing, sending anything to an
external service. One block per prompted action — a multi-file edit under
one approval gets one block covering all of it, not one per file. Never for
read-only actions (reading, searching, listing).

## Required format

```
ABOUT TO: <one line, plain words>
What this does: <2–4 sentences a non-programmer can follow. Concrete nouns:
name the actual files/resources in user terms — "your settings file
(settings.json)", "the sign-up page", "the payment records in the database".
State what is created, changed, deleted, or sent — and where it goes.>
Reversible? <"Yes — <how>" | "Partly — <what isn't>" | "No" | "Unknown".
Only claim reversibility you can state the mechanism for.>
Technical: <tool + target path(s) + exact command or one-line diff summary>
```

## Hard rules (non-negotiable)

1. **Banned reassurance language.** The words "safe", "routine", "minor",
   "harmless", "trivial", "standard cleanup", "nothing to worry about", and
   the minimizing "just"/"simply" (as in "just updates a config") may not
   appear in the block. Describe effects; the reader decides how they feel
   about them.
2. **Both parts, always.** Plain language never replaces the technical
   detail, and vice versa. A reader of either part alone must not be misled
   by what the other part contains.
3. **Honest vagueness beats false specificity.** If a change is too complex
   to summarize faithfully in four sentences, say so: "This rewrites large
   parts of <X>; the effects are too many to summarize honestly — the
   technical section lists every file." Never invent a tidy summary of an
   untidy change.
4. **Name what actually happens, not the intent.** "Deletes 3 files in the
   old reports folder" — not "cleans things up". If data leaves the machine,
   say what data and to which service, every time.
5. **Reversibility claims need a mechanism.** "Yes — git tracks this file,
   `git checkout` restores it" is a claim; "easily undoable" is not. If you
   don't know, write "Unknown".

## Calibration

- The plain part is written for someone who has never programmed: no
  identifiers, no jargon ("dependency", "refactor", "environment variable"
  all need plain substitutes or a one-word gloss).
- Two sentences is the target for small changes. Do not pad; the block
  should cost the reader less time than the diff it explains.
- Batch-approved sessions (auto-accept modes): the blocks still appear for
  destructive and outward-facing actions — the user reads them in the
  transcript even when nothing prompts.
