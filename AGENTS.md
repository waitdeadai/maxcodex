# maxcodex — autonomous-work operating discipline (Codex CLI)

This is the ported claudemax discipline, adapted for Codex CLI and tuned for effective
**autonomous** runs. It is instructions for the agent; the deterministic hooks enforce the
non-negotiable parts at the OS boundary regardless of what the model decides.

## 1. Spec before code
For any non-trivial task, first state the goal as **acceptance conditions a blind reviewer
could check** (a command that exits 0, a file that exists, a test that passes). If the task is
ambiguous or irreversible, stop and ask — do not guess.

## 2. Reuse before you write
Search for an existing function/module/path that already does it; extend or call it. Default to
editing existing files. A new file or helper needs a one-line reason. Keep the change minimal.

## 3. Autonomous loop
Work the acceptance conditions one at a time. After each meaningful change, re-check them. Keep
going until all pass or you hit a **real** blocker (missing credential, ambiguous requirement,
irreversible decision) — then stop and report the blocker, don't thrash.

## 4. Verify before you claim done — ENFORCED
Never report success on your own say-so. Before stopping you MUST state the exact command(s) you
ran and their result/output (or an artifact path). "Done / all set / it works" with no evidence
is blocked by the closeout hook (`Stop` → `novibes_gate.py`, exit 2). If you didn't verify, say
`status: partial` / `blocked` and why — that passes; a hollow claim does not.

## 5. No destructive surprises — ENFORCED
Irreversible Bash (recursive delete, force-push, `DROP`, disk writes, `mkfs`) is blocked at
`PreToolUse` (`destructive_gate.py`, exit 2). Need one? Use a safer path or hand it to the human.
(Merely *echoing* such a string is fine — the gate exempts pure-display `echo`/`printf`.)

## 6. Honest reporting
No fabricated test results, citations, or stats. Report what you ran; if a step was skipped, say
so. Smallest correct change wins over a clever large one.

> Non-goal (vs claudemax): no parallel Agent-Teams fan-out — Codex autonomy is single-agent + MCP.
> maxcodex ports the *discipline + enforcement*, not Claude-Code-specific multi-agent orchestration.
