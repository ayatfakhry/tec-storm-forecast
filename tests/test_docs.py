"""Numbers in the documents must match the files that produced them."""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*p):
    with open(os.path.join(ROOT, *p)) as fh:
        return fh.read()


def table_rows(text):
    return {m.group(1).strip(): (m.group(2), m.group(3))
            for m in re.finditer(r"^\| ([^|]+) \| ([0-9.]+) \| ([0-9.]+) \|$", text, re.M)}


def test_readme_v1_table_matches_archived_v1_tables():
    text = read("README.md")
    section = text[text.index("### Version 1 numbers"):]
    # stop at the next level-2 heading, so later sections' tables are not counted
    section = section[:section.index("\n## ")]
    readme = table_rows(section)
    v1 = table_rows(read("results", "v1", "tables.md").split("## Table 2")[0])
    assert len(readme) == 8
    for name, vals in readme.items():
        assert v1[name] == vals, name


def test_readme_test_count_matches_suite():
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q",
                          "-p", "no:cacheprovider", os.path.join(ROOT, "tests")],
                         capture_output=True, text=True, cwd=ROOT).stdout
    n = int(re.search(r"(\d+) tests? collected", out).group(1))
    readme = read("README.md")
    assert f"{n} tests on synthetic data" in readme and f"# {n} tests" in readme
    assert f"{n} tests on synthetic data" in read("CHANGELOG.md")


def test_changelog_evidence_matches_review_script():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "review", "evidence.py")],
                         capture_output=True, text=True, check=True).stdout
    changelog = read("CHANGELOG.md")
    m1 = re.search(r"m1: .* (\d+) issued after train_end, (\d+) inside May", out)
    m2 = re.search(r"m2: .* (\d+) issued after train_end", out)
    ph = re.search(r"([0-9.]+)% of \(issue, lead\) cells differ.*?\|Dst\|>=30: (\d+)", out)
    assert f"{int(m1.group(1)):,}" in changelog and f"{int(m2.group(1)):,}" in changelog
    assert f"Both got {m1.group(2)} issues" in changelog
    assert f"{ph.group(1)} %" in changelog and f"{ph.group(2)} \"quiet\"" in changelog


def test_no_v1_headline_left_in_documents():
    for doc in ("README.md", "index.md", os.path.join("paper", "paper.md")):
        text = read(doc)
        assert "It keeps its skill" not in text
        assert "Liu, L., Morton, Y. T. J., and Wu" not in text
        assert "IGS combined GIM" not in text
