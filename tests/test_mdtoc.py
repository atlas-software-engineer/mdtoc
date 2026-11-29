"""Tests du CLI mdtoc."""
from mdtoc.cli import main
from mdtoc.core import build_toc, extract_headings, is_up_to_date, slugify, update_content


def test_extract_simple():
    assert extract_headings(["# Titre", "## Sous"]) == [(1, "Titre"), (2, "Sous")]


def test_ignore_code():
    lines = ["```", "# Faux", "```", "# Vrai"]
    assert extract_headings(lines) == [(1, "Vrai")]


def test_slugify():
    assert slugify("Hello World", {}) == "hello-world"


def test_slugify_doublons():
    seen: dict = {}
    assert slugify("Titre", seen) == "titre"
    assert slugify("Titre", seen) == "titre-1"


def test_build_toc():
    toc = build_toc([(1, "A"), (2, "B")])
    assert toc.splitlines() == ["- [A](#a)", "  - [B](#b)"]


def test_insere():
    txt, changed = update_content("# Hello\n")
    assert changed and "- [Hello](#hello)" in txt


def test_maj():
    old = "<!-- mdtoc:start -->\nold\n<!-- mdtoc:end -->\n\n# Nouveau\n"
    txt, changed = update_content(old)
    assert changed and "Nouveau" in txt


def test_idempotent():
    txt, _ = update_content("# Hello\n")
    second, changed = update_content(txt)
    assert not changed and second == txt


def test_not_uptodate():
    assert not is_up_to_date("# Hello\n")


def test_cli_reecrit(tmp_path):
    f = tmp_path / "R.md"
    f.write_text("# Hello\n", encoding="utf-8")
    assert main([str(f)]) == 0
    assert "- [Hello](#hello)" in f.read_text(encoding="utf-8")


def test_cli_check(tmp_path):
    f = tmp_path / "R.md"
    f.write_text("# Hello\n", encoding="utf-8")
    assert main(["--check", str(f)]) == 1
    assert main([str(f)]) == 0
    assert main(["--check", str(f)]) == 0
