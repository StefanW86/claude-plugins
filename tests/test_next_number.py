"""Tests für next-number.py (nächste freie Plan-/Spec-Nummer). Ausführen: python -m unittest discover tests"""
import os
import subprocess
import sys
import tempfile
import unittest

from helpers import ROOT, git, make_repo

SCRIPT = os.path.join(ROOT, "plugins", "stefan", "scripts", "next-number.py")


def touch(base, *names):
    for name in names:
        path = os.path.join(base, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").close()


class NextNumberTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = os.path.realpath(self.tmp.name)
        self.repo = make_repo(os.path.join(self.base, "App"))

    def tearDown(self):
        self.tmp.cleanup()

    def commit(self, *names, branch=None):
        if branch:
            git(self.repo, "switch", "-q", "-c", branch)
        touch(self.repo, *names)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "docs")
        if branch:
            git(self.repo, "switch", "-q", "main")

    def next_number(self, cwd=None):
        r = subprocess.run([sys.executable, SCRIPT], cwd=cwd or self.repo, capture_output=True, encoding="utf-8",
                           timeout=10)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_leeres_repo_beginnt_bei_0001(self):
        self.assertEqual(self.next_number(), "0001")

    def test_ohne_git_zaehlt_nur_der_ordner(self):
        plain = os.path.join(self.base, "plain")
        touch(plain, "docs/plans/0002-a.md")
        self.assertEqual(self.next_number(plain), "0003")

    def test_plans_und_specs_der_arbeitskopie(self):
        self.commit("docs/plans/0003-a.md")
        touch(self.repo, "docs/specs/0004-b.md")  # uncommittet
        self.assertEqual(self.next_number(), "0005")

    def test_nicht_gemergter_branch_behaelt_seine_nummer(self):
        self.commit("docs/plans/0004-a.md")
        self.commit("docs/plans/0005-b.md", "docs/specs/0005-b/T01.md", branch="feature/0005-b")
        self.assertEqual(self.next_number(), "0006")

    def test_remote_branch(self):
        self.commit("docs/plans/0001-a.md")
        self.commit("docs/specs/0007-c.md", branch="tmp")
        git(self.repo, "update-ref", "refs/remotes/origin/feature/0007-c", "tmp")
        git(self.repo, "branch", "-q", "-D", "tmp")
        self.assertEqual(self.next_number(), "0008")

    def test_holt_vorher_origin(self):
        self.commit("docs/plans/0001-a.md")
        origin = os.path.join(self.base, "origin.git")
        git(self.base, "clone", "-q", "--bare", self.repo, origin)
        git(self.repo, "remote", "add", "origin", origin)
        other = os.path.join(self.base, "other")  # zweiter Rechner
        git(self.base, "clone", "-q", origin, other)
        git(other, "switch", "-q", "-c", "feature/0002-b")
        touch(other, "docs/plans/0002-b.md")
        git(other, "add", "-A")
        git(other, "commit", "-q", "-m", "plan")
        git(other, "push", "-q", "-u", "origin", "feature/0002-b")
        self.assertEqual(self.next_number(), "0003")

    def test_uncommitteter_plan_in_anderem_worktree(self):
        self.commit("docs/plans/0001-a.md")
        wt = os.path.join(self.base, "App-wt")
        git(self.repo, "worktree", "add", "-q", "-b", "feature/x", wt)
        touch(wt, "docs/plans/0009-x.md")
        self.assertEqual(self.next_number(), "0010")

    def test_aus_unterordner(self):
        self.commit("docs/plans/0002-a.md", "src/app/x.txt")
        self.assertEqual(self.next_number(os.path.join(self.repo, "src", "app")), "0003")

    def test_andere_dateien_und_branchnamen_zaehlen_nicht(self):
        self.commit("docs/plans/0001-a.md", "docs/plans/README.md", "docs/audit/2026-11-30-audit.md",
                    "src/9999-x.txt")
        self.commit("src/y.txt", branch="feature/1234-ticket")
        self.assertEqual(self.next_number(), "0002")


if __name__ == "__main__":
    unittest.main()
