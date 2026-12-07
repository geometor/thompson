"""Publication-grade 1917 Cambridge title parity and RST heading hygiene tests."""

from __future__ import annotations

import json
import re
from pathlib import Path

from geometor.thompson.units_data import UNITS

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCSRC = REPO_ROOT / "docsrc"
DOC_BOOK = DOCSRC / "growth_and_form"
STRUCTURE_MAP = REPO_ROOT / "resources" / "growth_and_form" / "structure_map.json"

# Verbatim chapter titles from Sir D'Arcy Wentworth Thompson, *On Growth and Form*
# (Cambridge: At the University Press, First Edition, 1917; Contents p. vii & chapter openers).
EXPECTED_1917_CHAPTER_TITLES: dict[str, str] = {
    "ch_01": "Chapter I: Introductory",
    "ch_02": "Chapter II: On Magnitude",
    "ch_03": "Chapter III: The Rate of Growth",
    "ch_04": "Chapter IV: On the Internal Form and Structure of the Cell",
    "ch_05": "Chapter V: The Forms of Cells",
    "ch_06": "Chapter VI: A Note on Adsorption",
    "ch_07": "Chapter VII: The Forms of Tissues, or Cell-Aggregates",
    "ch_08": "Chapter VIII: The Forms of Tissues, or Cell-Aggregates (continued)",
    "ch_09": "Chapter IX: On Concretions, Spicules, and Spicular Skeletons",
    "ch_10": "Chapter X: A Parenthetic Note on Geodetics",
    "ch_11": "Chapter XI: The Logarithmic Spiral",
    "ch_12": "Chapter XII: The Spiral Shells of the Foraminifera",
    "ch_13": "Chapter XIII: The Shapes of Horns, and of Teeth or Tusks: with a Note on Torsion",
    "ch_14": "Chapter XIV: On Leaf-Arrangement, or Phyllotaxis",
    "ch_15": "Chapter XV: On the Shapes of Eggs, and of Certain Other Hollow Structures",
    "ch_16": "Chapter XVI: On Form and Mechanical Efficiency",
    "ch_17": "Chapter XVII: On the Theory of Transformations, or the Comparison of Related Forms",
}

_FORBIDDEN_H1_RE = re.compile(
    r":math:"
    r"|\bPrefatory\s+Note\b"
    r"|\bEpigraphs?\b"
    r"|\((?:1917|1942|Cambridge|Folio\s+\d{4}|pp?\.\s*\d)"
    r"|^(?:AI\s+SUMMARY|TRANSLATION\s+NOTES|CHAPTER\s+[IVXLC]+)\b"
)

_UNDERLINE_CHARS = set("=-~^\"'`+#*")


def _extract_meta_and_h1(rst_path: Path) -> tuple[dict[str, str], str]:
    """Return ``(frontmatter_dict, top_h1_title)`` from an RST document."""
    lines = rst_path.read_text(encoding="utf-8").splitlines()
    meta: dict[str, str] = {}
    for ln in lines[:40]:
        s = ln.strip()
        if not s:
            if meta:
                break
            continue
        m = re.match(r"^:([a-zA-Z0-9_-]+):\s*(.*)$", s)
        if m:
            meta[m.group(1)] = m.group(2).strip()
        elif meta:
            break

    h1 = ""
    for i in range(len(lines) - 1):
        s = lines[i].strip()
        nxt = lines[i + 1].strip()
        if s and not s.startswith((":", "..")) and nxt and len(nxt) >= 3 and set(nxt) == {"="}:
            h1 = s
            break
    return meta, h1


