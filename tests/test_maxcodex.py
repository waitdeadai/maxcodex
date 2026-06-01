import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import destructive_gate as dg  # noqa: E402
import novibes_gate as nv      # noqa: E402


# ── gates ───────────────────────────────────────────────────────
def test_destructive_blocks_real_allows_display():
    assert dg.is_destructive("rm -rf /tmp/x")
    assert dg.is_destructive("git push --force origin main")
    assert dg.is_destructive("echo hi && rm -rf /x")              # chained -> caught
    assert dg.is_destructive("ls -la") is None
    assert dg.is_destructive("echo 'never git push --force'") is None  # pure-display exempt


def test_novibes_blocks_hollow_allows_evidenced():
    assert nv.verdict("All done, everything works!") == "block"
    assert nv.verdict("Task complete.") == "block"
    assert nv.verdict("Done. Ran `pytest` -> 12 passed; wrote ./out/x.json") == "allow"
    assert nv.verdict("Here is the plan, no changes yet.") == "allow"


# ── manifests ───────────────────────────────────────────────────
def test_config_is_valid_toml_with_auto_profile():
    import tomllib
    cfg = tomllib.load(open(ROOT / "config" / "maxcodex.config.toml", "rb"))
    assert "profiles" in cfg and "auto" in cfg["profiles"]
    assert cfg["profiles"]["auto"]["approval_policy"] == "never"


def test_hooks_json_valid_and_wires_both_gates():
    h = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]
    assert "PreToolUse" in h and "Stop" in h
    assert h["PreToolUse"][0]["hooks"][0]["type"] == "command"
    assert "destructive_gate" in h["PreToolUse"][0]["hooks"][0]["command"]
    assert "novibes_gate" in h["Stop"][0]["hooks"][0]["command"]


# ── install (C7): dry-run into a temp CODEX_HOME ────────────────
def test_install_into_temp_codex_home(tmp_path):
    env = {"CODEX_HOME": str(tmp_path), "HOME": str(tmp_path), "PATH": __import__("os").environ["PATH"]}
    subprocess.run(["bash", str(ROOT / "install.sh")], check=True, capture_output=True, env=env)
    assert (tmp_path / "maxcodex/scripts/destructive_gate.py").exists()
    assert (tmp_path / "maxcodex/scripts/novibes_gate.py").exists()
    assert (tmp_path / "prompts/goal.md").exists()
    assert (tmp_path / "config.toml").exists()
    assert (tmp_path / "AGENTS.md").exists()
    hooks = json.loads((tmp_path / "hooks.json").read_text())
    # placeholder resolved to a real path
    cmd = hooks["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    assert "__MAXCODEX_DIR__" not in cmd and str(tmp_path) in cmd
