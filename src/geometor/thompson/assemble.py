"""Deterministic source-first Book Codex assembler for Thompson's *On Growth and Form* (1917).

Assembles 100% of the Book Codex reading tracks under ``docsrc/growth_and_form/`` directly from
``resources/growth_and_form/`` on every ``publish assemble`` invocation:

- Book Root ``.. collection::`` container compiled declaratively from
  ``structure_map.json["collections"]`` via ``sync_collection_containers``
- Book Root analytical synopsis compiled from ``summaries/index.rst``
- All 17 chapters (``ch_01``–``ch_17``, covering the Stephen Hales epigraph, Prefatory Note,
  Aquinas/Newton/Jellett epigraphs, Chapters I–XVII, and Epilogue across 783 treatise folios
  within the complete 824-scan witness) compiled across 3 synchronized tracks:

  - ``index.rst`` (de-paginated verbatim 1917 Cambridge first-edition prose compiled directly
    from ``folios/<NNNN>.rst``, seamlessly healing cross-folio paragraphs, split italics, and
    floating full-page tables/plates, preserving all 10 calibrated ``.euclid-graphic`` SVG
    plates wired at the folio layer, and collecting all 663 authorial endnotes in reference order)
  - ``summary.rst`` (analytical synopsis compiled from ``summaries/<slug>.rst``)
  - ``notes.rst`` (scholarly commentary & concordance loci compiled from ``notes/<slug>.rst``
    plus a deterministic ``provenance-colophon`` linking witness folios on GitHub)

Usage::

    python -m geometor.thompson.assemble --check
    python -m geometor.thompson.assemble
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        render_provenance_colophon,
        sync_collection_containers,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        render_provenance_colophon,
        sync_collection_containers,
    )

EDITION_SLUG = "growth_and_form"
BOOK_DOCSRC = "growth_and_form"
GH_ORG = "geometor"
GH_REPO = "thompson"
IA_BASE_URL = "https://archive.org/details/ongrowthform1917thom"

_FOLIO_META_LINE_RE = re.compile(
    r"^:(?:folio|page|section|language|book|title|unit|kind|status|continues_prev|floating_plate):(?:\s|$)"
)
_SOURCE_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_DIRECTIVE_START_RE = re.compile(r"^\.\.\s+[a-zA-Z0-9_-]+::")
_FOOTNOTE_DEF_RE = re.compile(r"^\.\.\s+\[#(fn\d+)\]")
_INLINE_FOLIO_DIRECTIVE_RE = re.compile(r"^\.\.\s+folio::\b")
_ANCHOR_LINE_RE = re.compile(r"^\.\.\s+_([^:]+):\s*$")
_HEADING_UNDERLINE_RE = re.compile(r"^[=\-~^\"+#*`]{3,}$")
_TRANSITION_RE = re.compile(r"^-{4,}$")
_HYPHEN_END_RE = re.compile(r"([A-Za-z\u00C0-\u024F])-\s*$")
_TERMINAL_PUNCT_RE = re.compile(r"[.?!:]$")
_TRAILING_CLOSERS_RE = re.compile(r"(\s*\[#fn\d+\]_|\*|\)|\]|\"|\u201d|\u2019|')+\s*$")
_LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
_CHAPTER_OPENER_RUBRIC_RE = re.compile(
    r"^\.\.\s+rubric::\s*(?:Chapter\s+[IVXLC]+:|Epilogue\b|Prefatory Note\b|Epigraphs?\s*\()",
    re.IGNORECASE,
)

__all__ = [
    "BOOK_DOCSRC",
    "EDITION_SLUG",
    "assemble_all",
    "assemble_edition",
    "compile_unit_en_body",
    "default_repo_root",
    "main",
]


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/thompson`` repository."""
    return Path(__file__).resolve().parents[3]


def _write_if_changed(path: Path, content: str, *, write: bool) -> bool:
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    changed = existing != content
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return changed


def _rst_heading(title: str, char: str) -> str:
    clean = " ".join(title.splitlines()).strip()
    return f"{clean}\n{char * max(len(clean), 4)}"


def _format_frontmatter(fields: list[tuple[str, str]]) -> str:
    return "\n".join(f":{k}: {v}" for k, v in fields if v)