def _is_all_caps(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return len(letters) >= 12 and all(c.isupper() for c in letters)


def test_book_root_and_summary_title_parity() -> None:
    """Book Root and Book Summary headings match authentic 1917 title cleanly."""
    root_meta, root_h1 = _extract_meta_and_h1(DOC_BOOK / "index.rst")
    assert root_h1 == "On Growth and Form"
    assert root_meta.get("title") == root_h1
    assert root_meta.get("book_title") == root_h1
    assert root_meta.get("breadcrumb_title") == root_h1

    sum_meta, sum_h1 = _extract_meta_and_h1(DOC_BOOK / "summary.rst")
    assert sum_h1 == "On Growth and Form — Book Summary"
    assert sum_meta.get("title") == sum_h1
    assert not _is_all_caps(sum_h1)


def test_all_17_chapters_exact_1917_title_parity() -> None:
    """Every chapter index, summary, and notes track matches the 1917 Cambridge titles verbatim."""
    smap = json.loads(STRUCTURE_MAP.read_text(encoding="utf-8"))
    smap_titles = {u["slug"]: u["title"] for u in smap["units"]}
    unit_spec_titles = {u.slug: u.title for u in UNITS}

    assert smap_titles == EXPECTED_1917_CHAPTER_TITLES
    assert unit_spec_titles == EXPECTED_1917_CHAPTER_TITLES

    for slug, expected_title in EXPECTED_1917_CHAPTER_TITLES.items():
        ch_dir = DOC_BOOK / slug

        en_meta, en_h1 = _extract_meta_and_h1(ch_dir / "index.rst")
        assert en_h1 == expected_title, f"{slug}/index.rst H1={en_h1!r}"
        assert en_meta.get("title") == expected_title, f"{slug}/index.rst :title:={en_meta.get('title')!r}"
        assert en_meta.get("breadcrumb_title") == expected_title, (
            f"{slug}/index.rst :breadcrumb_title:={en_meta.get('breadcrumb_title')!r}"
        )
        assert en_meta.get("excerpt"), f"Missing :excerpt: in {slug}/index.rst"
        assert not _FORBIDDEN_H1_RE.search(en_h1), f"Forbidden token in {slug}/index.rst H1: {en_h1!r}"
        assert not _is_all_caps(en_h1), f"ALL-CAPS H1 in {slug}/index.rst: {en_h1!r}"

        sum_meta, sum_h1 = _extract_meta_and_h1(ch_dir / "summary.rst")
        expected_sum = f"{expected_title} — Summary"
        assert sum_h1 == expected_sum, f"{slug}/summary.rst H1={sum_h1!r}"
        assert sum_meta.get("title") == expected_sum
        assert not _FORBIDDEN_H1_RE.search(sum_h1)
        assert not _is_all_caps(sum_h1)

        not_meta, not_h1 = _extract_meta_and_h1(ch_dir / "notes.rst")
        expected_not = f"{expected_title} — Notes & Concordance"
        assert not_h1 == expected_not, f"{slug}/notes.rst H1={not_h1!r}"
        assert not_meta.get("title") == expected_not
        assert not _FORBIDDEN_H1_RE.search(not_h1)
        assert not _is_all_caps(not_h1)

    # Confirm Chapter I retains Prefatory Note & Epigraphs in rubric/body without polluting H1
    ch01_txt = (DOC_BOOK / "ch_01" / "index.rst").read_text(encoding="utf-8")
    assert ".. rubric:: 1917 Cambridge First Edition — Prefatory Note, Epigraphs & Chapter I" in ch01_txt
    assert ".. _thompson-1917-prefatory:" in ch01_txt
    assert ".. _thompson-1917-epigraphs:" in ch01_txt

    # Confirm Chapter VIII has no stray duplicate ALL-CAPS subheading paragraph
    ch08_txt = (DOC_BOOK / "ch_08" / "index.rst").read_text(encoding="utf-8")
    assert "THE FORMS OF TISSUES OR CELL-AGGREGATES" not in ch08_txt


def test_all_docsrc_rst_heading_underlines_match_length() -> None:
    """Every RST heading underline across all of docsrc/ must be at least as long as its heading."""
    short_underlines: list[str] = []
    for rst in sorted(DOCSRC.rglob("*.rst")):
        lines = rst.read_text(encoding="utf-8").splitlines()
        in_code_block = False
        for i in range(len(lines) - 1):
            line = lines[i]
            nxt = lines[i + 1]
            if line.lstrip().startswith(".. code-block::"):
                in_code_block = True
                continue
            if in_code_block and line and not line.startswith(" "):
                in_code_block = False
            if in_code_block:
                continue
            if (
                line.strip()
                and not line.startswith((" ", "\t", "..", ":", "|", "*", "-", "+"))
                and nxt
                and len(nxt) >= 3
                and len(set(nxt)) == 1
                and nxt[0] in _UNDERLINE_CHARS
                and nxt != "----"
                and len(nxt) < len(line)
            ):
                rel = rst.relative_to(DOCSRC).as_posix()
                short_underlines.append(
                    f"{rel}:{i + 1}: underline {len(nxt)} < heading {len(line)} ({line!r})"
                )
    assert short_underlines == [], short_underlines[:15]
