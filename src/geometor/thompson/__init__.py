"""GEOMETOR Digital Scriptorium edition of D'Arcy Wentworth Thompson's On Growth and Form (1917).

Paired with a Dynamic Symmetry & Gnomonic Morphology Concordance to Jay Hambidge's
The Elements of Dynamic Symmetry (Yale University Press, 1919–1920).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from geometor.thompson.compile_codex import compile_codex
from geometor.thompson.concordance import (
    ConcordanceEntry,
    SisterRef,
    ThompsonApparatus,
    apparatus_slug,
    load_apparatus,
    verify_sources_manifest,
)

__version__ = "0.2.2"

if TYPE_CHECKING:
    from geometor.thompson.assemble import assemble_all, assemble_edition

_LAZY_ASSEMBLE_EXPORTS = frozenset({"assemble_all", "assemble_edition"})


def __getattr__(name: str) -> object:
    """Lazily load build-time assembler exports without importing publish at package init."""
    if name in _LAZY_ASSEMBLE_EXPORTS:
        from geometor.thompson import assemble

        return getattr(assemble, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "ConcordanceEntry",
    "SisterRef",
    "ThompsonApparatus",
    "__version__",
    "apparatus_slug",
    "assemble_all",
    "assemble_edition",
    "compile_codex",
    "load_apparatus",
    "verify_sources_manifest",
]