def _split_source_meta_and_body(text: str) -> tuple[dict[str, str], str]:
    """Split leading RST frontmatter field lines from body."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        m = _SOURCE_META_LINE_RE.match(s)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def _extract_leading_anchors(body: str) -> tuple[list[str], str]:
    """Extract leading ``.. _anchor:`` lines from ``body``."""
    lines = body.splitlines()
    anchors: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        m = _ANCHOR_LINE_RE.match(s)
        if m:
            anchors.append(m.group(1).strip())
            i += 1
            continue
        break
    return anchors, "\n".join(lines[i:]).strip()


def _dedupe_anchors(anchors: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for anc in anchors:
        clean = anc.strip().lstrip("_").rstrip(":")
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def _strip_inline_folio_directives(body: str) -> str:
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if _INLINE_FOLIO_DIRECTIVE_RE.match(lines[i].strip()):
            i += 1
            while i < n:
                nxt = lines[i]
                if not nxt.strip():
                    i += 1
                    break
                if nxt.startswith((" ", "\t")):
                    i += 1
                    continue
                break
            continue
        out.append(lines[i])
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _split_rst_blocks(lines: list[str]) -> list[str]:
    """Indentation-aware RST block splitter keeping multi-line directives & footnotes intact."""
    blocks: list[str] = []
    n = len(lines)
    i = 0
    while i < n:
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        first = lines[i]
        if _DIRECTIVE_START_RE.match(first) or _FOOTNOTE_DEF_RE.match(first):
            start = i
            i += 1
            while i < n:
                if lines[i].strip() and not lines[i].startswith((" ", "\t")):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
        else:
            start = i
            i += 1
            while i < n and lines[i].strip():
                if _DIRECTIVE_START_RE.match(lines[i]) or _FOOTNOTE_DEF_RE.match(lines[i]):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
    return blocks


def _parse_folio_file(folio_path: Path) -> tuple[dict[str, str], list[str], list[str]]:
    """Parse ``<NNNN>.rst`` into ``(meta, body_blocks, footnote_blocks)``."""
    raw = folio_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        if _FOLIO_META_LINE_RE.match(s):
            k, v = s[1:].split(":", 1)
            meta[k.strip()] = v.strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1

    rest_lines = lines[i:]
    body_lines: list[str] = []
    fn_lines: list[str] = []
    in_fn = False
    for ln in rest_lines:
        if not in_fn and _TRANSITION_RE.match(ln.strip()):
            in_fn = True
            continue
        if in_fn:
            fn_lines.append(ln)
        else:
            body_lines.append(ln)

    return meta, _split_rst_blocks(body_lines), _split_rst_blocks(fn_lines)


def _is_heading_block(block: str) -> bool:
    ls = [ln.rstrip() for ln in block.strip().splitlines() if ln.strip()]
    if len(ls) == 2 and _HEADING_UNDERLINE_RE.match(ls[1].strip()):
        return True
    return bool(
        len(ls) == 3
        and _HEADING_UNDERLINE_RE.match(ls[0].strip())
        and _HEADING_UNDERLINE_RE.match(ls[2].strip())
    )


def _is_structural_block(block: str) -> bool:
    s = block.strip()
    if not s or _is_heading_block(s):
        return True
    if _TRANSITION_RE.match(s) or s == "* * *":
        return True
    first_raw = block.splitlines()[0]
    if first_raw.startswith("   "):
        return True
    first = s.splitlines()[0].lstrip()
    if _DIRECTIVE_START_RE.match(first) or first.startswith(("| ", "|", "+-", ".. _", ".. [")):
        return True
    return bool(_LIST_ITEM_RE.match(first))


def _join_prose(prev: str, nxt: str) -> str:
    """Join continuation prose across a folio boundary, healing hyphenated & split-italic spans."""
    p = prev.rstrip()
    n = nxt.strip()
    # Heal split italic across folio boundary (e.g. `*Leçons sur les*` + `*phénomènes de la Vie*`)
    if p.endswith("*") and not p.endswith("**") and n.startswith("*") and not n.startswith("**"):
        return p[:-1] + " " + n[1:]
    if _HYPHEN_END_RE.search(p):
        return _HYPHEN_END_RE.sub(r"\1", p) + n
    return p + " " + n


def _should_merge_prose(prev: str, nxt: str, *, force_continues: bool) -> bool:
    if _is_structural_block(prev) or _is_structural_block(nxt):
        return False
    if force_continues:
        return True
    if _HYPHEN_END_RE.search(prev):
        return True
    tail = _TRAILING_CLOSERS_RE.sub("", prev.strip())
    return bool(tail and not _TERMINAL_PUNCT_RE.search(tail))


def compile_unit_en_body(
    unit: dict[str, Any],
    folios_dir: Path,
) -> tuple[str, list[str]]:
    """Compile de-paginated 1917 English RST body for one chapter unit from ``folios/<NNNN>.rst``.

    Returns ``(body_rst, rubric_footnote_refs)`` where ``rubric_footnote_refs`` holds any
    authorial footnote markers (such as ``[#fn641]_`` on Chapter XVII) carried by a stripped
    chapter-opening rubric.
    """
    slug = str(unit["slug"])
    order_num = int(unit["order"])
    fids: list[str] = [str(f) for f in unit.get("folios") or []]

    assembled: list[str] = []
    fn_defs: dict[str, str] = {}
    rubric_fn_refs: list[str] = []
    pending_floating: list[str] = []

    if slug != "ch_01":
        assembled.append(f".. _thompson-1917-ch-{order_num}:")

    for fid in fids:
        folio_path = folios_dir / f"{fid}.rst"
        fmeta, body_blocks, fn_blocks = _parse_folio_file(folio_path)

        # Collect footnote definitions on this folio
        for fblk in fn_blocks:
            m_fn = _FOOTNOTE_DEF_RE.match(fblk.strip())
            if m_fn:
                fn_defs[m_fn.group(1)] = fblk.strip()

        # Emit internal subsection anchors/headings for ch_01 and ch_17 Epilogue
        if slug == "ch_01":
            if fid == "0011":
                assembled.extend(
                    [
                        ".. _thompson-1917-prefatory:",
                        _rst_heading("Prefatory Note", "-"),
                        ".. rubric:: 1917 Cambridge First Edition (pp. iv–vi)",
                    ]
                )
            elif fid == "0009":
                assembled.extend(
                    [
                        ".. _thompson-1917-epigraphs:",
                        _rst_heading("Epigraphs (Aquinas, Newton, Jellett)", "-"),
                        ".. rubric:: 1917 Cambridge First Edition (p. xvi)",
                    ]
                )
            elif fid == "0022":
                assembled.extend(
                    [
                        ".. _thompson-1917-ch-1:",
                        _rst_heading("Chapter I: Introductory", "-"),
                        ".. rubric:: 1917 Cambridge First Edition (pp. 1–15)",
                    ]
                )
        elif slug == "ch_17" and fid == "0799":
            if pending_floating:
                assembled.extend(pending_floating)
                pending_floating.clear()
            assembled.extend(
                [
                    ".. _thompson-1917-epilogue:",
                    _rst_heading("Epilogue", "-"),
                    ".. rubric:: 1917 Cambridge First Edition (pp. 778–779)",
                ]
            )

        # Filter folio-opener rubrics already rendered by the chapter heading
        filtered: list[str] = []
        for blk in body_blocks:
            s = blk.strip()
            if _CHAPTER_OPENER_RUBRIC_RE.match(s):
                for fn_ref in re.findall(r"\[#fn\d+\]_", s):
                    if fn_ref not in rubric_fn_refs:
                        rubric_fn_refs.append(fn_ref)
                continue
            filtered.append(blk)

        if not filtered:
            continue

        is_floating = str(fmeta.get("floating_plate", "")).lower() == "true"
        if is_floating:
            # Hold full-page plate/table until any split surrounding paragraph finishes merging
            pending_floating.extend(filtered)
            continue

        continues_prev = str(fmeta.get("continues_prev", "")).lower() == "true"
        merged_first = False
        if assembled and _should_merge_prose(
            assembled[-1],
            filtered[0],
            force_continues=continues_prev,
        ):
            assembled[-1] = _join_prose(assembled[-1], filtered[0])
            filtered = filtered[1:]
            merged_first = True

        # Flush any held floating full-page plate/table cleanly right after the completed paragraph
        if pending_floating:
            if merged_first:
                assembled.extend(pending_floating)
                pending_floating.clear()
            else:
                assembled.extend(pending_floating)
                pending_floating.clear()

        assembled.extend(filtered)

    if pending_floating:
        assembled.extend(pending_floating)
        pending_floating.clear()

    body_text = "\n\n".join(assembled).strip()

    # Collect referenced footnotes in order (including any attached to the chapter rubric)
    search_corpus = " ".join(rubric_fn_refs) + "\n" + body_text
    ref_order: list[str] = []
    for fn_id in re.findall(r"\[#(fn\d+)\]_", search_corpus):
        if fn_id not in ref_order:
            ref_order.append(fn_id)

    if ref_order:
        fn_out = [_rst_heading("Authorial Endnotes (1917 Edition)", "-")]
        for fn_id in ref_order:
            if fn_id in fn_defs:
                fn_out.append(fn_defs[fn_id])
        body_text = f"{body_text}\n\n" + "\n\n".join(fn_out)

    return body_text.strip(), rubric_fn_refs


def _extract_first_h1(body: str) -> str:
    """Return the first ``=``-underlined H1 heading text from ``body``, or empty string."""
    lines = body.splitlines()
    for i in range(len(lines) - 1):
        s = lines[i].strip()
        nxt = lines[i + 1].strip()
        if s and not s.startswith((":", "..")) and nxt and len(nxt) >= 3 and set(nxt) == {"="}:
            return s
    return ""


def _render_provenance_block(
    folios: list[str],
    folio_map_entries: dict[str, Any],
    *,
    folios_dir: Path,
    repo_root: Path,
    unit_slug: str,
) -> str:
    """Render primary witness attribution and compact ``provenance-colophon`` for ``notes.rst``."""
    folio_records = [
        FolioRecord(
            folio_id=fid,
            rst_path=folios_dir / f"{fid}.rst",
            png_path=folios_dir / f"{fid}.png",
            notes_path=folios_dir / f"{fid}.notes.rst",
            json_path=folios_dir / f"{fid}.json",
            page=str((folio_map_entries.get(fid) or {}).get("page") or ""),
        )
        for fid in folios
    ]
    witness = (
        "Primary witness: Sir D'Arcy Wentworth Thompson, *On Growth and Form* "
        "(Cambridge: At the University Press, First Edition, 1917; Internet Archive "
        f"`ongrowthform1917thom <{IA_BASE_URL}>`__, Marine Biological Laboratory Library, "
        "Woods Hole, Mass.)."
    )
    colophon = render_provenance_colophon(
        folio_records,
        repo_root=repo_root,
        gh_org=GH_ORG,
        gh_repo=GH_REPO,
        unit_rel_docsrc=f"{BOOK_DOCSRC}/{unit_slug}",
    ).strip()
    return f"{witness}\n\n{colophon}\n" if colophon else f"{witness}\n"


def _render_summary_file(
    src_path: Path,
    *,
    title: str = "",
    folio_first: str = "",
    folios_csv: str = "",
) -> str:
    """Compile a summary track from ``resources/growth_and_form/summaries/``."""
    meta, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
    anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    resolved_title = title or meta.get("title") or _extract_first_h1(body)

    fm_fields: list[tuple[str, str]] = [
        ("layout", meta.get("layout", "book")),
    ]
    if meta.get("type"):
        fm_fields.append(("type", meta["type"]))
    if resolved_title:
        fm_fields.append(("title", resolved_title))
    for opt_k in ("canonical_id", "breadcrumb_title", "order", "tracks", "excerpt"):
        if meta.get(opt_k):
            fm_fields.append((opt_k, meta[opt_k]))
    if folio_first:
        fm_fields.append(("folio", folio_first))
    if folios_csv:
        fm_fields.append(("folios", folios_csv))

    parts = [_format_frontmatter(fm_fields)]
    if anchors:
        parts.append("\n".join(f".. _{a}:" for a in _dedupe_anchors(anchors)))
    parts.append(body)
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def _render_notes_file(
    src_path: Path,
    *,
    title: str = "",
    folios: list[str],
    folio_map_entries: dict[str, Any],
    folios_dir: Path,
    repo_root: Path,
    unit_slug: str,
) -> str:
    """Compile a chapter ``notes.rst`` combining scholarly commentary and archival provenance colophon."""
    meta, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
    anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    body = re.split(
        r"\n+(?:Archival Folio Provenance|Folio Audit Trail[^\n]*)\n-+",
        body,
    )[0].strip()
    resolved_title = title or meta.get("title") or _extract_first_h1(body)

    fm_fields: list[tuple[str, str]] = [
        ("layout", meta.get("layout", "book")),
    ]
    if resolved_title:
        fm_fields.append(("title", resolved_title))
    for opt_k in ("canonical_id", "breadcrumb_title", "order", "tracks"):
        if meta.get(opt_k):
            fm_fields.append((opt_k, meta[opt_k]))
    if folios:
        fm_fields.append(("folio", folios[0]))
        fm_fields.append(("folios", ", ".join(folios)))

    prov = _render_provenance_block(
        folios,
        folio_map_entries,
        folios_dir=folios_dir,
        repo_root=repo_root,
        unit_slug=unit_slug,
    )
    parts = [_format_frontmatter(fm_fields)]
    if anchors:
        parts.append("\n".join(f".. _{a}:" for a in _dedupe_anchors(anchors)))
    parts.append(body)
    parts.append(prov.strip())
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def assemble_edition(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble ``docsrc/growth_and_form/`` deterministically from archival folios."""
    do_write = bool(write) and not bool(check)
    root = Path(repo_root).expanduser().resolve() if repo_root else default_repo_root()
    ed_dir = root / "resources" / EDITION_SLUG
    folios_dir = ed_dir / "folios"
    book_docsrc = root / "docsrc" / BOOK_DOCSRC

    smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
    fmap_raw = json.loads((ed_dir / "folio_map.json").read_text(encoding="utf-8"))
    folio_map_entries: dict[str, Any] = (
        fmap_raw.get("folios") if isinstance(fmap_raw.get("folios"), dict) else fmap_raw
    )

    audit = audit_edition_structure(ed_dir)
    containers: list[dict[str, Any]] = list(smap.get("collections") or [])
    smap_units: list[dict[str, Any]] = list(smap.get("units") or [])

    diffs: list[str] = []
    written_files: list[str] = []

    # 1. Sync Book Root .. collection:: container
    coll_results = sync_collection_containers(book_docsrc, containers, write=do_write)
    for cr in coll_results:
        if cr.get("changed"):
            rel_c = str(cr.get("path") or "index.rst")
            diffs.append(rel_c)
            if do_write:
                written_files.append(rel_c)

    # 2. Sync Book Root analytical summary
    root_sum_src = ed_dir / "summaries" / "index.rst"
    if root_sum_src.is_file():
        root_meta = (containers[0].get("meta") or {}) if containers else {}
        rendered_root_sum = _render_summary_file(
            root_sum_src,
            folio_first=str(root_meta.get("folio") or ""),
            folios_csv=str(root_meta.get("folios") or ""),
        )
        if _write_if_changed(book_docsrc / "summary.rst", rendered_root_sum, write=do_write):
            diffs.append("summary.rst")
            if do_write:
                written_files.append("summary.rst")

    # 3. Compile all 17 chapter units in canonical book order
    units_out: list[dict[str, Any]] = []
    for umeta in smap_units:
        slug = str(umeta["slug"])
        unit_dir = book_docsrc / slug
        folios: list[str] = [str(f) for f in umeta.get("folios") or []]
        folios_csv = ", ".join(folios)
        folio_first = folios[0] if folios else ""
        pages_str = str(umeta.get("pages") or "")
        order_val = int(umeta.get("order") or 1)
        canon_id = str(umeta.get("canonical_id") or slug)
        title = str(umeta.get("title") or canon_id)
        rubric = str(umeta.get("rubric") or "")
        excerpt = str(umeta.get("excerpt") or "")
        card_image = str(umeta.get("card_image") or "")
        anchors = _dedupe_anchors(list(umeta.get("anchors") or []))

        changed_files: list[str] = []

        # Track 1: Primary 1917 English text compiled from folios/<NNNN>.rst -> index.rst
        en_body, rubric_fn_refs = compile_unit_en_body(umeta, folios_dir)
        fm_rows: list[tuple[str, str]] = [
            ("layout", "book"),
            ("title", title),
            ("canonical_id", canon_id),
            ("breadcrumb_title", title),
            ("order", str(order_val)),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", "English: index | Summary: summary | Notes: notes"),
            ("excerpt", excerpt),
        ]
        if card_image:
            fm_rows.append(("card_image", card_image))

        en_parts: list[str] = [_format_frontmatter(fm_rows)]
        if anchors:
            en_parts.append("\n".join(f".. _{a}:" for a in anchors))
        en_parts.append(_rst_heading(title, "="))
        if rubric:
            rubric_line = f".. rubric:: {rubric}"
            if rubric_fn_refs:
                rubric_line = f"{rubric_line} {' '.join(rubric_fn_refs)}"
            en_parts.append(rubric_line)
        en_parts.append(en_body)
        rendered_en = "\n\n".join(p for p in en_parts if p).rstrip() + "\n"
        if _write_if_changed(unit_dir / "index.rst", rendered_en, write=do_write):
            changed_files.append("index.rst")

        # Track 2: Analytical Summary -> summary.rst
        sum_src = ed_dir / "summaries" / f"{slug}.rst"
        if sum_src.is_file():
            rendered_sum = _render_summary_file(
                sum_src,
                title=f"{title} — Summary",
                folio_first=folio_first,
                folios_csv=folios_csv,
            )
            if _write_if_changed(unit_dir / "summary.rst", rendered_sum, write=do_write):
                changed_files.append("summary.rst")

        # Track 3: Scholarly Notes + Archival Provenance Colophon -> notes.rst
        not_src = ed_dir / "notes" / f"{slug}.rst"
        if not_src.is_file():
            rendered_not = _render_notes_file(
                not_src,
                title=f"{title} — Notes & Concordance",
                folios=folios,
                folio_map_entries=folio_map_entries,
                folios_dir=folios_dir,
                repo_root=root,
                unit_slug=slug,
            )
            if _write_if_changed(unit_dir / "notes.rst", rendered_not, write=do_write):
                changed_files.append("notes.rst")

        for cf in changed_files:
            rel_u = f"{slug}/{cf}"
            diffs.append(rel_u)
            if do_write:
                written_files.append(rel_u)

        units_out.append(
            {
                "unit": slug,
                "canonical_id": canon_id,
                "folios": folios,
                "pages": pages_str,
                "changed_files": changed_files,
            }
        )

    audit_ok = bool(audit.get("ok"))
    return {
        "edition": EDITION_SLUG,
        "audit": audit,
        "audit_ok": audit_ok,
        "ok": audit_ok and (do_write or not diffs),
        "collections": coll_results,
        "collections_count": len(coll_results),
        "units": units_out,
        "units_count": len(units_out),
        "diffs": [] if do_write else diffs,
        "written": written_files,
    }


def assemble_all(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble all source-backed editions in ``geometor/thompson``."""
    return assemble_edition(repo_root=repo_root, write=write, check=check)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for ``python -m geometor.thompson.assemble``."""
    parser = argparse.ArgumentParser(
        description="Assemble docsrc/growth_and_form/ deterministically from archival folios.",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Path to repository root (default: auto-detected).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and check for diffs without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit compact JSON assembly report.",
    )
    args = parser.parse_args(argv)
    res = assemble_edition(args.repo, write=not args.check, check=args.check)
    if args.as_json:
        print(json.dumps(res, indent=2, default=str))
    else:
        mode = "CHECK" if args.check else "ASSEMBLED"
        audit = res["audit"]
        print(
            f"[{mode}] thompson:{EDITION_SLUG}: "
            f"{audit['content_folios']}/{audit['total_scans']} content folios, "
            f"units={res['units_count']}, diffs={len(res['diffs'])}, audit_ok={res['audit_ok']}"
        )
        for d in res["diffs"][:15]:
            print(f"  ! diff -> {d}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
