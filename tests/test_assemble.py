"""Source-first assembly, 824-folio audit, and cold-rebuild parity tests for On Growth and Form (1917)."""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from geometor.thompson.assemble import (
    BOOK_DOCSRC,
    EDITION_SLUG,
    assemble_all,
    assemble_edition,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
ED_DIR = REPO_ROOT / "resources" / EDITION_SLUG
DOC_BOOK = REPO_ROOT / "docsrc" / BOOK_DOCSRC


def _assembled_tree_bytes(book_root: Path) -> dict[str, bytes]:
    """Collect byte contents of all files owned by the source-first assembler."""
    files: dict[str, bytes] = {}
    for top_name in ("index.rst", "summary.rst"):
        p = book_root / top_name
        if p.is_file():
            files[top_name] = p.read_bytes()
    for ch_dir in sorted(book_root.glob("ch_*")):
        if not ch_dir.is_dir():
            continue
        for p in sorted(ch_dir.rglob("*")):
            if p.is_file():
                files[p.relative_to(book_root).as_posix()] = p.read_bytes()
    return files


def _copy_or_link_scan(src: str, dst: str) -> str:
    """Symlink large archival scan PNGs in tmp_path while copying all text/JSON sources."""
    if src.endswith(".png"):
        os.symlink(src, dst)
        return dst
    return shutil.copy2(src, dst)


def test_folio_layer_completeness_and_manifest_integrity() -> None:
    """All 824 archival scans have .rst, .notes.rst, .json, and 100% structure/folio map coverage."""
    folios_dir = ED_DIR / "folios"
    manifest = json.loads((ED_DIR / "pdf_manifest.json").read_text(encoding="utf-8"))
    smap = json.loads((ED_DIR / "structure_map.json").read_text(encoding="utf-8"))
    fmap = json.loads((ED_DIR / "folio_map.json").read_text(encoding="utf-8"))

    disk_scans = sorted(p.stem for p in folios_dir.glob("[0-9][0-9][0-9][0-9].png"))
    assert len(disk_scans) == 824
    assert manifest["total_scans"] == 824
    assert all(s.get("bytes", 0) > 0 and "error" not in s for s in manifest["scans"])
    assert set(smap["folios"].keys()) == set(disk_scans)
    assert set(fmap["folios"].keys()) == set(disk_scans)

    for fid in disk_scans:
        assert (folios_dir / f"{fid}.rst").is_file(), f"Missing {fid}.rst"
        assert (folios_dir / f"{fid}.notes.rst").is_file(), f"Missing {fid}.notes.rst"
        jpath = folios_dir / f"{fid}.json"
        assert jpath.is_file(), f"Missing {fid}.json"
        jdata = json.loads(jpath.read_text(encoding="utf-8"))
        assert jdata["folio"] == fid
        assert "graphics" in jdata

    # Verify exact physical collation including misbound xv/[xvi] leaf at 0008-0009
    assert smap["folios"]["0006"]["page"] == "i"
    assert smap["folios"]["0008"]["page"] == "xv"
    assert smap["folios"]["0009"]["page"] == "xvi"
    assert smap["folios"]["0010"]["page"] == "iii"
    assert smap["folios"]["0011"]["page"] == "iv"
    assert smap["folios"]["0022"]["page"] == "1"
    assert smap["folios"]["0800"]["page"] == "779"
    assert smap["folios"]["0814"]["page"] == "793"


def test_assemble_check_clean_footnotes_and_zero_inline_folios() -> None:
    """Running assemble_edition in check mode reports zero diffs, audit_ok=True, and all 663 footnotes."""
    res = assemble_edition(REPO_ROOT, check=True)
    assert res["ok"] is True
    assert res["audit_ok"] is True
    assert res["diffs"] == []
    assert res["collections_count"] == 1
    assert res["units_count"] == 17
    assert res["audit"]["total_scans"] == 824
    assert res["audit"]["unmapped_scans"] == []
    assert res["audit"]["missing_rst"] == []
    assert res["audit"]["stub_rst"] == []
    assert res["audit"]["missing_notes"] == []
    assert res["audit"]["missing_crops"] == []
    assert res["audit"]["missing_svgs"] == []

    # Verify assemble_all alias matches identically
    res_all = assemble_all(REPO_ROOT, check=True)
    assert res_all["ok"] is True
    assert res_all["diffs"] == []

    # Verify zero inline `.. folio::` prose breaks and complete 663/663 footnote resolution
    all_fn_refs: set[int] = set()
    all_fn_defs: set[int] = set()
    for ch_dir in sorted(DOC_BOOK.glob("ch_*")):
        for track in ("index.rst", "summary.rst", "notes.rst"):
            txt = (ch_dir / track).read_text(encoding="utf-8")
            assert not re.search(r"^\s*\.\.\s+folio::", txt, flags=re.MULTILINE), (
                f"Unexpected inline .. folio:: directive in {ch_dir.name}/{track}"
            )
            if track == "index.rst":
                refs = {int(n) for n in re.findall(r"\[#fn(\d+)\]_", txt)}
                defs = {int(n) for n in re.findall(r"(?m)^\.\.\s+\[#fn(\d+)\]", txt)}
                assert refs == defs, f"Footnote mismatch in {ch_dir.name}: {refs ^ defs}"
                all_fn_refs |= refs
                all_fn_defs |= defs
            elif track == "notes.rst":
                assert ".. container:: provenance-colophon" in txt
                assert "**Archival Provenance:**" in txt
                assert "Inspect witness scans & transcriptions on GitHub" in txt
                assert f"docsrc/{BOOK_DOCSRC}/{ch_dir.name}" in txt

    assert not (REPO_ROOT / "docsrc" / "sources" / "_stats.rst.inc").exists()
    assert len(all_fn_refs) == 663
    assert all_fn_refs == set(range(1, 664))
    assert all_fn_defs == set(range(1, 664))


def test_cold_rebuild_byte_for_byte_parity(tmp_path: Path) -> None:
    """Cold-assembling into an empty tmp_path produces byte-for-byte identical Book Codex tracks."""
    dst_ed = tmp_path / "resources" / EDITION_SLUG
    shutil.copytree(ED_DIR, dst_ed, copy_function=_copy_or_link_scan)
    (tmp_path / "docsrc").mkdir(parents=True, exist_ok=True)

    res = assemble_edition(tmp_path, write=True)
    assert res["ok"] is True
    assert res["audit_ok"] is True
    assert res["units_count"] == 17

    chk = assemble_edition(tmp_path, check=True)
    assert chk["ok"] is True
    assert chk["diffs"] == []

    expected = _assembled_tree_bytes(DOC_BOOK)
    actual = _assembled_tree_bytes(tmp_path / "docsrc" / BOOK_DOCSRC)
    assert len(expected) == 53
    assert set(actual.keys()) == set(expected.keys()), (
        f"File tree mismatch: extra={sorted(set(actual) - set(expected))}, "
        f"missing={sorted(set(expected) - set(actual))}"
    )
    for rel_path, exp_bytes in expected.items():
        assert actual[rel_path] == exp_bytes, f"Byte mismatch on cold rebuild: {rel_path}"
