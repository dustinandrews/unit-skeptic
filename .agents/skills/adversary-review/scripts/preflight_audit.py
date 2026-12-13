#!/usr/bin/env python3
"""Preflight constitution, secret-hygiene, and test-suite audit for a target repo.

Stdlib-only CLI matching Constitution IV (text/JSON on stdout, errors on stderr).
"""
import argparse
import json
import os
import re
import subprocess
import sys

SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "dist", "build", ".scratch",
}

SECRET_PATTERNS = [
    ("openrouter_key", re.compile(r"sk-or-v1-[0-9a-zA-Z]{32,}")),
    ("openai_key", re.compile(r"sk-proj-[0-9a-zA-Z_-]{32,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA|EC|OPENSSH|DSA) PRIVATE KEY-----")),
]


def _check_gitignore_has_env(target_dir):
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if ".gitignore" in files:
            content = open(os.path.join(root, ".gitignore"), encoding="utf-8", errors="ignore").read()
            for line in content.splitlines():
                stripped = line.strip()
                if stripped in (".env", ".env*", "*.env", "/.env"):
                    return True
    return False


def _tracked_env_files(target_dir):
    if not os.path.isdir(os.path.join(target_dir, ".git")):
        return []
    proc = subprocess.run(
        ["git", "ls-files"],
        cwd=target_dir,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return []
    hits = []
    for path in proc.stdout.splitlines():
        base = os.path.basename(path)
        if base == ".env" or (base.endswith(".env") and not base.endswith(".env.example")):
            hits.append(path)
    return hits


def _scan_secrets(target_dir, tracked_env_files):
    hits = []
    tracked_env_set = set(tracked_env_files)
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in sorted(files):
            if fname.endswith((".pyc", ".png", ".jpg", ".gif", ".ico", ".woff", ".woff2", ".pdf")):
                continue
            full = os.path.join(root, fname)
            rel = os.path.relpath(full, target_dir)
            # Local gitignored .env files are expected to hold dev keys;
            # committed .env files are already flagged by _tracked_env_files.
            if (fname == ".env" or fname.endswith(".env")) and rel not in tracked_env_set:
                continue
            try:
                text = open(full, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    hits.append({"path": rel, "pattern": label})
    return hits


def _run_pytest_check(target_dir, src_rel, tests_rel, python_bin):
    tests_path = os.path.join(target_dir, tests_rel)
    if not os.path.exists(tests_path):
        return None, f"tests directory not found at {tests_rel}"
    py = python_bin or sys.executable
    env = dict(os.environ)
    src_path = os.path.join(target_dir, src_rel)
    if os.path.isdir(src_path):
        env["PYTHONPATH"] = os.path.abspath(src_path) + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(
        [py, "-m", "pytest", tests_rel, "-q", "-p", "no:cacheprovider"],
        cwd=target_dir,
        env=env,
        capture_output=True,
        text=True,
    )
    summary = (proc.stdout or proc.stderr or "").strip().splitlines()
    last_line = summary[-1] if summary else f"exit {proc.returncode}"
    return proc.returncode == 0, last_line


def run_audit(target_dir, src_rel="src", tests_rel="tests", python=None, run_tests=True):
    """Run mechanical preflight checks against target_dir and return a report dict."""
    target_dir = os.path.abspath(target_dir)
    tech_stack_exists = os.path.isfile(os.path.join(target_dir, "TECH_STACK.md"))
    env_ignored = _check_gitignore_has_env(target_dir)
    tracked_env = _tracked_env_files(target_dir)
    secret_hits = _scan_secrets(target_dir, tracked_env)

    tests_green = None
    tests_summary = "skipped"
    if run_tests:
        tests_green, tests_summary = _run_pytest_check(target_dir, src_rel, tests_rel, python)

    passed = (
        tech_stack_exists
        and not tracked_env
        and not secret_hits
        and (tests_green is not False)
    )
    return {
        "target": target_dir,
        "tech_stack_exists": tech_stack_exists,
        "env_ignored": env_ignored,
        "tracked_env_files": tracked_env,
        "secret_hits": secret_hits,
        "tests_green": tests_green,
        "tests_summary": tests_summary,
        "passed": passed,
    }


def _format_human(report):
    lines = [
        f"Target: {report['target']}",
        f"TECH_STACK.md present: {'yes' if report['tech_stack_exists'] else 'NO'}",
        f".env gitignored: {'yes' if report['env_ignored'] else 'no'}",
        f"Tracked .env files: {len(report['tracked_env_files'])}",
        f"Secret pattern hits: {len(report['secret_hits'])}",
        f"Tests green: {report['tests_green']} ({report['tests_summary']})",
        f"Preflight passed: {'yes' if report['passed'] else 'NO'}",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="preflight_audit")
    ap.add_argument("--target", required=True, help="path to target repository")
    ap.add_argument("--src-rel", default="src", help="relative source directory (default src)")
    ap.add_argument("--tests-rel", default="tests", help="relative tests directory (default tests)")
    ap.add_argument("--python", default=None, help="python interpreter for pytest")
    ap.add_argument("--skip-tests", action="store_true", help="skip pytest baseline check")
    ap.add_argument("--json", action="store_true", help="emit JSON on stdout")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.target):
        print(f"preflight_audit: target directory not found, {args.target}", file=sys.stderr)
        return 2

    report = run_audit(
        args.target,
        src_rel=args.src_rel,
        tests_rel=args.tests_rel,
        python=args.python,
        run_tests=not args.skip_tests,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(_format_human(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
