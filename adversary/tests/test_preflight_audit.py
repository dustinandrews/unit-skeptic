"""Tests for the adversary-review skill preflight audit script."""
import importlib.util
import json
import os
import subprocess

SCRIPT_PATH = os.path.normpath(os.path.join(
    os.path.dirname(__file__),
    "..", "..", ".agents", "skills", "adversary-review", "scripts", "preflight_audit.py",
))


def _load_module():
    spec = importlib.util.spec_from_file_location("preflight_audit", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_preflight_audit_passes_clean_repo(tmp_path):
    mod = _load_module()
    (tmp_path / "TECH_STACK.md").write_text("# Tech Stack\nPython 3.12\n")
    (tmp_path / ".gitignore").write_text(".env\n__pycache__/\n")
    src = tmp_path / "src"
    src.mkdir()
    (src / "app.py").write_text("def add(a, b):\n    return a + b\n")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_app.py").write_text("from app import add\ndef test_add():\n    assert add(1, 2) == 3\n")

    report = mod.run_audit(str(tmp_path), run_tests=True, python=None)
    assert report["tech_stack_exists"] is True
    assert report["env_ignored"] is True
    assert report["tracked_env_files"] == []
    assert report["secret_hits"] == []
    assert report["tests_green"] is True
    assert report["passed"] is True


def test_preflight_audit_allows_gitignored_local_dotenv(tmp_path):
    mod = _load_module()
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    (tmp_path / "TECH_STACK.md").write_text("# Tech Stack\n")
    (tmp_path / ".gitignore").write_text(".env\n")
    (tmp_path / ".env").write_text("OPENROUTER_API_KEY=sk-or-v1-" + "c" * 64 + "\n")
    subprocess.run(["git", "add", "TECH_STACK.md", ".gitignore"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, check=True, capture_output=True)

    report = mod.run_audit(str(tmp_path), run_tests=False)
    assert report["tracked_env_files"] == []
    assert report["secret_hits"] == []
    assert report["passed"] is True


def test_preflight_audit_flags_missing_tech_stack_and_secret_leak(tmp_path):
    mod = _load_module()
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, check=True)
    (tmp_path / ".env").write_text("OPENROUTER_API_KEY=sk-or-v1-" + "a" * 64 + "\n")
    (tmp_path / "app.py").write_text("KEY = 'sk-or-v1-" + "b" * 64 + "'\n")
    subprocess.run(["git", "add", ".env", "app.py"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, check=True, capture_output=True)

    report = mod.run_audit(str(tmp_path), run_tests=False)
    assert report["tech_stack_exists"] is False
    assert ".env" in report["tracked_env_files"]
    assert len(report["secret_hits"]) >= 1
    assert report["passed"] is False


def test_preflight_audit_cli_json_output(tmp_path, capsys):
    mod = _load_module()
    (tmp_path / "TECH_STACK.md").write_text("# Stack\n")
    (tmp_path / ".gitignore").write_text(".env\n")
    rc = mod.main(["--target", str(tmp_path), "--skip-tests", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["passed"] is True
