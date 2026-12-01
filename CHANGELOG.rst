=========
changelog
=========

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
