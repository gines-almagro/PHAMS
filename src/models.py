"""
models.py
=========
Dataclass models for every metric element defined in basicMetrics.md.

Unifies all class types into a single ClassMetrics model, using boolean
flags to indicate their role in the ontology (Thing, Named, Root, Leaf, Multi).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class PathMetrics:
    """
    Represents path_j(C^leaf_i): the j-th path from leaf class i to owl:Thing.
    """
    leaf_iri:   str
    path_index: int
    length:     int
    node_iris:  List[str] = field(default_factory=list)


@dataclass
class ClassMetrics:
    """
    Unified metrics for any class in the ontology.
    """
    iri:  str
    name: str
    
    # Role flags
    is_thing: bool = False
    is_named: bool = False
    is_root: bool = False
    is_leaf: bool = False
    is_multi_inheritance: bool = False
    is_deprecated: bool = False

    # Atomic metrics
    sub: int = 0
    sup: int = 0
    pro: int = 0
    att: int = 0
    ind: int = 0
    ann: int = 0

    # Path metrics (only populated for leaf classes)
    max_path: int = 0
    paths: List[PathMetrics] = field(default_factory=list)

    @property
    def num_paths(self) -> int:
        """Total number of distinct paths to owl:Thing."""
        return len(self.paths)

    def as_dict(self) -> dict:
        return {
            "iri": self.iri,
            "name": self.name,
            "is_thing": self.is_thing,
            "is_named": self.is_named,
            "is_root": self.is_root,
            "is_leaf": self.is_leaf,
            "is_multi_inheritance": self.is_multi_inheritance,
            "is_deprecated": self.is_deprecated,
            "sub": self.sub,
            "sup": self.sup,
            "pro": self.pro,
            "att": self.att,
            "ind": self.ind,
            "ann": self.ann,
            "max_path": self.max_path,
            "num_paths": self.num_paths,
            "paths": [
                {
                    "path_index": p.path_index,
                    "length": p.length,
                    "node_iris": p.node_iris,
                }
                for p in self.paths
            ],
        }

    def __repr__(self) -> str:
        return (f"ClassMetrics({self.name!r}, thing={self.is_thing}, named={self.is_named}, "
                f"root={self.is_root}, leaf={self.is_leaf}, multi={self.is_multi_inheritance}, "
                f"sup={self.sup}, pro={self.pro}, att={self.att}, ind={self.ind}, ann={self.ann})")


@dataclass
class BasicMetricsSnapshot:
    """
    Complete snapshot of all basic metrics extracted from one ontology.
    """
    unified_classes: Dict[str, ClassMetrics] = field(default_factory=dict)

    # Ontology metadata
    ontology_iri:   Optional[str] = None
    source_path:    Optional[str] = None

    @property
    def C_count(self) -> int:
        return sum(1 for c in self.unified_classes.values() if c.is_named)

    @property
    def CDP_count(self) -> int:
        return sum(1 for c in self.unified_classes.values() if c.is_multi_inheritance)

    @property
    def C_root_count(self) -> int:
        return sum(1 for c in self.unified_classes.values() if c.is_root)

    @property
    def C_leaf_count(self) -> int:
        return sum(1 for c in self.unified_classes.values() if c.is_leaf)

    @property
    def C_thing_count(self) -> int:
        return sum(1 for c in self.unified_classes.values() if c.is_thing or c.is_named)

    def validate(self) -> List[str]:
        violations: List[str] = []
        if not (self.C_count < self.C_thing_count):
            violations.append(f"|C| ({self.C_count}) must be < |C^thing| ({self.C_thing_count})")
        if not (self.CDP_count <= self.C_count):
            violations.append(f"|C^DP| ({self.CDP_count}) must be <= |C| ({self.C_count})")
        if not (self.C_root_count <= self.C_count):
            violations.append(f"|C^root| ({self.C_root_count}) must be <= |C| ({self.C_count})")
        if not (self.C_leaf_count <= self.C_count):
            violations.append(f"|C^leaf| ({self.C_leaf_count}) must be <= |C| ({self.C_count})")
        return violations

    def summary(self) -> str:
        lines = [
            "=" * 56,
            f"  BasicMetricsSnapshot",
            f"  Ontology : {self.ontology_iri or '(unknown)'}",
            f"  Source   : {self.source_path or '(unknown)'}",
            "=" * 56,
            f"  |C^thing|  = {self.C_thing_count}",
            f"  |C|        = {self.C_count}",
            f"  |C^DP|     = {self.CDP_count}",
            f"  |C^root|   = {self.C_root_count}",
            f"  |C^leaf|   = {self.C_leaf_count}",
            "-" * 56,
        ]
        violations = self.validate()
        if violations:
            lines.append("  INVARIANT VIOLATIONS:")
            for v in violations:
                lines.append(f"    [!] {v}")
        else:
            lines.append("  All invariants satisfied. ✓")
        lines.append("=" * 56)
        return "\n".join(lines)