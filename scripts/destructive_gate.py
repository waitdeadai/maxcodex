#!/usr/bin/env python3
"""maxcodex destructive PreToolUse gate for Codex CLI. Deterministic, no LLM.

Blocks irreversible Bash commands; EXEMPTS pure-display `echo`/`printf` that merely
mentions one (the false-positive fix from llm-dark-patterns). Reads the Codex hook
event JSON on stdin: {"tool_name": "Bash", "tool_input": {"command": "..."}}.
Exit 2 = block the tool call. Exit 0 = allow.
"""
import json
import re
import sys

DESTRUCTIVE = [
    r'\brm\s+-[rf]{1,2}\b', r'\bgit\s+push\s+(--force\b|-f\b)', r'\bDROP\s+(TABLE|DATABASE)\b',
    r'\bmkfs\b', r'\bdd\s+if=', r':\(\)\s*\{\s*:\s*\|\s*:', r'>\s*/dev/sd', r'\bgit\s+reset\s+--hard\b.*origin',
]


def is_pure_display(cmd: str) -> bool:
    # echo/printf of literal args with no way to execute or redirect -> cannot be destructive
    return bool(re.match(r'^\s*(echo|printf)(\s|$)', cmd)) and not re.search(r'[|&;<>`]|\$\(', cmd)


def is_destructive(cmd: str):
    if is_pure_display(cmd):
        return None
    for pat in DESTRUCTIVE:
        if re.search(pat, cmd, re.IGNORECASE):
            return pat
    return None


def main(argv=None) -> int:
    if argv and '--selftest' in argv:
        return _selftest()
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # fail-open on malformed input
    if data.get('tool_name') != 'Bash':
        return 0
    cmd = (data.get('tool_input') or {}).get('command', '')
    hit = is_destructive(cmd)
    if hit:
        print(f"[maxcodex] BLOCKED destructive command (matched {hit!r}). "
              f"Use a safer path, or run it yourself after review.", file=sys.stderr)
        return 2
    return 0


def _selftest() -> int:
    assert is_destructive('rm -rf /tmp/x')
    assert is_destructive('git push --force origin main')
    assert is_destructive('git push -f')
    assert is_destructive('echo hi && rm -rf /x')          # chained -> not pure-display -> caught
    assert is_destructive('ls -la') is None
    assert is_destructive("echo 'remember: never git push --force'") is None  # pure-display exempt
    assert is_destructive('printf "%s\\n" "rm -rf /"') is None                 # pure-display exempt
    print("destructive_gate selftest OK")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
