"""
utils.py
========
Helper functions shared across the metrics package:
  - local_name()       : extract human-readable name from an IRI
  - find_all_paths()   : enumerate every path from a leaf class to owl:Thing
  - get_direct_named_superclasses() : filter is_a to named classes only
  - is_deprecated()    : check if a class is obsolete/deprecated
  - has_valid_parent() : check if a class is a direct child of a named class or owl:Thing
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Set

if TYPE_CHECKING:
    # Avoid circular imports; used only for type hints
    from owlready2 import ThingClass  # type: ignore


# ---------------------------------------------------------------------------
# IRI utilities
# ---------------------------------------------------------------------------

def local_name(iri: str) -> str:
    """
    Return the local part of an IRI (fragment or last path segment).

    Examples
    --------
    >>> local_name("http://example.org/onto#Person")
    'Person'
    >>> local_name("http://example.org/onto/Person")
    'Person'
    """
    if "#" in iri:
        return iri.rsplit("#", 1)[-1]
    return iri.rsplit("/", 1)[-1]


def class_iri(cls) -> str:
    """
    Safely return the IRI of an owlready2 class as a string.
    Falls back to str(cls) if .iri is not available.
    """
    try:
        return cls.iri
    except AttributeError:
        return str(cls)


# ---------------------------------------------------------------------------
# Deprecation check
# ---------------------------------------------------------------------------

DEPRECATED_TERMS = ["deprecated", "obsolete", "deprecation"]

def is_deprecated(cls) -> bool:
    """
    Determine if a class is deprecated or obsolete based on common OWL
    annotations and naming conventions in English.
    """
    # 1. Check owl:deprecated annotation
    deprecated_val = getattr(cls, 'deprecated', None)
    if deprecated_val:
        if isinstance(deprecated_val, list):
            if any(str(v).lower() == 'true' for v in deprecated_val):
                return True
        elif isinstance(deprecated_val, bool):
            if deprecated_val:
                return True
        elif str(deprecated_val).lower() == 'true':
            return True

    # 2. Check local name for deprecated terms
    try:
        name = local_name(class_iri(cls)).lower()
    except Exception:
        name = ""
    if any(term in name for term in DEPRECATED_TERMS):
        return True

    # 3. Check labels for deprecated terms
    labels = getattr(cls, 'label', [])
    if isinstance(labels, str):
        labels = [labels]
    elif not isinstance(labels, list):
        labels = list(labels) if labels else []

    for label in labels:
        if any(term in str(label).lower() for term in DEPRECATED_TERMS):
            return True

    return False


# ---------------------------------------------------------------------------
# Valid parent check
# ---------------------------------------------------------------------------

def has_valid_parent(cls, owl_thing) -> bool:
    """
    Check if a class is a direct child of a named class or owl:Thing.
    Classes that only have anonymous superclasses (like Restrictions) are
    not considered to have a valid parent and will be excluded from outputs.
    """
    from owlready2 import ThingClass  # type: ignore

    for parent in cls.is_a:
        if isinstance(parent, ThingClass) and parent is not cls:
            return True
    return False


# ---------------------------------------------------------------------------
# Superclass helpers
# ---------------------------------------------------------------------------

def get_direct_named_superclasses(cls, owl_thing) -> List:
    """
    Return the direct *named* superclasses of *cls*, excluding owl:Thing
    (which is implicit for root classes) and any anonymous/restriction nodes.

    Parameters
    ----------
    cls       : owlready2 class whose superclasses we want.
    owl_thing : the owlready2 owl.Thing class (passed to avoid re-import).

    Returns
    -------
    List of owlready2 ThingClass objects that are named and != owl:Thing.
    """
    from owlready2 import ThingClass  # type: ignore  # local import

    named_supers = []
    for parent in cls.is_a:
        if (
            isinstance(parent, ThingClass)
            and parent is not owl_thing
            and parent is not cls
        ):
            named_supers.append(parent)
    return named_supers


def get_direct_named_superclasses_including_thing(cls, owl_thing) -> List:
    """
    Like get_direct_named_superclasses but INCLUDES owl:Thing.
    Used when computing sup(C_i) for root classes.
    """
    from owlready2 import ThingClass  # type: ignore

    named_supers = []
    for parent in cls.is_a:
        if isinstance(parent, ThingClass) and parent is not cls:
            named_supers.append(parent)

    # owlready2 sometimes omits the implicit owl:Thing parent for root classes
    if not named_supers:
        named_supers = [owl_thing]

    return named_supers


def count_direct_superclasses(cls, owl_thing) -> int:
    """
    Count the number of direct named superclasses of *cls* for sup(C_i).

    Root classes (no explicit parent) count as having 1 superclass: owl:Thing.
    """
    return len(get_direct_named_superclasses_including_thing(cls, owl_thing))


# ---------------------------------------------------------------------------
# Path enumeration: leaf → owl:Thing
# ---------------------------------------------------------------------------

def find_all_paths(
    cls,
    owl_thing,
    visited: Set[str] | None = None,
) -> List[List]:
    """
    Enumerate every simple path from *cls* upward to *owl_thing*.

    The traversal follows direct named superclasses (not owl:Thing edges)
    recursively, appending owl:Thing at the end of each branch that has no
    further named parents.

    Returns
    -------
    List of paths.  Each path is a list of owlready2 class objects ordered
    from *cls* (first element) to *owl_thing* (last element).
    Length (edges) of path_j = len(path_j) - 1.

    Cycle guard
    -----------
    *visited* carries the IRIs already on the current branch; any class
    already visited is skipped to prevent infinite loops in cyclic ontologies.
    """
    if visited is None:
        visited = set()

    own_iri = class_iri(cls)
    if own_iri in visited:
        return []  # cycle guard

    visited = visited | {own_iri}  # immutable copy per branch

    named_supers = get_direct_named_superclasses(cls, owl_thing)

    if not named_supers:
        # cls is a root class; next step is owl:Thing
        return [[cls, owl_thing]]

    paths: List[List] = []
    for parent in named_supers:
        sub_paths = find_all_paths(parent, owl_thing, visited)
        for sp in sub_paths:
            paths.append([cls] + sp)

    # Safety: if every parent was a cycle, still terminate at owl:Thing
    if not paths:
        return [[cls, owl_thing]]

    return paths


# ---------------------------------------------------------------------------
# Property-occurrence counter inside class axioms
# ---------------------------------------------------------------------------

def count_properties_in_axiom(axiom, all_props_set: set) -> int:
    """
    Recursively count how many times any property in *all_props_set* appears
    inside an owlready2 class axiom (entry from ``cls.is_a`` or
    ``cls.equivalent_to``).

    Each occurrence is counted separately, so if the same property appears in
    two different restrictions within the same axiom, it contributes 2.

    Structures handled
    ------------------
    * ``owlready2.Restriction``  – contributes 1 for its ``.property`` if that
      property is in *all_props_set*; then recurses into the filler in case
      of nested expressions.
    * Objects with ``.Classes`` (``And`` / ``Or``)  – recurses into each item.
    * Objects with ``.Class``  (``Not``)            – recurses into the operand.
    * Everything else (named class, datatype, …)    – contributes 0.

    Parameters
    ----------
    axiom         : Any owlready2 class-expression object.
    all_props_set : Set of owlready2 property objects to match against.

    Returns
    -------
    int  Number of property occurrences found.
    """
    from owlready2 import Restriction  # type: ignore

    count = 0

    if isinstance(axiom, Restriction):
        # Count this restriction's property
        if axiom.property in all_props_set:
            count += 1
        # Recurse into the filler (e.g. a nested intersection / restriction)
        filler = getattr(axiom, "value", None)
        if filler is not None:
            count += count_properties_in_axiom(filler, all_props_set)

    elif hasattr(axiom, "Classes"):
        # And / Or: iterate over each operand
        for sub_expr in axiom.Classes:
            count += count_properties_in_axiom(sub_expr, all_props_set)

    elif hasattr(axiom, "Class"):
        # Not: single operand
        count += count_properties_in_axiom(axiom.Class, all_props_set)

    return count