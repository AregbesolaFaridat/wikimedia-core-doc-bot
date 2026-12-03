#!/usr/bin/env python3
"""Propose conservative Markdown documentation formatting changes."""
from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path

SKIP_DIRS = {".git", "vendor", "node_modules", "dist", "build", "coverage"}


def run(*args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=check)


def markdown_files(repo_dir: Path):
    for path in sorted(repo_dir.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.relative_to(repo_dir).parts):
            continue
        if path.is_file():
            yield path


def normalize(path: Path) -> tuple[str, str]:
    original = path.read_text(encoding="utf-8")
    lines = original.splitlines()
    updated = "\n".join(line.rstrip() for line in lines).rstrip("\n") + "\n"
    return original, updated


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-dir", required=True, type=Path)
    parser.add_argument("--branch", default="master")
    parser.add_argument("--max-files", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo = args.repo_dir.resolve()
    if not (repo / ".git").exists():
        raise SystemExit(f"Not a Git repository: {repo}")
    if args.max_files < 1:
        raise SystemExit("--max-files must be positive")

    changed: list[Path] = []
    for path in markdown_files(repo):
        original, updated = normalize(path)
        if original != updated:
            changed.append(path)
            if not args.dry_run:
                path.write_text(updated, encoding="utf-8")
            if len(changed) >= args.max_files:
                break

    print(f"Candidate files: {len(changed)}")
    for path in changed:
        print(path.relative_to(repo))

    if args.dry_run or not changed:
        if not changed:
            print("No documentation formatting changes found.")
        else:
            print("Dry run: no files changed.")
        return 0

    run("git", "config", "user.name", "Wikimedia Documentation Bot", cwd=repo)
    run("git", "config", "user.email", "wikimedia-doc-bot@users.noreply.github.com", cwd=repo)
    run("git", "add", "--", *[str(p.relative_to(repo)) for p in changed], cwd=repo)
    run("git", "commit", "-m", "docs: normalize Markdown whitespace", cwd=repo)

    remote = os.environ.get("GERRIT_SSH_URL")
    if not remote:
        raise SystemExit("GERRIT_SSH_URL is required for a non-dry run")
    pushed = run("git", "push", remote, f"HEAD:refs/for/{args.branch}", cwd=repo)
    print(pushed.stdout or pushed.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
