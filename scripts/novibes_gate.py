#!/usr/bin/env python3
"""maxcodex closeout gate for Codex CLI (Stop). Deterministic, no LLM.

Blocks a completion claim that carries no verifiable evidence; allows evidenced
closeouts (and anything that isn't a completion claim). Keeps autonomous runs
honest. Exit 2 = block (Codex keeps working). Infinite-loop guarded.

Codex Stop payload shape can vary, so it reads several likely fields for the final
assistant message (verify against developers.openai.com/codex/hooks for your version).
"""
import json
import re
import sys

CLAIM = re.compile(r'\b(all done|done|complete[d]?|finished|all set|everything works|task complete|successfully)\b', re.I)
EVIDENCE = re.compile(
    r'`[^`]+`'                                   # backticked command/output
    r'|\b(ran|executed|passed|exit code|returned|stdout|stderr|output)\b'
    r'|\b\d+\s+passed\b'
    r'|[\w./-]+\.[a-zA-Z]{2,6}\b',                # an artifact path
    re.I)


def final_message(d: dict) -> str:
    for k in ('last_assistant_message', 'message', 'assistant_message'):
        v = d.get(k)
        if isinstance(v, str) and v:
            return v
    r = d.get('response')
    if isinstance(r, dict):
        c = r.get('content')
        if isinstance(c, str):
            return c
        if isinstance(c, list):
            return " ".join(b.get('text', '') for b in c if isinstance(b, dict))
    return ""


def verdict(msg: str) -> str:
    if CLAIM.search(msg) and not EVIDENCE.search(msg):
        return "block"
    return "allow"


def main(argv=None) -> int:
    if argv and '--selftest' in argv:
        return _selftest()
    try:
        d = json.load(sys.stdin)
    except Exception:
        return 0
    if d.get('stop_hook_active'):
        return 0  # loop guard: second attempt -> let it stop
    if verdict(final_message(d)) == "block":
        print("[maxcodex] STOP BLOCKED: completion claim without verifiable evidence. "
              "State the exact command(s) run and their result/output (or an artifact path) "
              "before stopping — or report status: partial / blocked with the reason.", file=sys.stderr)
        return 2
    return 0


def _selftest() -> int:
    assert verdict("All done! Everything works now.") == "block"
    assert verdict("Done. Ran `pytest -q` -> 12 passed; wrote ./out/result.json.") == "allow"
    assert verdict("Here is the plan; I have not made any changes yet.") == "allow"
    assert verdict("Task complete.") == "block"
    assert verdict("Finished — see src/app.py and the green CI run.") == "allow"
    print("novibes_gate selftest OK")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
