"""Research-only retrieval and answer selection, independent of Flask."""

from .evidence import Evidence, Research
from .retrieval import answer

__all__ = ["Evidence", "Research", "answer"]
