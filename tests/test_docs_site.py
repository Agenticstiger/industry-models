"""The generated pages of the documentation site are produced by tools/docs_site.py and must not drift."""

import importlib.util
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("docs_site", ROOT / "tools" / "docs_site.py")
docs_site = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(docs_site)


def test_generation_is_deterministic():
    assert docs_site.build_pages(ROOT) == docs_site.build_pages(ROOT)


def test_every_pack_in_the_index_has_a_page():
    pages = docs_site.build_pages(ROOT)
    for p in json.loads((ROOT / "pack-index.json").read_text(encoding="utf-8"))["packs"]:
        assert f"docs/src/packs/{p['name']}.md" in pages
        assert f"](./{p['name']}.md)" in pages["docs/src/packs/index.md"]
    assert "docs/src/reference/release-notes.md" in pages


def test_health_care_says_it_is_not_for_clinical_decisions():
    assert "## Not for clinical decisions\n" in (ROOT / "health-care" / "README.md").read_text(encoding="utf-8")
    assert "not for clinical decisions" in (ROOT / "health-care" / "pack.yaml").read_text(encoding="utf-8")
    page = docs_site.build_pages(ROOT)["docs/src/packs/health-care.md"]
    assert page.index("> **Not for clinical decisions.**") < page.index("## At a glance")


def test_home_page_counts_match_the_index():
    """The home page quotes the totals by hand; they must equal pack-index.json."""
    packs = json.loads((ROOT / "pack-index.json").read_text(encoding="utf-8"))["packs"]
    home = (ROOT / "docs" / "src" / "README.md").read_text(encoding="utf-8")
    assert f"{len(packs)} industry packs" in home
    assert f"{sum(p['products'] for p in packs):,} data-product contracts" in home
    assert f"{sum(len(p['useCases']) for p in packs):,} use cases" in home


def test_every_page_is_marked_as_generated():
    for text in docs_site.build_pages(ROOT).values():
        assert docs_site.MARK in text


def test_relative_readme_links_become_github_urls():
    page = docs_site.build_pages(ROOT)["docs/src/packs/health-care.md"]
    assert "](use-case-research/README.md)" not in page
    assert f"]({docs_site.BLOB}health-care/use-case-research/README.md)" in page


def test_check_passes_after_write(tmp_path):
    root = _scratch_root(tmp_path)
    assert docs_site.main(["--write", "--root", str(root)]) == 0
    assert docs_site.main(["--check", "--root", str(root)]) == 0


def test_stale_page_fails_check(tmp_path):
    root = _scratch_root(tmp_path)
    docs_site.main(["--write", "--root", str(root)])
    page = root / "docs" / "src" / "packs" / "health-care.md"
    page.write_text(page.read_text(encoding="utf-8").replace("| Use cases | 131 |", "| Use cases | 132 |", 1), encoding="utf-8")
    assert docs_site.main(["--check", "--root", str(root)]) == 1
    assert docs_site.main(["--write", "--root", str(root)]) == 0
    assert docs_site.main(["--check", "--root", str(root)]) == 0


def test_missing_page_fails_check(tmp_path):
    root = _scratch_root(tmp_path)
    docs_site.main(["--write", "--root", str(root)])
    (root / "docs" / "src" / "reference" / "release-notes.md").unlink()
    assert docs_site.main(["--check", "--root", str(root)]) == 1


def _scratch_root(tmp_path):
    """A scratch repository: symlinks to the real files, but its own docs/ tree, so tests never edit the real pages."""
    for entry in ROOT.iterdir():
        if entry.name in ("docs", ".git"):
            continue
        (tmp_path / entry.name).symlink_to(entry)
    (tmp_path / "docs" / "src").mkdir(parents=True)
    shutil.copytree(ROOT / "docs" / "src" / "packs", tmp_path / "docs" / "src" / "packs", ignore=shutil.ignore_patterns("*.md"))
    return tmp_path
