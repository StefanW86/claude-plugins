"""Gibt die nächste freie Plan-/Spec-Nummer (NNNN) für das Projekt im Arbeitsordner aus.

Vergeben ist jede Nummer unter docs/plans/ und docs/specs/ in einem Worktree (auch uncommittet) oder in der
Historie eines lokalen bzw. Remote-Branches, damit ein noch nicht gemergter Branch seine Nummer behält. Vorher wird
origin geholt (ohne Rückfrage nach Zugangsdaten; schlägt es fehl, zählt der lokale Stand). Ohne Git zählt nur der
Arbeitsordner.
"""
import os
import re
import subprocess

DIRS = ("docs/plans", "docs/specs")
IN_TREE = re.compile(r"^docs/(?:plans|specs)/(\d{4})-")
NAME = re.compile(r"^(\d{4})-")


def git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", errors="replace", timeout=8,
                           stdin=subprocess.DEVNULL, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.splitlines() if r.returncode == 0 else None


def in_folders(roots):
    for root in roots:
        for d in DIRS:
            try:
                names = os.listdir(os.path.join(root, d))
            except OSError:
                continue
            yield from (int(m.group(1)) for m in map(NAME.match, names) if m)


def in_history():
    paths = git("log", "--all", "--name-only", "--format=", "--", *(":/" + d for d in DIRS)) or []
    return (int(m.group(1)) for m in map(IN_TREE.match, paths) if m)


def main():
    worktrees = git("worktree", "list", "--porcelain")
    roots = [line[9:] for line in worktrees if line.startswith("worktree ")] if worktrees else [os.getcwd()]
    if worktrees and git("remote", "get-url", "origin") is not None:
        git("fetch", "--quiet", "origin")
    used = set(in_folders(roots)) | set(in_history() if worktrees else ())
    print(f"{max(used, default=0) + 1:04d}")


if __name__ == "__main__":
    main()
