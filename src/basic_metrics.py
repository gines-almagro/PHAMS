"""
basic_metrics.py
================
Computes every basic metric defined in basicMetrics.md from a loaded
OWL ontology, returning a fully populated BasicMetricsSnapshot.
"""

from __future__ import annotations

import logging
from typing import Dict, List, Set

import owlready2  # type: ignore
from owlready2 import owl, ThingClass  # type: ignore

from loader import OntologyLoader
from models import (
    BasicMetricsSnapshot,
    ClassMetrics,
    PathMetrics,
)
from utils import (
    class_iri,
    count_properties_in_axiom,
    local_name,
    is_deprecated,
    has_valid_parent,
)

logger = logging.getLogger(__name__)


class BasicMetricsExtractor:
    def __init__(self, loader: OntologyLoader) -> None:
        self._loader = loader
        self._onto   = loader.ontology
        self._owl_thing = owl.Thing

    def extract(self) -> BasicMetricsSnapshot:
        logger.info("Starting basic metrics extraction …")

        classes = self._loader.named_classes()
        
        # 1. Filtrar clases obsoletas y sin padres válidos
        valid_classes = []
        dep_count = 0
        inv_count = 0
        for cls in classes:
            if is_deprecated(cls):
                dep_count += 1
                logger.debug("Skipping deprecated class: %s", class_iri(cls))
                continue
            if not has_valid_parent(cls, self._owl_thing):
                inv_count += 1
                logger.debug("Skipping class without valid parent: %s", class_iri(cls))
                continue
            valid_classes.append(cls)
            
        print(f"Descartadas: {dep_count} obsoletas, {inv_count} inválidas")
        
        # Conjunto de IRIs válidas para ignorar clases obsoletas en relaciones
        valid_iris: Set[str] = {class_iri(c) for c in valid_classes}

        # 2. Pre-calcular mapas de dominios (solo para clases válidas)
        (
            explicit_domain_map,
            inferred_domain_map,
            restriction_prop_map,
        ) = self._build_domain_maps(valid_classes)

        unified_dict: Dict[str, ClassMetrics] = {}

        # 3. Iterar clases válidas
        for cls in valid_classes:
            iri  = class_iri(cls)
            name = local_name(iri)

            # sub(C_i): Contar solo subclases que NO sean obsoletas
            sub_count = sum(
                1 for c in cls.subclasses() 
                if isinstance(c, ThingClass) and class_iri(c) in valid_iris
            )

            # sup(C_i): Obtener superclases directas y filtrar las obsoletas
            valid_named_supers = []
            for parent in cls.is_a:
                if isinstance(parent, ThingClass) and parent is not self._owl_thing and parent is not cls:
                    if class_iri(parent) in valid_iris:
                        valid_named_supers.append(parent)
            
            # Si no tiene padres nombrados válidos, es hija de Thing
            is_child_of_thing = (len(valid_named_supers) == 0)
            sup_count = len(valid_named_supers) + (1 if is_child_of_thing else 0)

            # pro(C_i) y att(C_i)
            pro_count = restriction_prop_map.get(iri, 0)
            att_count = len(
                explicit_domain_map.get(iri, set())
                | inferred_domain_map.get(iri, set())
            )

            ind_count = self._count_individuals(cls)
            ann_count = self._count_annotations(cls)

            is_multi = sup_count > 1
            is_leaf = sub_count == 0
            
            paths: List[PathMetrics] = []
            max_path = 0
            if is_leaf:
                paths = self._compute_paths(cls, valid_iris)
                max_path = max((p.length for p in paths), default=0)

            unified_dict[iri] = ClassMetrics(
                iri=iri,
                name=name,
                is_named=True,
                is_root=is_child_of_thing,
                is_leaf=is_leaf,
                is_multi_inheritance=is_multi,
                sub=sub_count,
                sup=sup_count,
                pro=pro_count,
                att=att_count,
                ind=ind_count,
                ann=ann_count,
                max_path=max_path,
                paths=paths
            )

        # 4. Añadir owl:Thing
        thing_iri = class_iri(self._owl_thing)
        unified_dict[thing_iri] = ClassMetrics(
            iri=thing_iri,
            name=local_name(thing_iri),
            is_thing=True,
            is_named=False,
            is_root=False,
            is_leaf=False,
            is_multi_inheritance=False,
            sub=sum(1 for c in self._owl_thing.subclasses() if class_iri(c) in valid_iris),
            sup=0,
            pro=0,
            att=0,
            ind=0,
            ann=0
        )

        snapshot = BasicMetricsSnapshot(
            unified_classes=unified_dict,
            ontology_iri=self._loader.ontology_iri,
            source_path=self._loader.source,
        )

        violations = snapshot.validate()
        if violations:
            for v in violations:
                logger.warning("Invariant violation: %s", v)
        else:
            logger.info("All basicMetrics invariants satisfied.")

        return snapshot

    # ================================================================== #
    # Cálculo de caminos ignorando clases obsoletas
    # ================================================================== #

    def _compute_paths(self, cls, valid_iris: Set[str]) -> List[PathMetrics]:
        """
        Calcula los caminos hacia owl:Thing.
        Ignora cualquier clase obsoleta en el recorrido jerárquico.
        """
        raw_paths = self._find_paths_recursive(cls, self._owl_thing, valid_iris)
        leaf_iri  = class_iri(cls)
        result: List[PathMetrics] = []

        for j, path_nodes in enumerate(raw_paths):
            node_iris = [class_iri(n) for n in path_nodes]
            length    = len(node_iris) - 1
            result.append(
                PathMetrics(
                    leaf_iri   = leaf_iri,
                    path_index = j,
                    length     = length,
                    node_iris  = node_iris,
                )
            )
        result.sort(key=lambda p: p.length)
        return result

    def _find_paths_recursive(self, cls, owl_thing, valid_iris, visited=None):
        if visited is None:
            visited = set()

        own_iri = class_iri(cls)
        if own_iri in visited:
            return []
        
        visited = visited | {own_iri}

        # Obtener padres nombrados, asegurando que no estén obsoletos
        named_supers = []
        for parent in cls.is_a:
            if isinstance(parent, ThingClass) and parent is not owl_thing and parent is not cls:
                if class_iri(parent) in valid_iris:
                    named_supers.append(parent)

        if not named_supers:
            return [[cls, owl_thing]]

        paths = []
        for parent in named_supers:
            sub_paths = self._find_paths_recursive(parent, owl_thing, valid_iris, visited)
            for sp in sub_paths:
                paths.append([cls] + sp)

        if not paths:
            return [[cls, owl_thing]]

        return paths

    # ================================================================== #
    # Resto de métodos (Sin cambios en lógica, pero adaptados)
    # ================================================================== #

    @staticmethod
    def _expand_domain_classes(domain_entry) -> List:
        from owlready2 import ThingClass, Or  # type: ignore
        if isinstance(domain_entry, ThingClass):
            return [domain_entry]
        if isinstance(domain_entry, Or):
            result = []
            for operand in domain_entry.Classes:
                result.extend(BasicMetricsExtractor._expand_domain_classes(operand))
            return result
        return []

    def _build_domain_maps(self, classes):
        all_props      = self._loader.all_properties()
        all_props_set  = set(all_props)
        classes_by_iri = {class_iri(c): c for c in classes}

        explicit: Dict[str, Set[str]] = {}
        for prop in all_props:
            for domain_entry in prop.domain:
                for domain_cls in self._expand_domain_classes(domain_entry):
                    d_iri = class_iri(domain_cls)
                    explicit.setdefault(d_iri, set()).add(prop.name)

        full_domain: Dict[str, Set[str]] = {
            iri: set(props) for iri, props in explicit.items()
        }

        changed = True
        while changed:
            changed = False
            for cls in classes:
                iri = class_iri(cls)
                
                # Aquí también nos aseguramos de usar solo padres válidos
                for parent in cls.is_a:
                    if isinstance(parent, ThingClass) and parent is not self._owl_thing and parent is not cls:
                        p_iri = class_iri(parent)
                        if p_iri not in classes_by_iri: 
                            continue
                        parent_props = full_domain.get(p_iri)
                        if not parent_props: continue
                        new_props = parent_props - full_domain.get(iri, set())
                        if new_props:
                            full_domain.setdefault(iri, set()).update(new_props)
                            changed = True

                for eq in getattr(cls, "equivalent_to", []):
                    if not isinstance(eq, ThingClass): continue
                    eq_iri = class_iri(eq)
                    if eq_iri not in classes_by_iri: 
                        continue
                    eq_props = full_domain.get(eq_iri)
                    if not eq_props: continue
                    new_props = eq_props - full_domain.get(iri, set())
                    if new_props:
                        full_domain.setdefault(iri, set()).update(new_props)
                        changed = True

        inferred: Dict[str, Set[str]] = {}
        for iri, props in full_domain.items():
            extra = props - explicit.get(iri, set())
            if extra:
                inferred[iri] = extra

        restriction_props: Dict[str, int] = {}
        for cls in classes:
            iri   = class_iri(cls)
            count = 0
            for axiom in cls.is_a:
                count += count_properties_in_axiom(axiom, all_props_set)
            for axiom in getattr(cls, "equivalent_to", []):
                count += count_properties_in_axiom(axiom, all_props_set)
            if count:
                restriction_props[iri] = count

        return explicit, inferred, restriction_props

    def _count_individuals(self, cls) -> int:
        return sum(1 for ind in self._onto.individuals() if cls in ind.is_a)

    def _count_annotations(self, cls) -> int:
        count = 0
        onto = self._onto
        builtin_checks = [
            lambda c: getattr(c, "label",       []),
            lambda c: getattr(c, "comment",     []),
            lambda c: getattr(c, "seeAlso",     []),
            lambda c: getattr(c, "isDefinedBy", []),
            lambda c: getattr(c, "versionInfo", []),
            lambda c: getattr(c, "deprecated",  []),
        ]
        for getter in builtin_checks:
            try:
                vals = getter(cls)
                if vals: count += len(list(vals))
            except Exception: pass

        for ann_prop in onto.annotation_properties():
            try:
                vals = ann_prop[cls]
                if vals: count += len(list(vals))
            except Exception: pass
        return count
		