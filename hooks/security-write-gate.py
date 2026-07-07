#!/usr/bin/env python3
"""Security write gate — Vibecoder Skill Stack, layer 1 (deterministic).

Scans the content of every code-writing tool call. Register the SAME script
for BOTH hook events (see README "Continuous security gate" for the
settings.json snippet):

  PreToolUse  (matcher: Edit|Write|MultiEdit|NotebookEdit)  -> BLOCK tier
      High-confidence findings (real credential material) stop the write
      before it lands: exit 2, stderr goes back to Claude as the reason.
  PostToolUse (same matcher)                                -> WARN tier
      Context-dependent patterns are surfaced to Claude as advisory
      feedback after the write (PostToolUse cannot block by design).

Stdlib only, no dependencies. Measured latency ≈ 0.1s per write
(interpreter startup dominates; the scan itself is microseconds).

Failure direction: on any internal error this gate FAILS OPEN (exit 0).
It is a tripwire in front of a human review process, not the only line of
defense — a gate that fails CLOSED would block all coding on a parse bug.

Escape hatches (both deliberate, both visible in the diff):
  - env SECURITY_GATE_OFF=1 disables the gate for a session.
  - a line containing `security-gate: allow` in the written content waives
    that one write (for test fixtures with fake keys, etc.).
"""
import json
import os
import re
import sys

# BLOCK tier: patterns where a match is near-certainly live credential
# material. Keep this list high-precision — every false positive here stops
# a legitimate write.
BLOCK = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key ID"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key material"),
    (r"gh[pousr]_[A-Za-z0-9]{36,}", "GitHub token"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"sk_live_[A-Za-z0-9]{20,}", "Stripe live secret key"),
    (r"sk-ant-[A-Za-z0-9_-]{20,}", "Anthropic API key"),
    (r"AIza[0-9A-Za-z_-]{35}", "Google API key"),
    (r"eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}",
     "signed JWT"),
]

# WARN tier: injection-prone or dangerous-by-default constructs that are
# sometimes legitimate. Surfaced, never blocked — Claude (and the human)
# decide with the warning in view.
WARN = [
    (r"verify\s*=\s*False", "TLS certificate verification disabled"),
    (r"shell\s*=\s*True", "subprocess with shell=True (injection-prone)"),
    (r"\bpickle\.loads?\(", "unsafe deserialization (pickle)"),
    (r"yaml\.load\((?![^)]*Loader)", "yaml.load without a safe Loader"),
    (r"dangerouslySetInnerHTML|\.innerHTML\s*=", "raw HTML injection sink"),
    (r"(?i)\b(password|passwd|secret|api_key|apikey|auth_token)\s*[=:]\s*"
     r"[\"'][^\"'\n]{8,}[\"']", "possible hardcoded credential"),
    (r"\bos\.system\(", "os.system (prefer subprocess without a shell)"),
    (r"chmod\s+(-[A-Za-z]+\s+)?0?o?777\b", "world-writable permissions"),
    (r"(?i)\bcurl\b[^\n]*(\s-k\b|--insecure)",
     "curl with TLS verification disabled"),
    (r"(?i)\.execute\([^)]*(%s|\+\s*[A-Za-z_])[^)]*%",
     "possible string-built SQL (use parameterized queries)"),
]

# Paths whose contents are generated/vendored — scanning them is noise.
SKIP_PATH = re.compile(
    r"(^|/)(node_modules|dist|build|vendor|\.git)/|\.(lock|min\.js|map)$")


def written_texts(tool_input):
    """Every string this tool call is about to write, across tool shapes."""
    out = []
    for key in ("content", "new_string", "new_source"):
        v = tool_input.get(key)
        if isinstance(v, str):
            out.append(v)
    for edit in tool_input.get("edits", []) or []:  # MultiEdit
        v = (edit or {}).get("new_string")
        if isinstance(v, str):
            out.append(v)
    return "\n".join(out)


def main():
    if os.environ.get("SECURITY_GATE_OFF") == "1":
        return 0
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    path = str(tool_input.get("file_path") or
               tool_input.get("notebook_path") or "")
    if SKIP_PATH.search(path):
        return 0
    blob = written_texts(tool_input)
    if not blob or "security-gate: allow" in blob:
        return 0

    event = data.get("hook_event_name", "")
    if event == "PreToolUse":
        hits = [name for rx, name in BLOCK if re.search(rx, blob)]
        if hits:
            print("SECURITY GATE — write BLOCKED (high-confidence):",
                  file=sys.stderr)
            for name in hits:
                print(f"  - {name} detected in content for {path or 'file'}",
                      file=sys.stderr)
            print("Remove the credential (use an env var or secret store), "
                  "or add a `security-gate: allow` line if this is a "
                  "deliberate fake (test fixture).", file=sys.stderr)
            return 2
    elif event == "PostToolUse":
        hits = [name for rx, name in WARN if re.search(rx, blob)]
        if hits:
            print("SECURITY GATE — advisory (write already applied):",
                  file=sys.stderr)
            for name in hits:
                print(f"  - {name} in {path or 'file'}", file=sys.stderr)
            print("If intentional, say why in the code or the summary; "
                  "otherwise fix before moving on. The security-reviewer "
                  "agent will re-check these at the next checkpoint.",
                  file=sys.stderr)
            return 2  # PostToolUse exit 2 = feedback to Claude, not a block
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)  # fail open — see header
