# GEOMETOR • thompson (`geometor-thompson`)

Scholarly Digital Scriptorium Book Codex for **D'Arcy Wentworth Thompson: *On Growth and Form* (Cambridge University Press, 1st Edition, 1917)** paired with a **Dynamic Symmetry & Gnomonic Morphology Concordance** to **Jay Hambidge's *The Elements of Dynamic Symmetry* (Yale University Press, 1919–1920)**.

---

## 1. Architectural Mandates & Copyright Iron Law

1. **Strict 1917 / 1920 Public-Domain Boundary**:
   - **ONLY** use Thompson's **1917 Cambridge University Press First Edition** (`xv + 793 pp.`, 17 chapters, Project Gutenberg `#55264` / Internet Archive `ongrowthform1917thom`) and Hambidge's **1919–1920 Yale University Press** editions (*The Diagonal*, Vol. I, Nos. 1–12, `diagonal1191unse`, and *Dynamic Symmetry: The Greek Vase*, `dynamicsymmetry00hamb`).
   - **NEVER** quote or import prose, chapter numbers, or pagination from Thompson's 1942 Second Edition or Bonner's 1961 abridged edition.
2. **Strict Content / Code Separation**:
   - Zero embedded `py_file` directives, `.. code-block:: python`, or `.. literalinclude::` inside `docsrc/growth_and_form/`.
   - All 10 calibrated `.euclid-graphic` SVG plates are generated deterministically by `scripts/build_figures.py` into `docsrc/_static/figures/` and wired directly at the folio layer (`resources/growth_and_form/folios/<NNNN>.rst`).
3. **Folio-First 3-Track Synchronized Book Codex (`:layout: book`)**:
   - Every archival scan under `resources/growth_and_form/folios/` (`0001`–`0824`, Internet Archive `ongrowthform1917thom`, Marine Biological Laboratory Library Woods Hole copy) carries `<NNNN>.png`, `<NNNN>.rst`, `<NNNN>.notes.rst`, and `<NNNN>.json` reviewable side-by-side in `publish folio`.
   - `publish assemble` (`src/geometor/thompson/assemble.py`) deterministically compiles `docsrc/growth_and_form/` (`index.rst`, `summary.rst`, and all 17 chapters `ch_01/`–`ch_17/` across `index.rst`, `summary.rst`, and `notes.rst`) directly from `resources/growth_and_form/` with 4-digit footer-only `:folios:` badges, 663/663 authorial endnotes, and Archival Folio Provenance tables.

---

## 2. Key Modules & Layout

- `resources/growth_and_form/`:
  - `folios/`: All 824 archival page scans (`0001.png`–`0824.png`) paired with `<NNNN>.rst`, `<NNNN>.notes.rst`, and `<NNNN>.json` (exact `folio = page + 21` bijection for pp. 1–793, with misbound preliminary leaf `xv`–`[xvi]` at `0008`–`0009`).
  - `structure_map.json`, `folio_map.json`, `pdf_manifest.json`: 100%-classified 824-folio collation, declarative `collections` spec, and 17-chapter unit specifications.
  - `summaries/`, `notes/`: Source-first analytical synopses and scholarly commentary tracks with Euclid InterSphinx links.
  - `sources/`: Tracked UTF-8 primary source (`gutenberg_55264_thompson_1917.txt`) and `sources_manifest.json` (SHA-256 digest and explicit 1917 public-domain attestation).
  - `concordance.json`, `persons.json`, `citations.json`, `glossary.json`: Machine-queryable apparatus registries (mirrored to `resources/`).
- `src/geometor/thompson/`:
  - `assemble.py`: Canonical source-first Book Codex assembler (`assemble_edition`, `assemble_all`) discovered automatically by `publish assemble`.
  - `concordance.py`: `ThompsonApparatus`, `ConcordanceEntry`, `SisterRef`, `load_apparatus`, `verify_sources_manifest`.
  - `parser_1917.py`: Deterministic 1917 Gutenberg-to-RST parser, authorial endnote parser, and SVG plate specifications.
  - `units_data.py`: Declarative chapter specifications and metadata.
  - `compile_codex.py`: Legacy codex compilation helpers.
  - `cli.py`: `geometor-thompson` CLI (`compile`, `verify`, `summary`, `concordance`).
- `scripts/build_figures.py`: Generates standalone `.euclid-graphic` SVGs into `docsrc/_static/figures/`.
- `tests/`: `test_thompson.py` (SHA-256 source, apparatus, SVG contract, role resolution) and `test_assemble.py` (824-folio audit, 663-footnote integrity, and cold-rebuild `tmp_path` byte-for-byte parity).

---

## 3. Sandbox Verification Commands

```bash
publish assemble --repo /home/phi/PROJECTS/geometor/thompson --check --json
publish audit-book --repo /home/phi/PROJECTS/geometor/thompson --strict --json
publish folio-links --repo /home/phi/PROJECTS/geometor/thompson --json
uv run --no-sync pytest
ruff check --no-cache src scripts tests
```
