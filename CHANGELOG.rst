=========
changelog
=========

0.2.2 (2026-12-07)
------------------

- **Fixed**: Lazy-load ``assemble_all`` / ``assemble_edition`` via PEP 562 ``__getattr__`` in ``geometor.thompson.__init__`` so importing ``geometor.thompson`` in Sphinx ``docsrc/conf.py`` on GitHub Actions does not eagerly pull in build-time ``photon_platform.publish.folio_assemble`` helpers.

0.2.1 (2026-12-06)
------------------

- **Publication-Grade Title & Structural Parity**: Verified all 17 chapter-opening scans and Contents (``0010``–``0740``) of the 1917 Cambridge First Edition, cleanly aligning ``ch_01`` strictly to ``Chapter I: Introductory`` (with Prefatory Note and Epigraphs signposted in ``.. rubric::`` and body H2s), restoring the full printed heading ``Chapter VIII: The Forms of Tissues, or Cell-Aggregates (continued)`` (removing a stray duplicate ALL-CAPS line from ``folios/0367.rst``), and emitting verbatim 1917 titles on ``:title:``, ``:breadcrumb_title:``, and H1 across all 17 chapters, summaries, and notes.
- **Provenance Colophon & Hygiene**: Upgraded ``src/geometor/thompson/assemble.py`` to use shared ``render_provenance_colophon``, preserved clean ``docsrc/sources/`` without ``_stats.rst.inc``, and added ``tests/test_title_parity.py``.
- **Verification**: Passed ``publish assemble --check`` (``diffs=[]``, 17 units), ``publish audit-book --strict`` (``0`` errors/warnings), ``publish folio-links`` (2359/2359 badges resolved), ``pytest`` (13 passed), ``ruff`` (``0`` issues), title-parity validation (``0`` issues), and ``publish build --clean`` (``0`` warnings).

0.2.0 (2026-12-04)
------------------

- **added**: Ingested and aligned all **824 archival page scans** of D'Arcy Wentworth Thompson's 1917 Cambridge University Press First Edition (*On Growth and Form*, Marine Biological Laboratory Library, Woods Hole copy, Internet Archive ``ongrowthform1917thom``; 1942 Second Edition strictly excluded) under ``resources/growth_and_form/folios/`` (``0001``–``0824``), populating page-aligned ``<NNNN>.rst``, ``<NNNN>.notes.rst``, and ``<NNNN>.json`` triplets for 100% side-by-side ``publish folio`` reviewability with zero Docutils errors.
- **added**: Verified physical binding collation via multimodal scan inspection—documenting the early-bound preliminary leaf ``xv``–``[xvi]`` at scans ``0008``–``0009``, exact ``folio = page + 21`` bijection across all 793 numbered pages (``0022``–``0814``), all 8 full-page tables/plates, exact List of Illustrations (``0015``–``0021``, ``0008``) and printed Index (``0801``–``0814``) page boundaries, printer's colophon, and Cambridge University Press catalogue leaves (``0816``–``0817``).
- **added**: Canonical ``resources/growth_and_form/structure_map.json``, 824-entry ``folio_map.json``, source-backed ``summaries/`` and ``notes/``, deterministic source-first assembler ``src/geometor/thompson/assemble.py`` (``publish assemble`` compatible), archival witness dossier ``docsrc/sources/thompson-1917-mbl-ia.rst``, and cold-rebuild parity suite ``tests/test_assemble.py``.
- **changed**: Reassembled ``docsrc/growth_and_form/`` deterministically from the 824 archival folios with 4-digit footer-only ``:folios:`` badges (2,359/2,359 resolved), seamless cross-folio paragraph/italic/plate merging, complete 663/663 authorial endnote resolution, all 10 calibrated ``.euclid-graphic`` SVG plates wired at the folio layer, and Archival Folio Provenance tables in every chapter ``notes.rst``, achieving ``0/0`` on ``publish audit-book --strict``.

0.1.6 (2026-12-01)
------------------

- **changed**: Refine Book Codex collection navigation (removing contrived manual TOCs while preserving authentic historical printed tables of contents), enrich collection cards with curated plain-text ``:excerpt:`` descriptions and representative ``:card_image:`` graphics, and wire Euclid references to canonical ``geometor/euclid`` InterSphinx records via ``publish v0.11.0``.

0.1.5 (2026-11-30)
------------------

- Removed duplicate ``ch_01/index``–``ch_17/index`` entries from the hidden ``.. toctree::`` in ``docsrc/growth_and_form/index.rst`` while retaining ``.. collection::`` with explicit ``:docs:`` and companion ``summary``/``notes`` entries.
- Migrated all 36 inline ``.. folio::`` directives across ``docsrc/growth_and_form/ch_01``–``ch_17`` into ``:folio:``/``:folios:`` frontmatter for the Book Codex bottom navigation bar, pruning stray next-chapter markers and dead Hambidge source references from ``resources/growth_and_form/folio_map.json``.
- Authored the book-level analytical synopsis ``docsrc/growth_and_form/summary.rst`` (``:layout: book``), achieving ``issues=0 | advisories=0`` on ``publish audit-book --strict``.

0.1.4 (2026-11-15)
------------------

- Rebuilt codex documentation with ``photon-platform/publish`` ``v0.4.6`` so every inline ``.euclid-graphic`` SVG carries explicit ``viewBox`` pixel dimensions, per-diagram scoped ``<style>`` rules, and Nocturnal Codex dark/light theme parity.

0.1.3 (2026-11-14)
------------------

- Standardized top-level ``About`` page (``docsrc/about/index.rst`` promoted to top header ``:order: 10``) with the three-pillar GEOMETOR semantic-extraction mission and archival provenance; retired ``docsrc/mission/`` stubs cleanly into Home and ``About``.

0.1.2 (2026-11-14)
------------------

* Standardized Book Title Page with publication metadata, reading instructions, and structured navigation.
* Added top-level Header Navigation (``Book``, ``People``, ``Bibliography``, ``Usage``) and dedicated Reader's Guide (``docsrc/usage/``).
* Enhanced ``People`` directory with featured Author and Translator biographical profiles.
* Standardized structural section headings and terminology in English across codex indices.

0.1.1 (2026-11-13)
------------------

- Curated and mapped primary-source folio links for D'Arcy Wentworth Thompson's *On Growth and Form* 1917 edition (41/41 directives resolved).

0.1.0 (2026-11-12)
------------------

* Initial Digital Scriptorium Book Codex release of **D'Arcy Wentworth Thompson's** *On Growth and Form* (Cambridge University Press, **First Edition, 1917**, complete 17 chapters + Prefatory Note + Epigraphs + Epilogue + authorial endnotes).
* Added **Unit VII Companion Concordance** to **Jay Hambidge's** *The Elements of Dynamic Symmetry* (*The Diagonal*, Vol. I, Nos. 1–12 & *Dynamic Symmetry: The Greek Vase*, Yale University Press, **1919–1920**).
* Added `scripts/build_figures.py` generating 11 standalone theme-adaptive `.euclid-graphic` SVG plates (`docsrc/_static/figures/`).
* Added structured JSON apparatus (`sources_manifest.json`, `concordance.json`, `persons.json`, `citations.json`, `glossary.json`) and Python package `geometor.thompson` (`compile_codex`, `concordance`, `parser_1917`, `cli`).
