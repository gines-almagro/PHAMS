"""
loader.py
=========
Thin wrapper around owlready2 that loads an OWL file and exposes the
ontology together with frequently-needed element iterators.

Usage
-----
    from metrics.loader import OntologyLoader

    loader = OntologyLoader("path/to/file.owl")
    onto   = loader.ontology           # raw owlready2 Ontology
    classes = loader.named_classes()   # list[ThingClass]
"""

from __future__ import annotations

import os
from typing import Iterator, List

import owlready2  # type: ignore
from owlready2 import (  # type: ignore
    get_ontology,
    owl,
    ThingClass,
    ObjectProperty,
    DataProperty,
    AnnotationProperty,
)


class OntologyLoader:
    """
    Load an OWL ontology from a local file path or a URL.

    Parameters
    ----------
    source : Local file path (.owl, .rdf, .ttl, .xml) or a URL.
    """

    def __init__(self, source: str) -> None:
        self._source = source
        self._ontology = self._load(source)

    # ------------------------------------------------------------------ #
    # Internal loading
    # ------------------------------------------------------------------ #

    @staticmethod
    def _load(source: str):
        """Load the ontology via owlready2."""
        if os.path.isfile(source):
            # owlready2 requires a file:// URI for local files
            uri = f"file://{os.path.abspath(source)}"
        else:
            uri = source  # treat as URL

        onto = get_ontology(uri).load()
        return onto

    # ------------------------------------------------------------------ #
    # Public properties
    # ------------------------------------------------------------------ #

    @property
    def ontology(self):
        """The raw owlready2 Ontology object."""
        return self._ontology

    @property
    def source(self) -> str:
        return self._source

    @property
    def ontology_iri(self) -> str:
        return str(self._ontology.base_iri)

    # ------------------------------------------------------------------ #
    # Element iterators
    # ------------------------------------------------------------------ #

    def named_classes(self) -> List:
        """All named classes in the ontology (excluding owl:Thing)."""
        return list(self._ontology.classes())

    def object_properties(self) -> List:
        """All object properties."""
        return list(self._ontology.object_properties())

    def data_properties(self) -> List:
        """All datatype (data) properties."""
        return list(self._ontology.data_properties())

    def annotation_properties(self) -> List:
        """All annotation properties defined in the ontology."""
        return list(self._ontology.annotation_properties())

    def individuals(self) -> List:
        """All named individuals."""
        return list(self._ontology.individuals())

    def all_properties(self) -> List:
        """Object + datatype properties combined."""
        return self.object_properties() + self.data_properties()

    # ------------------------------------------------------------------ #
    # Quick info
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        return (
            f"OntologyLoader(source={self._source!r}, "
            f"classes={len(self.named_classes())}, "
            f"iri={self.ontology_iri!r})"
        )
