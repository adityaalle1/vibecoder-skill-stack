---
name: ae-cep-dev
description: >-
  After Effects CEP/ExtendScript development discipline for this panel:
  platform walls (no change events, no polling, main-thread evalScript, ES3
  host engine), hard rules (matchName not display name, layer.id identity,
  stale-check before write, flat undo groups, dumb-executor host layer), the
  live-debug loop against real AE, and a known-bug-pattern table. Use whenever
  editing anything under jsx/ or js/ in this repo, writing or reviewing
  ExtendScript, adding or changing any AE object-model call (properties,
  effects, keyframes, layers, comps), debugging silent failures or
  "nothing happens" reports, and when planning AE-facing features.
---

> **About this example.** This is a lightly sanitized, real project-level
> skill for an Adobe After Effects CEP extension, included to show how to
> build a project skill on top of the general kit. The pattern to copy, not
> the content: **(1)** platform walls stated as verified facts with version
> stamps, **(2)** hard rules each carrying the one-line reason they exist,
> **(3)** a fast feedback loop documented as exact reproducible steps,
> **(4)** a symptom → root-cause table of bugs the project has already paid
> for, **(5)** explicit hooks into `verify-first` and `build-from-plan`.
> Every rule below was extracted from a live-debugging session, not written
> speculatively — write yours the same way, after the pain, not before.

# AE / CEP / ExtendScript Development

This panel talks to After Effects through `CSInterface.evalScript` into an
ES3-era ExtendScript engine. Both layers are hostile to assumptions: the
scripting docs are frequently wrong for the installed version, and most
failures are **silent** (evalScript returns `""` on host-side errors). Every
rule below was paid for with a live-debugging session; do not relax them.

## Platform walls (verified on AE 26.3, macOS — re-verify on major version bumps)

1. **No change events.** CEP receives no notification when the user edits the
   project. Freshness comes only from checkpoints: operations we initiate and
   panel-focus events. Design around this; never wish it away.
2. **Polling is forbidden.** The zero-performance-impact law: the panel must
   cost AE nothing while idle. No timers that call into the host, no
   background refresh. If a feature seems to need polling, it needs a
   different design (checkpoint-based, or user-triggered).
3. **evalScript runs on AE's main thread.** Every host call blocks the UI for
   its duration. Batch host work into single calls; never chatter.
4. **The host engine is ES3.** No native `JSON` (a json2 shim is `#include`d
   first), no reserved words as unquoted object keys (`null:` as a key throws
   `SyntaxError` and silently kills the entire `#include` chain), no modern
   syntax. Write the host layer like it's 1999.
5. **Host-side errors are silent.** A syntax error anywhere in the include
   chain makes evalScript return `""` with no diagnostic. If "nothing works",
   suspect a host-parse failure first — see the bug-pattern table.
6. **ScriptPath loads once per panel activation.** Edits on disk do nothing
   until panel reopen; only fully quitting and relaunching AE is reliably
   fresh. Budget for relaunches in every debug iteration.

## Hard rules (non-negotiable)

1. **matchName, not display name, for property/effect addressing** — display
   names are localized and ambiguous. But matchNames must themselves be
   verified live: the commonly-cited `"ADBE Motion Tile"` does not exist (the
   real matchName is `"Motion Tile"`). Every matchName used in code must be
   confirmed on the live install before commit.
2. **layer.id for identity, never index or name.** Indices shift, names
   change. Any persistent reference to a layer is keyed by layer.id.
3. **Stale-check before write.** Between building a plan for a layer and
   writing to it, the user may have deleted/renamed/moved it. Re-resolve by
   layer.id and validate immediately before every write; abort that item (not
   the batch) if the target no longer matches.
4. **Flat undo groups, never nested.** One `app.beginUndoGroup` per
   user-facing operation, always closed in a finally-equivalent path. One
   Cmd-Z must undo one user action completely.
5. **Host layer is a dumb executor.** Logic, decisions, and data shaping live
   panel-side in modern JS; ExtendScript receives explicit primitive
   instructions and executes them. No cleverness in ES3.
6. **Every new AE object-model call gets live verification before commit**
   (the `verify-first` skill governs how). The decisively proven fact of this
   project: docs-written AE code averages multiple real bugs per module, all
   silent.

## The live-debug loop

1. Edit source in the repo.
2. `rsync -a --exclude='.git'` the repo into the installed extension copy at
   `~/Library/Application Support/Adobe/CEP/extensions/<your.extension.id>/`.
3. `curl -s http://localhost:<debug-port>/json` to get the live panel's
   `webSocketDebuggerUrl` (the page id changes on every panel reload —
   always re-fetch). The port comes from the extension's `.debug` file.
4. Connect a small Node script (Node 24+ has global `WebSocket`) and send CDP
   `Runtime.evaluate` with `awaitPromise: true, returnByValue: true` — this
   runs arbitrary JS in the actual live panel, including a promisified
   `new CSInterface().evalScript(...)` to reach the live AE session.
5. `$.evalFile(new File(path))` inside that ExtendScript reloads a single
   .jsx without reopening the panel, and parse errors come back with real
   line numbers and file paths.

Caveats: state loaded by an external CDP probe does **not** persist to the
next separate call (the panel's own script-loaded state does) — each isolated
diagnostic must load-and-test in one shot. And per wall #6, budget a full AE
relaunch per iteration when host files change.

This loop turns "write AE scripting code and hope" into "verify against the
real object model in under a minute". Use it for every host-side change.

## Known bug patterns (check before debugging any symptom fresh)

| # | Symptom | Root cause | Fix / rule |
|---|---------|------------|------------|
| 1 | Every feature silently no-ops; evalScript returns `""` | ES3 host parser threw on modern syntax somewhere in the `#include` chain (canonical case: bare `null:` as an object key), killing the whole host script with no surfaced error | Quote reserved-word keys; on any "nothing works" report, `$.evalFile` each lib file individually to find the parse failure first |
| 2 | Documented method missing (e.g. `AVLayer.toComp` does not exist here) | Docs describe APIs this AE version doesn't have | Enumerate the live object's methods before trusting any doc name (real API: `sourcePointToComp([x,y])`) |
| 3 | Wrong dropdown option applied | Enum index guessed from docs/screenshot (one effect's "Unfold" cited as 3, actually 4) | Ground-truth with `property.valueText` readback live; a screenshot confirms a *name*, never an index |
| 4 | `setTemporalEaseAtKey` throws "Value array does not have 3 elements" | One `KeyframeEase` per **dimension** required; Scale is 3-component even on a 2D layer | Read the property's actual dimensionality and build the ease array to match |
| 5 | End keyframe lands on an invisible frame | `outPoint` is exclusive — the frame at outPoint is the first invisible one | Last keyframe at `outPoint - comp.frameDuration` |
| 6 | Documented convenience behavior doesn't happen (e.g. `setParentWithJump` doesn't compensate Position) | Docs promise a side effect the installed version doesn't perform | Verify the side effect with a controlled live test; implement the compensation by hand if absent |

A full private version of this table (14+ entries) lives with the project; the
rows above are the instructive classes. The meta-rule they share: **the docs
were wrong, the failure was silent, and one live probe settled it.**

## Planning and building in this repo

- The repo's locked plan is the source of truth; the `build-from-plan` skill
  governs build sessions here, including the rule that cut features stay cut.
- Any claim about AE scripting behavior in a plan or review carries the
  `[VERIFIED]`/`[HYPOTHESIS]` label per the `deep-planning` skill, and
  VERIFICATION.md is the ledger of what has actually been probed.
