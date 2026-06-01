# maxcodex

**The claudemax discipline, ported to the OpenAI Codex CLI — steered for effective autonomous work.**

claudemax is a Claude-Code harness (skills, Agent-Teams, Max-plan). maxcodex ports its *operating
discipline + deterministic enforcement* onto Codex CLI's real 2026 mechanisms (verified against
[Codex docs](https://developers.openai.com/codex/config-reference) + working adapters): `config.toml`
+ layered profiles, `AGENTS.md` (the Linux-Foundation cross-tool standard), `hooks.json` (same event
schema as Claude Code), and `prompts/`. Lean by design — config + AGENTS.md + hooks + prompts + two
~70-line gates, no runtime reimplementation.

## What you get

- **`AGENTS.md`** — the operating brain: spec-first, reuse-before-write, autonomous loop,
  verify-before-done, no false success, stop-on-real-blocker.
- **`config/maxcodex.config.toml`** — base + a `[profiles.auto]` for long unattended runs
  (`codex --profile auto`) and a strict `[profiles.ci]`.
- **`hooks/hooks.json`** — two deterministic, no-LLM gates (exit 2 = block):
  - `PreToolUse` → `destructive_gate.py`: blocks irreversible Bash (recursive delete, force-push,
    `DROP`, disk writes), but **exempts pure-display `echo`/`printf`** that only mentions one.
  - `Stop` → `novibes_gate.py`: blocks a completion claim with **no verifiable evidence** — keeps
    autonomous runs honest. Infinite-loop guarded.
- **`prompts/{spec,goal,verify}.md`** — the pipeline as Codex prompts.

## Install

```bash
./install.sh            # installs into ~/.codex (or $CODEX_HOME); never clobbers your config
codex --profile auto    # autonomous runs with the gates active
```

The installer is idempotent and prints merge guidance instead of overwriting an existing
`config.toml` / `hooks.json` / `AGENTS.md`.

## Why autonomy is safe here

Full autonomy (`approval_policy = "never"`) is normally risky. maxcodex makes it safe by replacing
human approval prompts with **deterministic OS-boundary gates**: nothing irreversible runs, and the
agent can't stop on a hollow "done." The guardrail is code, not vigilance.

## Verified

`python3 -m pytest -q` → gates (block/allow), `config.toml` valid TOML with `[profiles.auto]`,
`hooks.json` wires both gates, and `install.sh` lands a working tree in a temp `$CODEX_HOME` with
the hook path resolved.

## Honest limits / non-goals

- **No parallel Agent-Teams fan-out** — Codex autonomy is single-agent + MCP; claudemax's Mode-B
  multi-agent orchestration is Claude-Code-specific and is explicitly out of scope.
- The `Stop` payload field for the final message **varies by Codex version**; `novibes_gate.py`
  reads several likely fields and fails open — confirm against your version's hook payload.
- **Not yet validated inside a live `codex` session** here (no Codex session/key in the build env);
  gates + manifests + install are verified, in-session hook firing is the open check.
- Pin your Codex model in `config.toml` yourself — it's intentionally not hardcoded.

License: Apache-2.0.
