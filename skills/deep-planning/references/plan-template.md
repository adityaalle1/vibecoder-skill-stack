# PLAN — <project / feature name> (v<N>, <date>)

> Status: DRAFT — becomes LOCKED once every Open Question is answered and
> folded in. A locked plan is the source of truth; build sessions do not
> revisit locked decisions (see the build-from-plan skill).

## 1. Restatement

<2–6 sentences: the goal in your own words, not the mechanism.>

### 1.1 Ambiguity table

| # | Ambiguous phrase | Possible readings | Reading chosen | Why |
|---|------------------|-------------------|----------------|-----|

## 2. Premise Assessment

- Technically possible on <platform + version>? — <verdict + one sentence of evidence>
- Right mechanism for the stated goal? — <verdict + evidence>
- Conflicts with existing invariants? — <verdict + evidence>

<If any verdict is negative: plain statement of the problem and the honest
alternative this plan targets instead.>

## 3. Load-Bearing Facts

| # | Claim | Label | Source / verification probe |
|---|-------|-------|------------------------------|
| F1 | ... | [VERIFIED] / [HYPOTHESIS] / [UNKNOWN] | ... |

## 4. Design

<Architecture, data shapes, interfaces. Illustrative snippets allowed.>

### 4.x Per-feature caveats

For each feature, all 10 categories (data loss / undo / staleness /
cross-version / silent-wrong / partial failure / degenerate input /
external surfaces / performance / failure direction), concrete entry or
`N/A — reason`.

## 5. Failure Directions

| Failure path | Resolves to | Safe direction? |
|--------------|-------------|-----------------|

**Non-negotiable invariants:** <verbatim hard rules, e.g. "no failure path may
ever resolve to approve".>

## 6. Phases

### Phase A1 — <name>
- **Scope:** 1. ... 2. ... **Out of scope:** ...
- **Entry gate:** verify F<n>, F<m> live before feature code.
- **Exit gate:** <specific action → specific observable result>.

## 7. Bug-Fix Register (when revising after a debugging pass)

| ID | Symptom | Root cause | Status | Label |
|----|---------|------------|--------|-------|

## 8. Open Questions (delete after answers are folded in)

| # | Question | Context | Options | Recommendation + why |
|---|----------|---------|---------|----------------------|
