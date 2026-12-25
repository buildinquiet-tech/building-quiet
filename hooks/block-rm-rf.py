#!/usr/bin/env python3
"""PreToolUse hook: refuse `rm -rf` (and -fr, -r -f) before the Bash command runs.

Blocks this command only. Other ways to delete still need their own rule.
Settings: {"hooks": {"PreToolUse": [{"matcher": "Bash",
  "hooks": [{"type": "command", "command": "python3 hooks/block-rm-rf.py"}]}]}}
"""
import json, re, sys

cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
if re.search(r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|-r\s+-f|-f\s+-r)\b", cmd):
    print("Blocked: rm -rf. Delete files one by one, or ask me first.", file=sys.stderr)
    sys.exit(2)  # exit 2 denies the tool call
sys.exit(0)
