---
name: verify-first
description: >-
  Empirically verify load-bearing technical facts against the live target
  before building on them, and record the results in VERIFICATION.md with
  prediction-vs-observed records. Documentation, training knowledge, and
  community posts are hypotheses until probed. Use before building on any API,
  hook, config schema, enum value, platform limit, or version-specific behavior
  known only from docs or memory; whenever a plan contains [HYPOTHESIS] or
  [UNKNOWN] labels; at every build-phase entry gate; when working against
  fast-moving targets (rapidly-shipping dev tools, scripting hosts, cloud
  free-tier limits, third-party APIs); and when the user asks to "verify
  assumptions", "check this actually works", or "test the docs".
---

# Verification-First Development

Why this exists: code written purely from documentation against a real,
versioned host routinely averages several real bugs per module — a documented
method that does not exist in the installed version, a documented side effect
that does not happen, an enum index that is off by one — and the worst of
these fail **silently**, producing wrong results instead of errors. A wrong
assumption discovered after building costs a session; most probes take under a
minute on a live target. Verify first.

## Step 1 — Enumerate load-bearing facts

List every factual claim the upcoming work depends on. For each, answer two
sorting questions in writing:

- **Blast radius:** if this is false, does the *design* change (GATING) or
  just a line of code (LOCAL)?
- **Failure loudness:** does falsity produce an error you'd see (LOUD) or
  wrong behavior with no error (SILENT)?

Probe order: GATING+SILENT first, then GATING+LOUD, then LOCAL+SILENT.
LOCAL+LOUD facts may be left to fail naturally during the build.

## Step 2 — Classify: verify-now vs fallback-ok

- **DESIGN-GATING** → must be verified on the live target **before** any code
  is built on it. No exceptions.
- **FALLBACK-OK** → may be built against with an explicit fallback path whose
  failure direction is safe (see rule below); verify when convenient.

Rule: a fact is only FALLBACK-OK if its failure resolves to the safe direction
*by construction*. Example: in a remote-approval feature, a webhook timeout
that falls back to asking the user locally is safe, so "the webhook responds
within 30s" is FALLBACK-OK; if the same timeout would auto-approve, that fact
is GATING. If you cannot name the failure direction, treat the fact as GATING.

## Step 3 — Probe rules

1. **One fact per probe.** A probe that tests three things and fails tells you
   nothing attributable.
2. **Write the prediction before running the probe.** Format: "If the claim is
   true, this probe outputs X." A probe whose every outcome you'd accept is
   not a probe.
3. **Probe the real target** — the real app instance, the real hook runtime,
   the real account/tier, the real OS. A simulator, an older version, or a
   different machine verifies a different fact.
4. **Capture raw output**, not your summary of it. Paste it into the record.
5. **Enumerate, don't assume, when the object model is in question.** Listing
   an object's actual methods/properties live beats testing whether one
   documented name works.
6. A screenshot or doc page confirms at most a *name*, never an enum index,
   argument shape, or behavior.

## Step 4 — Record in VERIFICATION.md

Keep one VERIFICATION.md per project (append per phase). Format:

```markdown
# VERIFICATION — <project>

## Environment
<target app + exact version, OS, runtime versions, account/tier, date>

## <Phase or topic>

### F<N>: <the claim, stated as a falsifiable sentence>
- **Source:** <where the claim came from — docs URL, training knowledge, plan §>
- **Class:** GATING | FALLBACK-OK · SILENT | LOUD
- **Prediction:** if true, <probe> outputs <X>
- **Probe:** <exact command / script / steps — reproducible by a later session>
- **Observed:** <raw output>
- **Verdict:** CONFIRMED | REFUTED | PARTIAL (<what part held>)
- **Consequence:** <what this means for the design; for REFUTED: what replaces it>
```

## Step 5 — Stop conditions and expiry

- **REFUTED gating fact → stop building.** Return to the plan (or the human,
  per the build-from-plan skill's stop condition). Do not improvise a
  redesign inside the build session.
- **Verdicts expire.** Every verdict is stamped with the environment version.
  On a new major version of the target, or for fast-moving targets (anything
  that ships weekly) more than ~a month since verification, re-run the probes
  for GATING facts before trusting them. A verdict from a different session is
  a citation, not a fresh verification — check its environment stamp.

## Anti-patterns, stated as rules

- "The docs say" is a **Source** line, never a **Verdict** line.
- "It worked in version N" does not verify version N+1. State which version
  the verdict covers.
- "The call returned without error" is insufficient for SILENT-class facts —
  the probe must check the *result state*, not the absence of an exception.
- Never batch-verify by running the whole feature and eyeballing it; that
  verifies the happy path of the composite, not the facts.
