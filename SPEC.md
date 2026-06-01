# SPEC — maxcodex

Port the claudemax harness *philosophy* (spec-driven → autonomous goal loop → verify, with deterministic anti-dark-pattern enforcement) to the **OpenAI Codex CLI**, steered for effective autonomous work. NOT a 1:1 copy — claudemax is a Claude-Code TS/skills harness; maxcodex targets Codex CLI's real 2026 mechanisms (verified against developers.openai.com/codex + working examples): `~/.codex/config.toml` + layered profiles, `AGENTS.md`, `hooks.json` (same event schema as Claude Code), `prompts/`, MCP. Lean by design (cleanmax lesson): config + AGENTS.md + hooks + prompts + 2 deterministic gates + install — no TS-runtime reimplementation.

## Completion conditions
- **C1 config.** `config/maxcodex.config.toml` is valid TOML with a base config + an autonomous profile (`[profiles.auto]`) tuned for autonomous runs (model, sandbox/approval). verify: `python3 -c "import tomllib; tomllib.load(open(...,'rb'))"`.
- **C2 AGENTS.md.** Encodes the ported discipline: reuse-before-write, write a spec with checkable acceptance, autonomous-loop behavior, verify-before-done, no false-success, stop-on-real-blocker. verify: file exists + named sections present.
- **C3 hooks.json.** Valid JSON in Codex hook schema; wires a PreToolUse destructive gate + a Stop closeout gate. verify: `json.load` + schema keys (`hooks.PreToolUse`, `hooks.Stop`, each entry `type=command`).
- **C4 destructive gate.** `scripts/destructive_gate.py` deterministic: blocks real destructive Bash (exit 2), ALLOWS pure-display `echo`/`printf` that only mentions one (the false-positive fix), no LLM. verify: `--selftest` + demo.
- **C5 closeout (no-vibes) gate.** `scripts/novibes_gate.py` deterministic: at Stop, blocks a completion claim with no evidence; allows an evidenced closeout. verify: `--selftest`.
- **C6 prompts.** `prompts/{spec,goal,verify}.md` port the pipeline as Codex prompts. verify: files exist with frontmatter.
- **C7 install.** `install.sh` installs into `$CODEX_HOME` (default `~/.codex`): config/AGENTS/hooks/prompts; idempotent; never clobbers an existing config (merges/notes). verify: dry-run into a temp CODEX_HOME.
- **C8 tests.** verify: `python3 -m pytest -q` (or gate `--selftest`s) green.
- **C9 live.** Pushed to `waitdeadai/maxcodex`. verify: `gh api repos/waitdeadai/maxcodex/commits/main`.

Out of scope: porting claudemax's parallel Agent-Teams runtime (Codex autonomy is single-agent + MCP; Mode-B parallelism is Claude-Code-specific) — noted as a non-goal, not faked. Real autonomous-run validation inside Codex CLI needs a live `codex` session (deferred, honest).
