#!/usr/bin/env python3
"""PreToolUse hook: refuse `rm -rf` (any flag order: -rf, -fr, -rfv, -r -f, -R, --recursive --force) before the Bash command runs.

Blocks this command only. Other ways to delete still need their own rule.
Settings: {"hooks": {"PreToolUse": [{"matcher": "Bash",
  "hooks": [{"type": "command", "command": "python3 hooks/block-rm-rf.py"}]}]}}
"""
import json, re, sys

cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
for part in re.split(r"[;&|\n]+", cmd):
    words = part.split()
    while words and words[0] in ("sudo", "command", "env"):
        words = words[1:]
    if not words or words[0].split("/")[-1] != "rm":
        continue
    flags = "".join(w[1:] for w in words[1:] if w.startswith("-") and not w.startswith("--"))
    longs = [w for w in words[1:] if w.startswith("--")]
    if ("r" in flags.lower() or "--recursive" in longs) and ("f" in flags or "--force" in longs):
        print("Blocked: rm -rf. Delete files one by one, or ask me first.", file=sys.stderr)
        sys.exit(2)  # exit 2 denies the tool call
sys.exit(0)
