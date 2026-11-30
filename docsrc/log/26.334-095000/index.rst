:date: 26.334-095000
:author: phi ARCHITECT
:type: log
:categories: scriptorium, codex, audit
:tags: thompson, wave2, folios, summary, book-audit

Wave 2 Codex Purity, Frontmatter Folios & Book Summary (v0.1.5)
===============================================================

Brought ``geometor.thompson`` to full ``publish audit-book --strict`` compliance (``issues=0 | advisories=0``) and 100% clean primary-source folio provenance for the 1917 *On Growth and Form* Book Codex.

Highlights
----------

- **Collection / Toctree Deduplication**: Updated ``docsrc/growth_and_form/index.rst`` to declare chapters via ``.. collection::`` ``:docs:`` and removed all 17 redundant ``ch_XX/index`` entries from the hidden ``.. toctree::``, keeping book and chapter ``summary``/``notes`` companion tracks wired cleanly.
- **Frontmatter Folio Migration & Folio-Map Cleanup**: Migrated all 36 inline ``.. folio::`` milestones across ``ch_01``–``ch_17`` into ``:folio:``/``:folios:`` frontmatter via ``migrate_inline_folios_to_frontmatter``, mapped ``pp. v–vi``, ``p. xvi``, and ``pp. 1–15`` cleanly, and removed 5 orphaned Hambidge file entries from ``resources/growth_and_form/folio_map.json`` (39/39 badges resolved, 0 inline directives remaining).
- **Book-Level Summary**: Authored ``docsrc/growth_and_form/summary.rst`` (``:layout: book``) summarizing the four structural movements of Thompson's 1917 Cambridge First Edition.
